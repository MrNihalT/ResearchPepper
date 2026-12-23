import { createServer } from 'node:http';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { generateFixture } from './seed.js';

const fixture = process.env.RESEARCH_FIXTURE_PATH ? JSON.parse(readFileSync(process.env.RESEARCH_FIXTURE_PATH, 'utf8')) : generateFixture();
const fixtureHash = createHash('sha256').update(JSON.stringify(fixture)).digest('hex');

export function makeHandler({ allowMutation = false } = {}) {
  let version = 1;
  return async (req, res) => {
    const url = new URL(req.url, 'http://localhost');
    const requestedDelay = Number(url.searchParams.get('delay_ms') ?? 0);
    if (!Number.isInteger(requestedDelay) || requestedDelay < 0 || requestedDelay > 2000) {
      return send(res, 400, { error: 'delay_ms must be an integer from 0 to 2000' });
    }
    if (requestedDelay) await new Promise(resolve => setTimeout(resolve, requestedDelay));
    res.setHeader('Access-Control-Allow-Origin', '*');
    res.setHeader('Timing-Allow-Origin', '*');
    res.setHeader('Cache-Control', 'no-store');
    res.setHeader('X-Fixture-SHA256', fixtureHash);
    res.setHeader('X-Data-Version', String(version));

    if (req.method === 'GET' && url.pathname === '/health') {
      return send(res, 200, { ok: true, schema_version: fixture.schema_version, fixture_sha256: fixtureHash, data_version: version });
    }
    if (req.method === 'GET' && url.pathname === '/api/calibration') {
      const bytes = Number(url.searchParams.get('bytes') ?? 1);
      if (!Number.isInteger(bytes) || bytes < 1 || bytes > 524288) return send(res, 400, { error: 'bytes must be an integer from 1 to 524288' });
      const payload = Buffer.alloc(bytes, 0x61);
      res.writeHead(200, { 'Content-Type': 'application/octet-stream', 'Content-Length': String(bytes) });
      return res.end(payload);
    }
    if (req.method === 'GET' && url.pathname === '/api/article') {
      return send(res, 200, { data_version: version, article: { ...fixture.article, title: version === 1 ? fixture.article.title : `${fixture.article.title} (revision ${version})` } });
    }
    if (req.method === 'GET' && url.pathname === '/api/products') {
      const page = Number(url.searchParams.get('page') ?? 1);
      const category = url.searchParams.get('category');
      if (!Number.isInteger(page) || page < 1 || page > 100 || (category && !['lighting', 'furniture', 'decor'].includes(category))) {
        return send(res, 400, { error: 'invalid page or category' });
      }
      const filtered = category ? fixture.products.filter(item => item.category === category) : fixture.products;
      return send(res, 200, { data_version: version, currency: fixture.currency ?? 'INR', page, page_size: 12, total: filtered.length, products: filtered.slice((page - 1) * 12, page * 12) });
    }
    if (req.method === 'GET' && url.pathname === '/api/search') {
      const q = (url.searchParams.get('q') ?? '').trim().toLowerCase();
      if (q.length > 80) return send(res, 400, { error: 'query too long' });
      const products = fixture.products.filter(item => item.name.toLowerCase().includes(q));
      return send(res, 200, { data_version: version, query: q, total: products.length, products });
    }
    const match = /^\/api\/products\/(p-\d{3})$/.exec(url.pathname);
    if (req.method === 'GET' && match) {
      const product = fixture.products.find(item => item.id === match[1]);
      return product ? send(res, 200, { data_version: version, product }) : send(res, 404, { error: 'not found' });
    }
    if (req.method === 'POST' && url.pathname === '/test/version' && allowMutation && isLoopback(req.socket.remoteAddress)) {
      version += 1;
      return send(res, 200, { data_version: version });
    }
    if (req.method === 'POST' && url.pathname === '/test/reset' && allowMutation && isLoopback(req.socket.remoteAddress)) {
      version = 1;
      return send(res, 200, { data_version: version });
    }
    return send(res, 404, { error: 'not found' });
  };
}

function isLoopback(address) {
  return address === '127.0.0.1' || address === '::1' || address === '::ffff:127.0.0.1';
}

function send(res, status, value) {
  res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' });
  res.end(JSON.stringify(value));
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const port = Number(process.env.PORT ?? 4300);
  const host = process.env.HOST ?? '127.0.0.1';
  const allowMutation = process.env.ALLOW_TEST_MUTATION === '1';
  if (!Number.isInteger(port) || port < 1 || port > 65535) throw new Error('Invalid PORT');
  createServer(makeHandler({ allowMutation })).listen(port, host, () => {
    process.stdout.write(`Research API listening on http://${host}:${port}; fixture ${fixtureHash}; mutation ${allowMutation}\n`);
  });
}
