import http from 'node:http';
import { realpathSync } from 'node:fs';
import { readFile, stat } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const WEBAPP_DIR = path.join(__dirname, 'webapp');

const STATIC_ROUTES = new Map([
  ['/', { file: 'index.html', contentType: 'text/html; charset=utf-8' }],
  ['/app', { file: 'index.html', contentType: 'text/html; charset=utf-8' }],
  ['/app/', { file: 'index.html', contentType: 'text/html; charset=utf-8' }],
  ['/app/style.css', { file: 'style.css', contentType: 'text/css; charset=utf-8' }],
  ['/app/app.js', { file: 'app.js', contentType: 'application/javascript; charset=utf-8' }],
  ['/app/qr.js', { file: 'qr.js', contentType: 'application/javascript; charset=utf-8' }],
  ['/admin', { file: 'admin.html', contentType: 'text/html; charset=utf-8' }],
  ['/admin/', { file: 'admin.html', contentType: 'text/html; charset=utf-8' }],
  ['/admin/style.css', { file: 'admin.css', contentType: 'text/css; charset=utf-8' }],
  ['/admin/app.js', { file: 'admin.js', contentType: 'application/javascript; charset=utf-8' }],
  ['/admin/qr.js', { file: 'qr.js', contentType: 'application/javascript; charset=utf-8' }],
  ['/invite', { file: 'invite.html', contentType: 'text/html; charset=utf-8' }],
  ['/invite/', { file: 'invite.html', contentType: 'text/html; charset=utf-8' }],
  ['/invite/qr.js', { file: 'qr.js', contentType: 'application/javascript; charset=utf-8' }],
]);

const VERSIONED_ASSETS = [
  ['/app/style.css', 'style.css'],
  ['/app/app.js', 'app.js'],
  ['/app/qr.js', 'qr.js'],
  ['/admin/style.css', 'admin.css'],
  ['/admin/app.js', 'admin.js'],
  ['/admin/qr.js', 'qr.js'],
  ['/invite/qr.js', 'qr.js'],
];

const NO_CACHE_HEADERS = {
  'Cache-Control': 'no-store, no-cache, must-revalidate, max-age=0',
  'Pragma': 'no-cache',
  'Expires': '0',
  'X-Content-Type-Options': 'nosniff',
};

export function resolveStaticRoute(urlPathname) {
  return STATIC_ROUTES.get(urlPathname) ?? null;
}

export function resolveServerPort(rawPort = process.env.PORT) {
  const parsed = Number(rawPort);
  if (!Number.isInteger(parsed) || parsed <= 0 || parsed > 65535 || parsed === 8080) {
    return 3000;
  }
  return parsed;
}

async function stampHtmlAssetVersions(html) {
  let out = html;
  for (const [assetUrl, fileName] of VERSIONED_ASSETS) {
    try {
      const st = await stat(path.join(WEBAPP_DIR, fileName));
      const ver = Math.floor(st.mtimeMs / 1000);
      const escaped = assetUrl.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      out = out.replace(new RegExp(`${escaped}(?:\\?v=[^"'\\s>]+)?`, 'g'), `${assetUrl}?v=${ver}`);
    } catch {
      // Asset missing; skip version rewrite
    }
  }
  return out;
}

export function createPreviewServer() {
  return http.createServer(async (req, res) => {
    const method = req.method || 'GET';
    let pathname = '/';
    try {
      const parsed = new URL(req.url || '/', 'http://localhost');
      pathname = parsed.pathname;
    } catch {
      res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8', ...NO_CACHE_HEADERS });
      res.end(JSON.stringify({ ok: false, error: 'Invalid URL' }));
      return;
    }

    if (method === 'OPTIONS') {
      res.writeHead(204, {
        'Allow': 'GET, HEAD, OPTIONS',
        ...NO_CACHE_HEADERS,
      });
      res.end();
      return;
    }

    if (pathname.startsWith('/api/admin/')) {
      const body = JSON.stringify({
        ok: false,
        error: 'Admin authorization required. Open the link from /admin in Telegram.',
      });
      res.writeHead(401, { 'Content-Type': 'application/json; charset=utf-8', ...NO_CACHE_HEADERS });
      res.end(method === 'HEAD' ? undefined : body);
      return;
    }

    if (pathname.startsWith('/api/webapp/')) {
      const body = JSON.stringify({
        ok: false,
        error: 'Missing Telegram initData',
      });
      res.writeHead(401, { 'Content-Type': 'application/json; charset=utf-8', ...NO_CACHE_HEADERS });
      res.end(method === 'HEAD' ? undefined : body);
      return;
    }

    if (pathname.startsWith('/api/portal/')) {
      const body = JSON.stringify({
        ok: false,
        error: 'Portal API authorization required (Bearer PORTAL_API_KEY).',
      });
      res.writeHead(401, { 'Content-Type': 'application/json; charset=utf-8', ...NO_CACHE_HEADERS });
      res.end(method === 'HEAD' ? undefined : body);
      return;
    }

    if (method !== 'GET' && method !== 'HEAD') {
      res.writeHead(405, { 'Content-Type': 'application/json; charset=utf-8', ...NO_CACHE_HEADERS });
      res.end(JSON.stringify({ ok: false, error: 'Method not allowed' }));
      return;
    }

    if (pathname === '/health') {
      const body = JSON.stringify({ ok: true, mode: 'webapp-preview' });
      res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8', ...NO_CACHE_HEADERS });
      res.end(method === 'HEAD' ? undefined : body);
      return;
    }

    if (pathname === '/favicon.ico') {
      res.writeHead(204, NO_CACHE_HEADERS);
      res.end();
      return;
    }

    const route = resolveStaticRoute(pathname);
    if (!route) {
      res.writeHead(404, { 'Content-Type': 'application/json; charset=utf-8', ...NO_CACHE_HEADERS });
      res.end(JSON.stringify({ ok: false, error: 'Not found' }));
      return;
    }

    const filePath = path.join(WEBAPP_DIR, route.file);
    try {
      let data = await readFile(filePath);
      if (route.contentType.startsWith('text/html')) {
        const stamped = await stampHtmlAssetVersions(data.toString('utf8'));
        data = Buffer.from(stamped, 'utf8');
      }
      res.writeHead(200, {
        'Content-Type': route.contentType,
        'Content-Length': data.byteLength,
        ...NO_CACHE_HEADERS,
      });
      res.end(method === 'HEAD' ? undefined : data);
    } catch {
      res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8', ...NO_CACHE_HEADERS });
      res.end(JSON.stringify({ ok: false, error: 'Failed to load asset' }));
    }
  });
}

function isEntrypoint() {
  if (!process.argv[1]) return false;
  try {
    return realpathSync(process.argv[1]) === realpathSync(__filename);
  } catch {
    return path.resolve(process.argv[1]) === __filename;
  }
}

if (isEntrypoint()) {
  const host = '0.0.0.0';
  const port = resolveServerPort(process.env.PORT);
  const server = createPreviewServer();

  server.on('error', (err) => {
    console.error('TimeTrack WebApp preview server failed to start:', err);
    process.exit(1);
  });

  server.listen(port, host, () => {
    console.log(`TimeTrack WebApp preview server listening on http://${host}:${port}`);
  });

  const shutdown = () => {
    server.close(() => process.exit(0));
    server.closeIdleConnections?.();
    server.closeAllConnections?.();
    const forceTimer = setTimeout(() => process.exit(0), 1000);
    forceTimer.unref();
  };
  process.on('SIGINT', shutdown);
  process.on('SIGTERM', shutdown);
}
