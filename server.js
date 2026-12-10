import http from 'node:http';
import { readFile } from 'node:fs/promises';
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
  ['/admin', { file: 'admin.html', contentType: 'text/html; charset=utf-8' }],
  ['/admin/', { file: 'admin.html', contentType: 'text/html; charset=utf-8' }],
  ['/admin/style.css', { file: 'admin.css', contentType: 'text/css; charset=utf-8' }],
  ['/admin/app.js', { file: 'admin.js', contentType: 'application/javascript; charset=utf-8' }],
]);

const NO_CACHE_HEADERS = {
  'Cache-Control': 'no-store, no-cache, must-revalidate, max-age=0',
  'Pragma': 'no-cache',
  'Expires': '0',
  'X-Content-Type-Options': 'nosniff',
};

export function resolveStaticRoute(urlPathname) {
  return STATIC_ROUTES.get(urlPathname) ?? null;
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
      const data = await readFile(filePath);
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

const isMain = process.argv[1] && path.resolve(process.argv[1]) === __filename;

if (isMain) {
  const host = '0.0.0.0';
  const port = Number(process.env.PORT) || 3000;
  const server = createPreviewServer();

  server.listen(port, host, () => {
    console.log(`TimeTrack WebApp preview server listening on http://${host}:${port}`);
  });

  const shutdown = () => {
    server.close(() => process.exit(0));
  };
  process.on('SIGINT', shutdown);
  process.on('SIGTERM', shutdown);
}
