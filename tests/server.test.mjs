import test from 'node:test';
import assert from 'node:assert/strict';
import { createPreviewServer, resolveStaticRoute } from '../server.js';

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

test('preview server responds to /, /app/app.js, /health, and blocks traversal', async () => {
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

    const jsRes = await fetch(`${base}/app/app.js?v=10`);
    assert.equal(jsRes.status, 200);
    assert.match(jsRes.headers.get('content-type') || '', /javascript/);

    const healthRes = await fetch(`${base}/health`);
    assert.equal(healthRes.status, 200);
    const healthJson = await healthRes.json();
    assert.equal(healthJson.ok, true);

    const blockedRes = await fetch(`${base}/config.py`);
    assert.equal(blockedRes.status, 404);
  } finally {
    await new Promise((resolve) => server.close(resolve));
  }
});
