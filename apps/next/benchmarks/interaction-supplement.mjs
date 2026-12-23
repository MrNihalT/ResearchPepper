import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve, join } from 'node:path';
import { chromium } from 'playwright';

const root = resolve(import.meta.dirname, '../../..');
const bytes = readFileSync(join(root, 'config/interaction-supplement.json'));
const config = JSON.parse(bytes);
const configHash = createHash('sha256').update(bytes).digest('hex');
const rawDir = join(root, 'data/supplement/interaction/v2/raw');
mkdirSync(rawDir, { recursive: true });
assert.equal(execFileSync('git', ['status', '--porcelain'], { cwd: root, encoding: 'utf8' }).trim(), '', 'commit protocol and code before outcomes');
const gitCommit = execFileSync('git', ['rev-parse', 'HEAD'], { cwd: root, encoding: 'utf8' }).trim();
const health = await fetch('http://127.0.0.1:4300/health').then(r => r.json());
assert.equal(health.data_version, config.source_data_version);
const cases = [];
for (const [framework, base] of Object.entries(config.frameworks)) for (const mode of config.modes) for (const network of Object.keys(config.networks)) for (const cpu of config.cpu_slowdown) for (let repeat = 1; repeat <= config.repeats; repeat++) {
  cases.push({ framework, base, mode, network, cpu, repeat });
}
let seed = config.order_seed >>> 0;
function random() { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 2 ** 32; }
for (let i = cases.length - 1; i > 0; i--) { const j = Math.floor(random() * (i + 1)); [cases[i], cases[j]] = [cases[j], cases[i]]; }
const browser = await chromium.launch({ channel: 'chrome', headless: true });
try {
  for (const [orderIndex, trial] of cases.entries()) {
    const { framework, base, mode, network, cpu, repeat } = trial;
    const id = `${framework}-${mode}-${network}-cpu${cpu}-r${repeat}`;
    const file = join(rawDir, `${id}.json`);
    if (existsSync(file)) continue;
    const url = `${base}/${mode}/interactive`;
    const prewarm = [];
    if (mode === 'isr') for (let i = 0; i < config.isr_prewarm_reads; i++) {
      const response = await fetch(url, { cache: 'no-store' });
      const html = await response.text();
      prewarm.push({ status: response.status, version: /data-version="(\d+)"/.exec(html)?.[1] ?? null, cache: response.headers.get('x-nextjs-cache') });
    }
    const context = await browser.newContext({ viewport: config.viewport, serviceWorkers: 'block' });
    const page = await context.newPage();
    const cdp = await context.newCDPSession(page);
    const profile = config.networks[network];
    await cdp.send('Network.enable');
    await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: profile.rtt_ms_target, downloadThroughput: profile.down_mbps_target * 1e6 / 8, uploadThroughput: profile.down_mbps_target * 1e6 / 8 });
    await cdp.send('Emulation.setCPUThrottlingRate', { rate: cpu });
    await context.tracing.start({ screenshots: true, snapshots: true, sources: false });
    const started = new Date().toISOString();
    let result = null, error = null, responseStatus = null;
    const traceFile = join(rawDir, `${id}.zip`);
    try {
      const response = await page.goto(url, { waitUntil: 'networkidle', timeout: 30000 });
      responseStatus = response.status();
      assert.equal(responseStatus, 200);
      await page.getByTestId('meaningful-content').waitFor();
      assert.equal(await page.locator('[data-version]').getAttribute('data-version'), '1');
      await page.evaluate(() => {
        window.__interaction = { pointerdown_ms: null, update_ms: null, paint_opportunity_ms: null, event_entries: [] };
        const button = document.querySelector('[aria-label="Add Amber Lamp"]');
        const output = document.querySelector('output');
        if (!button || !output) throw new Error('control/output missing');
        button.addEventListener('pointerdown', () => { window.__interaction.pointerdown_ms = performance.now(); }, { capture: true, once: true });
        new MutationObserver(() => {
          if (window.__interaction.update_ms == null && /Cart items 1/.test(output.textContent)) {
            window.__interaction.update_ms = performance.now();
            requestAnimationFrame(() => requestAnimationFrame(() => { window.__interaction.paint_opportunity_ms = performance.now(); }));
          }
        }).observe(output, { childList: true, characterData: true, subtree: true });
        try { new PerformanceObserver(list => { for (const e of list.getEntries()) window.__interaction.event_entries.push({ name: e.name, duration_ms: e.duration, start_time_ms: e.startTime, processing_start_ms: e.processingStart, processing_end_ms: e.processingEnd }); }).observe({ type: 'event', buffered: true, durationThreshold: 16 }); } catch { /* Unsupported Event Timing is recorded as empty. */ }
      });
      await page.getByRole('button', { name: 'Add Amber Lamp' }).click();
      await page.getByText('Cart items 1').waitFor({ timeout: 10000 });
      await page.waitForFunction(() => window.__interaction?.paint_opportunity_ms != null, null, { timeout: 10000 });
      result = await page.evaluate(() => ({ ...window.__interaction, visible_output: document.querySelector('output')?.textContent ?? null }));
      if (result.pointerdown_ms == null || result.update_ms == null || result.paint_opportunity_ms == null || result.update_ms < result.pointerdown_ms || result.paint_opportunity_ms < result.update_ms) throw new Error('missing or invalid timing marks');
      result.pointerdown_to_update_ms = result.update_ms - result.pointerdown_ms;
      result.pointerdown_to_paint_opportunity_ms = result.paint_opportunity_ms - result.pointerdown_ms;
    } catch (cause) { error = String(cause); }
    finally { await context.tracing.stop({ path: traceFile }); await context.close(); }
    const record = { id, started_at: started, finished_at: new Date().toISOString(), order_index: orderIndex, framework, mode, network, cpu, repeat, config_sha256: configHash, git_commit: gitCommit, fixture_sha256: health.fixture_sha256, browser_version: browser.version(), response_status: responseStatus, prewarm, result, error, trace_path: `data/supplement/interaction/v2/raw/${id}.zip` };
    writeFileSync(file, `${JSON.stringify(record, null, 2)}\n`, { flag: 'wx' });
    process.stdout.write(`${id}: ${result?.pointerdown_to_paint_opportunity_ms?.toFixed(2) ?? 'invalid'} ms paint proxy\n`);
  }
} finally { await browser.close(); }
