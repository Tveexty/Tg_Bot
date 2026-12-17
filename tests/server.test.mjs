import test from 'node:test';
import assert from 'node:assert/strict';
import { createPreviewServer, resolveServerPort, resolveStaticRoute } from '../server.js';

test('resolveServerPort defaults to 3000 and avoids nginx port 8080', () => {
  assert.equal(resolveServerPort(undefined), 3000);
  assert.equal(resolveServerPort(''), 3000);
  assert.equal(resolveServerPort('8080'), 3000);
  assert.equal(resolveServerPort('abc'), 3000);
  assert.equal(resolveServerPort('3000'), 3000);
  assert.equal(resolveServerPort('4123'), 4123);
});

test('resolveStaticRoute maps allowlisted webapp and admin assets', () => {
  assert.deepEqual(resolveStaticRoute('/'), {
    file: 'index.html',
    contentType: 'text/html; charset=utf-8',
  });
  assert.deepEqual(resolveStaticRoute('/app/app.js'), {
    file: 'app.js',
    contentType: 'application/javascript; charset=utf-8',
  });
  assert.deepEqual(resolveStaticRoute('/admin/style.css'), {
    file: 'admin.css',
    contentType: 'text/css; charset=utf-8',
  });
  assert.equal(resolveStaticRoute('/../config.py'), null);
  assert.equal(resolveStaticRoute('/main.py'), null);
});

test('preview server responds to /, /app/app.js, /health, OPTIONS, and blocks traversal', async () => {
  const server = createPreviewServer();
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  const { port } = server.address();
  const base = `http://127.0.0.1:${port}`;

  try {
    const rootRes = await fetch(`${base}/`);
    assert.equal(rootRes.status, 200);
    const html = await rootRes.text();
    assert.match(html, /TimeTrack/);
    assert.match(html, /btnHeaderAssistant/);
    assert.match(html, /CroweTime_bot/);
    assert.match(html, /profTodayStrip/);
    assert.match(html, /profHoursBalance/);
    assert.match(html, /profUpcomingList/);
    assert.match(html, /profThemeSwitch/);
    assert.doesNotMatch(html, /btnAssistantVoice/);
    assert.doesNotMatch(html, /assistantVoiceStatus/);
    assert.doesNotMatch(html, /assistantVoicePreview/);
    assert.doesNotMatch(html, /id="homeAdminBar"/);
    assert.doesNotMatch(html, /id="assistantLangSwitch"/);

    const optionsRes = await fetch(`${base}/`, { method: 'OPTIONS' });
    assert.equal(optionsRes.status, 204);

    const jsRes = await fetch(`${base}/app/app.js?v=10`);
    assert.equal(jsRes.status, 200);
    assert.match(jsRes.headers.get('content-type') || '', /javascript/);

    const healthRes = await fetch(`${base}/health`);
    assert.equal(healthRes.status, 200);
    const healthJson = await healthRes.json();
    assert.equal(healthJson.ok, true);

    const blockedRes = await fetch(`${base}/config.py`);
    assert.equal(blockedRes.status, 404);

    const adminHtmlRes = await fetch(`${base}/admin`);
    assert.equal(adminHtmlRes.status, 200);
    const adminHtml = await adminHtmlRes.text();
    assert.match(adminHtml, /\/admin\/app\.js\?v=\d{9,}/);

    const apiAdminRes = await fetch(`${base}/api/admin/timesheet`);
    assert.equal(apiAdminRes.status, 401);
    const apiAdminJson = await apiAdminRes.json();
    assert.equal(apiAdminJson.ok, false);

    const apiWebappRes = await fetch(`${base}/api/webapp/state`, { method: 'POST' });
    assert.equal(apiWebappRes.status, 401);
  } finally {
    await new Promise((resolve) => server.close(resolve));
  }
});
