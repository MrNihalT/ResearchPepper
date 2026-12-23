import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve, join } from 'node:path';
import { chromium } from 'playwright';

const root = resolve(import.meta.dirname, '../../..');
const bytes = readFileSync(join(root, 'config/backend-delay-supplement.json'));
const config = JSON.parse(bytes);
const configHash = createHash('sha256').update(bytes).digest('hex');
const rawDir = join(root, 'data/supplement/backend/raw');
mkdirSync(rawDir, { recursive: true });
assert.equal(execFileSync('git', ['status', '--porcelain'], { cwd: root, encoding: 'utf8' }).trim(), '', 'commit protocol/code before observations');
const gitCommit = execFileSync('git', ['rev-parse', 'HEAD'], { cwd: root, encoding: 'utf8' }).trim();
const health = await fetch(`${config.source_api}/health`).then(r => r.json());
assert.equal(health.fixture_sha256, config.fixture_sha256);
assert.equal(health.data_version, 1);
const proxyCheckStart = performance.now();
const proxyCheck = await fetch(`${config.delayed_api_proxy}/api/products?page=1`);
await proxyCheck.arrayBuffer();
const proxyCheckMs = performance.now() - proxyCheckStart;
assert.equal(proxyCheck.status, 200);
assert.ok(proxyCheckMs >= 180, 'proxy delay calibration failed');
const cases = [];
for (const [condition, base] of Object.entries(config.origins)) for (const mode of config.modes) for (const workload of config.workloads) for (let repeat = 1; repeat <= config.repeats; repeat++) cases.push({ condition, base, mode, workload, repeat });
let seed = config.order_seed >>> 0;
function random() { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 2 ** 32; }
for (let i = cases.length - 1; i > 0; i--) { const j = Math.floor(random() * (i + 1)); [cases[i], cases[j]] = [cases[j], cases[i]]; }
const browser = await chromium.launch({ channel: 'chrome', headless: true });
try {
  for (const [orderIndex, trial] of cases.entries()) {
    const { condition, base, mode, workload, repeat } = trial;
    const id = `${condition}-${mode}-${workload}-r${repeat}`;
    const file = join(rawDir, `${id}.json`);
    if (existsSync(file)) continue;
    const url = `${base}/${mode}/${workload}`;
    const prewarm = [];
    if (mode === 'isr') for (let i = 0; i < config.isr_prewarm_reads; i++) {
      const response = await fetch(url, { cache: 'no-store' });
      const html = await response.text();
      prewarm.push({ status: response.status, version: /data-version="(\d+)"/.exec(html)?.[1] ?? null, cache: response.headers.get('x-nextjs-cache') });
    }
    const context = await browser.newContext({ viewport: config.viewport, serviceWorkers: 'block' });
    const page = await context.newPage();
    const cdp = await context.newCDPSession(page);
    await cdp.send('Network.enable');
    await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: config.network.rtt_ms_target, downloadThroughput: config.network.down_mbps_target * 1e6 / 8, uploadThroughput: config.network.down_mbps_target * 1e6 / 8 });
    await cdp.send('Emulation.setCPUThrottlingRate', { rate: 1 });
    const apiRequests = [];
    page.on('response', r => { if (/\/api\/(products|search)/.test(r.url())) apiRequests.push({ url: r.url(), status: r.status() }); });
    await page.addInitScript(() => {
      window.__lab = { lcp: null };
      new PerformanceObserver(list => { const e = list.getEntries(); if (e.length) window.__lab.lcp = e.at(-1).startTime; }).observe({ type: 'largest-contentful-paint', buffered: true });
    });
    const tracePath = join(rawDir, `${id}.zip`);
    await context.tracing.start({ screenshots: true, snapshots: true, sources: false });
    const started = new Date().toISOString();
    let metrics = null, error = null, status = null;
    try {
      const response = await page.goto(url, { waitUntil: 'networkidle', timeout: 30000 });
      status = response.status();
      assert.equal(status, 200);
      await page.getByTestId('meaningful-content').waitFor();
      await page.waitForTimeout(750);
      metrics = await page.evaluate(() => { const n = performance.getEntriesByType('navigation')[0]; return { lcp_ms: window.__lab.lcp, document_ttfb_ms: n.responseStart-n.requestStart, data_version: document.querySelector('[data-version]')?.getAttribute('data-version'), first_product_name: document.querySelector('.card h2')?.textContent ?? null, card_count: document.querySelectorAll('.card').length }; });
      assert.equal(metrics.data_version, '1');
      assert.equal(metrics.first_product_name, 'Amber Lamp');
      assert.equal(metrics.card_count, 12);
      assert.ok(metrics.lcp_ms != null);
      if (mode === 'csr') assert.ok(apiRequests.length >= 1, 'CSR client API request missing');
    } catch (cause) { error = String(cause); }
    finally { await context.tracing.stop({ path: tracePath }); await context.close(); }
    const record = { id, started_at: started, finished_at: new Date().toISOString(), order_index: orderIndex, condition, mode, workload, repeat, config_sha256: configHash, git_commit: gitCommit, fixture_sha256: health.fixture_sha256, browser_version: browser.version(), proxy_direct_ms: proxyCheckMs, prewarm, document_status: status, api_requests: apiRequests, metrics, error, trace_path: `data/supplement/backend/raw/${id}.zip` };
    writeFileSync(file, `${JSON.stringify(record, null, 2)}\n`, { flag: 'wx' });
    process.stdout.write(`${id}: ${metrics?.lcp_ms?.toFixed(0) ?? 'invalid'} ms LCP, ${metrics?.document_ttfb_ms?.toFixed(0) ?? '—'} ms TTFB\n`);
  }
} finally { await browser.close(); }
