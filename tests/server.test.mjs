import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { createPreviewServer, resolveServerPort, resolveStaticRoute } from '../server.js';

test('resolveServerPort defaults to 3000 and avoids nginx port 8080', () => {
  assert.equal(resolveServerPort(undefined), 3000);
  assert.equal(resolveServerPort(''), 3000);
  assert.equal(resolveServerPort('8080'), 3000);
  assert.equal(resolveServerPort('abc'), 3000);
  assert.equal(resolveServerPort('3000'), 3000);
  assert.equal(resolveServerPort('4123'), 4123);
});

test('resolveStaticRoute maps allowlisted webapp, admin, and invite/qr assets', () => {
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
  assert.deepEqual(resolveStaticRoute('/invite'), {
    file: 'invite.html',
    contentType: 'text/html; charset=utf-8',
  });
  assert.deepEqual(resolveStaticRoute('/invite/qr.js'), {
    file: 'qr.js',
    contentType: 'application/javascript; charset=utf-8',
  });
  assert.equal(resolveStaticRoute('/../config.py'), null);
  assert.equal(resolveStaticRoute('/main.py'), null);
});

test('offline pure-JS CroweQR generates valid square QR matrix and self-contained SVG', () => {
  const qrSource = fs.readFileSync(path.resolve('webapp/qr.js'), 'utf8');
  const sandbox = { window: {} };
  sandbox.globalThis = sandbox;
  vm.runInNewContext(qrSource, sandbox);

  const CroweQR = sandbox.CroweQR || sandbox.window.CroweQR;
  assert.ok(CroweQR, 'CroweQR must be exported');

  const url = 'https://t.me/CroweTime_bot?start=register';
  const matrix = CroweQR.generateMatrix(url);
  assert.ok(Array.isArray(matrix) && matrix.length >= 21, 'QR matrix must be >= 21x21');
  assert.equal(matrix.length, matrix[0].length, 'QR matrix must be square');
  // Top-left finder pattern corners must be dark
  assert.equal(Boolean(matrix[0][0]), true);
  assert.equal(Boolean(matrix[0][6]), true);
  assert.equal(Boolean(matrix[6][0]), true);

  const svg = CroweQR.renderSvg(url, { size: 256, fg: '#1B3258', bg: '#FFFFFF' });
  assert.match(svg, /^<svg\s/);
  assert.match(svg, /<path\s/);
  assert.match(svg, /#1B3258/);
  assert.doesNotMatch(svg, /https?:\/\/(?!www\.w3\.org)/);
});

test('preview server responds to /, /admin, /invite, /invite/qr.js, /health, and blocks /api/* & traversal', async () => {
  const server = createPreviewServer();
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  const { port } = server.address();
  const base = `http://127.0.0.1:${port}`;

  try {
    const rootRes = await fetch(`${base}/`);
    assert.equal(rootRes.status, 200);
    const html = await rootRes.text();
    assert.match(html, /Crowe Portal/);
    assert.match(html, /portalSidebar/);
    assert.match(html, /CroweTime_bot/);
    assert.match(html, /onbDeptSelect/);
    assert.match(html, /onbPosSelect/);
    assert.match(html, /exitReturnSwitch/);
    assert.match(html, /leaveScopeSwitch/);
    assert.match(html, /btnOpenExtraModal/);
    assert.match(html, /btnSidebarInfo/);
    assert.match(html, /btnToggleTheme/);
    assert.match(html, /bottomTabBar/);
    assert.match(html, /btnTopbarAssistant/);
    assert.match(html, /topbar-clock-pill/);
    assert.match(html, /btnLangTrigger/);
    assert.match(html, /langPopoverMenu/);
    assert.match(html, /assistantQuickGrid/);
    assert.match(html, /action-rich-btn/);
    assert.match(html, /onbNameHint/);
    assert.match(html, /leaveDatePresets/);
    assert.match(html, /calNoteForm/);
    assert.match(html, /rosterFilterBar/);
    assert.match(html, /rosterSearchInput/);
    assert.match(html, /rosterDeptFilter/);
    assert.doesNotMatch(html, /homeAssistantCard/);
    // Ensure voice input remains completely removed
    assert.doesNotMatch(html, /btnAssistantVoice/);
    assert.doesNotMatch(html, /assistantVoiceStatus/);
    assert.doesNotMatch(html, /assistantVoicePreview/);

    const optionsRes = await fetch(`${base}/`, { method: 'OPTIONS' });
    assert.equal(optionsRes.status, 204);

    const jsRes = await fetch(`${base}/app/app.js?v=12`);
    assert.equal(jsRes.status, 200);
    assert.match(jsRes.headers.get('content-type') || '', /javascript/);

    const inviteRes = await fetch(`${base}/invite`);
    assert.equal(inviteRes.status, 200);
    const inviteHtml = await inviteRes.text();
    assert.match(inviteHtml, /\/invite\/qr\.js/);
    assert.match(inviteHtml, /CroweTime_bot/);

    const qrRes = await fetch(`${base}/invite/qr.js`);
    assert.equal(qrRes.status, 200);
    assert.match(qrRes.headers.get('content-type') || '', /javascript/);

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
    assert.match(adminHtml, /\/admin\/qr\.js\?v=\d{9,}/);
    assert.match(adminHtml, /secReports/);
    assert.match(adminHtml, /secSettings/);
    assert.match(adminHtml, /orgDeptCards/);
    assert.match(adminHtml, /btnRepDownloadPdfMain/);
    assert.match(adminHtml, /btnRepPrintDirect/);
    assert.match(adminHtml, /btnExportSettingsJson/);
    assert.match(adminHtml, /custWorkDays/);
    assert.match(adminHtml, /thAutoClear/);
    assert.match(adminHtml, /userAutoClearModal/);
    assert.match(adminHtml, /deleteUserModal/);

    const apiAdminRes = await fetch(`${base}/api/admin/timesheet`);
    assert.equal(apiAdminRes.status, 401);
    const apiAdminJson = await apiAdminRes.json();
    assert.equal(apiAdminJson.ok, false);

    const apiWebappRes = await fetch(`${base}/api/webapp/state`, { method: 'POST' });
    assert.equal(apiWebappRes.status, 401);

    const apiPortalRes = await fetch(`${base}/api/portal/employees`);
    assert.equal(apiPortalRes.status, 401);
    const apiPortalJson = await apiPortalRes.json();
    assert.equal(apiPortalJson.ok, false);
  } finally {
    await new Promise((resolve) => server.close(resolve));
  }
});
