import assert from 'node:assert/strict';
import { randomUUID } from 'node:crypto';
import { mkdir, open } from 'node:fs/promises';
import { chromium } from 'playwright';

const sites = { next: 'http://127.0.0.1:4400', nuxt: 'http://127.0.0.1:4500' };
const api = 'http://127.0.0.1:4300';
const startedAt = new Date().toISOString();
const events = [];
const start = performance.now();
function version(html) { return /data-version="(\d+)"/.exec(html)?.[1] ?? null; }
async function read(framework, mode, workload = 'content') {
  const response = await fetch(`${sites[framework]}/${mode}/${workload}`, { cache: 'no-store' });
  const html = await response.text();
  const event = { t_ms: Math.round(performance.now() - start), framework, mode, workload, status: response.status, version: version(html), next_cache: response.headers.get('x-nextjs-cache'), cache_control: response.headers.get('cache-control') };
  events.push(event);
  return event;
}

try {
  await fetch(`${api}/test/reset`, { method: 'POST' });
  await new Promise(resolve => setTimeout(resolve, 5500));
  for (const framework of Object.keys(sites)) {
    for (let attempt = 0; attempt < 20; attempt++) {
      const state = await read(framework, 'isr');
      if (state.version === '1') break;
      await new Promise(resolve => setTimeout(resolve, 250));
    }
  }
  const bump = await fetch(`${api}/test/version`, { method: 'POST' });
  assert.equal((await bump.json()).data_version, 2);
  const changedAt = Math.round(performance.now() - start);
  for (const framework of Object.keys(sites)) {
    assert.equal((await read(framework, 'ssr')).version, '2');
    assert.equal((await read(framework, 'ssg')).version, '1');
    assert.equal((await read(framework, 'isr')).version, '1');
  }
  await new Promise(resolve => setTimeout(resolve, 5500));
  for (const framework of Object.keys(sites)) {
    const stale = await read(framework, 'isr');
    assert.equal(stale.version, '1');
    let fresh;
    for (let attempt = 0; attempt < 20; attempt++) {
      await new Promise(resolve => setTimeout(resolve, 250));
      fresh = await read(framework, 'isr');
      if (fresh.version === '2') break;
    }
    assert.equal(fresh.version, '2');
  }
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  const interactions = [];
  try {
    for (const [framework, site] of Object.entries(sites)) for (const mode of ['csr', 'ssr', 'ssg', 'isr']) for (let repeat = 1; repeat <= 3; repeat++) {
      const context = await browser.newContext({ viewport: { width: 390, height: 844 } });
      const page = await context.newPage();
      const response = await page.goto(`${site}/${mode}/interactive`, { waitUntil: 'load' });
      assert.equal(response.status(), 200);
      await page.getByTestId('meaningful-content').waitFor();
      const result = await page.evaluate(async () => {
        const contentVisibleMs = performance.now();
        const button = document.querySelector('[aria-label="Add Amber Lamp"]');
        const output = document.querySelector('output');
        if (!button || !output) throw new Error('interactive control missing');
        let attempts = 0;
        while (!/Cart items [1-9]/.test(output.textContent) && attempts < 100) {
          button.click();
          attempts += 1;
          await new Promise(resolve => setTimeout(resolve, 25));
        }
        if (!/Cart items [1-9]/.test(output.textContent)) throw new Error('cart control never became usable');
        const controlEffectMs = performance.now();
        return { content_visible_ms: contentVisibleMs, control_effect_ms: controlEffectMs, content_to_control_effect_ms: controlEffectMs - contentVisibleMs, click_attempts: attempts };
      });
      interactions.push({ framework, mode, repeat, ...result });
      await context.close();
    }
  } finally { await browser.close(); }
  const record = {
    kind: 'focused_freshness_and_interaction_proxy_not_inp',
    started_at: startedAt,
    changed_at_relative_ms: changedAt,
    finished_at: new Date().toISOString(),
    explanation: 'Freshness timeline uses direct HTML responses after one API version change. Interaction readiness proxy retries programmatic cart clicks every 25 ms after content is visible until a visible cart update occurs. It includes polling overhead, uses no network/CPU emulation, and is not INP or field responsiveness.',
    events, interactions
  };
  const root = new URL('../../../', import.meta.url);
  const rawDir = new URL('data/raw/', root);
  await mkdir(rawDir, { recursive: true });
  const id = `focused-${new Date().toISOString().replace(/[:.]/g, '-')}-${randomUUID().slice(0, 8)}`;
  const file = new URL(`${id}.json`, rawDir);
  const handle = await open(file, 'wx');
  await handle.writeFile(`${JSON.stringify(record, null, 2)}\n`);
  await handle.close();
  console.log(JSON.stringify({ raw_path: `data/raw/${id}.json`, events: events.length, interaction_trials: interactions.length, changed_at_relative_ms: changedAt }));
} finally {
  await fetch(`${api}/test/reset`, { method: 'POST' });
}
