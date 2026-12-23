import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve, join } from 'node:path';
import { chromium } from 'playwright';

const root = resolve(import.meta.dirname, '../../..');
const bytes = readFileSync(join(root, 'config/realdata-supplement.json'));
const config = JSON.parse(bytes);
const configHash = createHash('sha256').update(bytes).digest('hex');
const rawDir = join(root, 'data/supplement/realdata/raw');
mkdirSync(rawDir, { recursive: true });
assert.equal(execFileSync('git', ['status', '--porcelain'], { cwd: root, encoding: 'utf8' }).trim(), '', 'commit protocol/code/build identity before observations');
const gitCommit = execFileSync('git', ['rev-parse', 'HEAD'], { cwd: root, encoding: 'utf8' }).trim();
const health = await fetch('http://127.0.0.1:4301/health').then(r => r.json());
assert.equal(health.fixture_sha256, config.fixture_sha256);
assert.equal(health.data_version, config.source_data_version);
const productResponse = await fetch('http://127.0.0.1:4301/api/products?page=1').then(r => r.json());
const firstProduct = productResponse.products[0];
assert.equal(productResponse.currency, 'GBP');
assert.equal(productResponse.products.length, 12);
const cases = [];
for (const [framework, base] of Object.entries(config.frameworks)) for (const mode of config.modes) for (const workload of config.workloads) for (const network of Object.keys(config.networks)) for (let repeat = 1; repeat <= config.repeats; repeat++) cases.push({ framework, base, mode, workload, network, repeat });
let seed = config.order_seed >>> 0;
function random() { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 2 ** 32; }
for (let i = cases.length - 1; i > 0; i--) { const j = Math.floor(random() * (i + 1)); [cases[i], cases[j]] = [cases[j], cases[i]]; }
const browser = await chromium.launch({ channel: 'chrome', headless: true });
try {
  for (const [orderIndex, trial] of cases.entries()) {
    const { framework, base, mode, workload, network, repeat } = trial;
    const id = `${framework}-${mode}-${workload}-${network}-r${repeat}`;
    const file = join(rawDir, `${id}.json`);
    if (existsSync(file)) continue;
    const url = `${base}/${mode}/${workload}`;
    const prewarm = [];
    if (mode === 'isr') for (let i = 0; i < config.isr_prewarm_reads; i++) {
      const response = await fetch(url, { cache: 'no-store' });
      const html = await response.text();
      prewarm.push({ status: response.status, version: /data-version="(\d+)"/.exec(html)?.[1] ?? null, next_cache: response.headers.get('x-nextjs-cache') });
    }
    const context = await browser.newContext({ viewport: config.viewport, serviceWorkers: 'block' });
    const page = await context.newPage();
    const cdp = await context.newCDPSession(page);
    const profile = config.networks[network];
    await cdp.send('Network.enable');
    await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: profile.rtt_ms_target, downloadThroughput: profile.down_mbps_target * 1e6 / 8, uploadThroughput: profile.down_mbps_target * 1e6 / 8 });
    await cdp.send('Emulation.setCPUThrottlingRate', { rate: config.cpu_slowdown });
    let encodedBytes = 0;
    cdp.on('Network.loadingFinished', event => { encodedBytes += event.encodedDataLength; });
    await page.addInitScript(() => {
      window.__lab = { lcp: null, cls: 0 };
      new PerformanceObserver(list => { const entries = list.getEntries(); if (entries.length) window.__lab.lcp = entries.at(-1).startTime; }).observe({ type: 'largest-contentful-paint', buffered: true });
      new PerformanceObserver(list => { for (const entry of list.getEntries()) if (!entry.hadRecentInput) window.__lab.cls += entry.value; }).observe({ type: 'layout-shift', buffered: true });
    });
    const tracePath = join(rawDir, `${id}.zip`);
    await context.tracing.start({ screenshots: true, snapshots: true, sources: false });
    const started = new Date().toISOString();
    let metrics = null, error = null, documentStatus = null;
    try {
      const response = await page.goto(url, { waitUntil: 'networkidle', timeout: 30000 });
      documentStatus = response.status();
      assert.equal(documentStatus, 200);
      await page.getByTestId('meaningful-content').waitFor();
      await page.waitForTimeout(750);
      metrics = await page.evaluate(() => {
        const nav = performance.getEntriesByType('navigation')[0];
        return { lcp_ms: window.__lab.lcp, fcp_ms: performance.getEntriesByType('paint').find(e => e.name === 'first-contentful-paint')?.startTime ?? null, cls: window.__lab.cls, document_ttfb_ms: nav.responseStart-nav.requestStart, data_version: document.querySelector('[data-version]')?.getAttribute('data-version'), first_product_name: document.querySelector('.card h2')?.textContent ?? null, first_product_price: document.querySelector('.card p:last-of-type')?.textContent ?? null, card_count: document.querySelectorAll('.card').length };
      });
      assert.equal(metrics.data_version, '1');
      assert.equal(metrics.first_product_name, firstProduct.name);
      assert.equal(metrics.first_product_price, `£${(firstProduct.price_cents / 100).toFixed(2)}`);
      assert.equal(metrics.card_count, 12);
      assert.ok(metrics.lcp_ms != null && metrics.fcp_ms != null);
    } catch (cause) { error = String(cause); }
    finally { await context.tracing.stop({ path: tracePath }); await context.close(); }
    const record = { id, started_at: started, finished_at: new Date().toISOString(), order_index: orderIndex, framework, mode, workload, network, repeat, config_sha256: configHash, git_commit: gitCommit, fixture_sha256: health.fixture_sha256, browser_version: browser.version(), first_product: firstProduct.name, prewarm, document_status: documentStatus, encoded_transfer_bytes: encodedBytes, metrics, error, trace_path: `data/supplement/realdata/raw/${id}.zip` };
    writeFileSync(file, `${JSON.stringify(record, null, 2)}\n`, { flag: 'wx' });
    process.stdout.write(`${id}: ${metrics?.lcp_ms?.toFixed(0) ?? 'invalid'} ms LCP\n`);
  }
} finally { await browser.close(); }
