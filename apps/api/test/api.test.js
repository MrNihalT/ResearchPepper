import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { after, before, test } from 'node:test';
import { makeHandler } from '../src/server.js';
import { canonicalFixture, fixtureHash, generateFixture } from '../src/seed.js';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';

let server;
let base;
before(async () => {
  server = createServer(makeHandler({ allowMutation: true }));
  await new Promise((resolve, reject) => {
    server.once('error', reject);
    server.listen(0, '127.0.0.1', resolve);
  });
  base = `http://127.0.0.1:${server.address().port}`;
});
after(async () => { if (server) await new Promise(resolve => server.close(resolve)); });

test('fixture is deterministic and versioned', () => {
  assert.equal(JSON.stringify(generateFixture()), canonicalFixture);
  assert.match(fixtureHash, /^[a-f0-9]{64}$/);
  assert.equal(generateFixture().products.length, 48);
  const disk = JSON.parse(readFileSync(new URL('../fixtures/catalogue.json', import.meta.url), 'utf8'));
  assert.equal(createHash('sha256').update(JSON.stringify(disk)).digest('hex'), fixtureHash);
});

test('all public endpoints share the fixture hash', async () => {
  for (const path of ['/health', '/api/article', '/api/products', '/api/products/p-001', '/api/search?q=Amber']) {
    const response = await fetch(`${base}${path}`);
    assert.equal(response.status, 200, path);
    assert.equal(response.headers.get('x-fixture-sha256'), fixtureHash);
    assert.equal(response.headers.get('cache-control'), 'no-store');
  }
});

test('pagination, filtering, and search are stable', async () => {
  const page = await (await fetch(`${base}/api/products?page=2`)).json();
  assert.equal(page.products.length, 12);
  assert.equal(page.products[0].id, 'p-013');
  const category = await (await fetch(`${base}/api/products?category=lighting`)).json();
  assert.equal(category.total, 16);
  const search = await (await fetch(`${base}/api/search?q=Amber`)).json();
  assert.equal(search.total, 6);
});

test('delay control is bounded and version mutation is explicit', async () => {
  assert.equal((await fetch(`${base}/api/article?delay_ms=-1`)).status, 400);
  assert.equal((await fetch(`${base}/api/article?delay_ms=2001`)).status, 400);
  const start = performance.now();
  assert.equal((await fetch(`${base}/api/article?delay_ms=80`)).status, 200);
  assert.ok(performance.now() - start >= 70, 'configured delay was not observed');
  const before = await (await fetch(`${base}/api/article`)).json();
  assert.equal(before.data_version, 1);
  const bump = await fetch(`${base}/test/version`, { method: 'POST' });
  assert.equal((await bump.json()).data_version, 2);
  const after = await (await fetch(`${base}/api/article`)).json();
  assert.match(after.article.title, /revision 2/);
  await fetch(`${base}/test/reset`, { method: 'POST' });
});

test('calibration payload is bounded and byte-stable', async () => {
  const response = await fetch(`${base}/api/calibration?bytes=262144`);
  assert.equal(response.status, 200);
  assert.equal((await response.arrayBuffer()).byteLength, 262144);
  assert.equal(response.headers.get('timing-allow-origin'), '*');
  assert.equal((await fetch(`${base}/api/calibration?bytes=524289`)).status, 400);
});
