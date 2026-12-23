import assert from 'node:assert/strict';
import { createHash, randomUUID } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { cpus, platform, arch, release } from 'node:os';
import { appendFile, mkdir, open, readFile, writeFile } from 'node:fs/promises';
import { chromium } from 'playwright';
import YAML from 'yaml';

const root = new URL('../../../', import.meta.url);
const configFile = new URL('protocol/main-study.yaml', root);
const configBytes = await readFile(configFile);
const config = YAML.parse(configBytes.toString());
const configHash = sha(configBytes);
const args = Object.fromEntries(process.argv.slice(2).flatMap((arg, index, all) => arg.startsWith('--') && all[index + 1] && !all[index + 1].startsWith('--') ? [[arg.slice(2), all[index + 1]]] : []));
const framework = args.framework;
const mode = args.mode;
const workload = args.workload;
const network = args.network;
const cpu = Number(args.cpu);
const planIndex = args['plan-index'] == null ? null : Number(args['plan-index']);
assert.ok(config.status === 'main_lab_study' && config.main_experiment === true, 'only main-study configuration is supported');
assert.ok(config.frameworks.includes(framework), 'framework not in frozen main config');
assert.ok(config.modes.includes(mode), 'mode not in frozen main config');
assert.ok(config.workloads.includes(workload), 'workload not in frozen main config');
assert.ok(Object.hasOwn(config.networks, network), 'network not in frozen main config');
assert.ok(config.cpu_slowdown.includes(cpu), 'CPU profile not in frozen main config');

const profile = config.networks[network];
const base = framework === 'next' ? 'http://127.0.0.1:4400' : 'http://127.0.0.1:4500';
const api = 'http://127.0.0.1:4300';
const route = `/${mode}/${workload}`;
const runId = `${new Date().toISOString().replace(/[:.]/g, '-')}-${randomUUID().slice(0, 8)}`;
const rawDir = new URL('data/main/raw/', root);
const traceDir = new URL('data/main/raw/traces/', root);
await mkdir(traceDir, { recursive: true });
const tracePath = new URL(`traces/${runId}.zip`, rawDir);
const rawPath = new URL(`${runId}.json`, rawDir);
const prewarm = [];
if (mode === 'isr') {
  for (let attempt = 1; attempt <= 2; attempt++) {
    const response = await fetch(`${base}${route}`, { cache: 'no-store' });
    prewarm.push({ attempt, status: response.status, next_cache: response.headers.get('x-nextjs-cache'), cache_control: response.headers.get('cache-control') });
    await response.arrayBuffer();
    assert.equal(response.status, 200, 'ISR/SWR prewarm failed');
  }
}
const healthResponse = await fetch(`${api}/health`);
assert.equal(healthResponse.status, 200, 'API health failed');
const health = await healthResponse.json();
assert.equal(health.data_version, 1, 'main study requires source data version 1');
const browser = await chromium.launch({ channel: 'chrome', headless: true });
const browserVersion = browser.version();
const context = await browser.newContext({ viewport: config.viewport, serviceWorkers: 'block' });
const page = await context.newPage();
const cdp = await context.newCDPSession(page);
let encodedBytes = 0;
let resourceCount = 0;
let documentStatus = null;
const errors = [];
cdp.on('Network.loadingFinished', event => { encodedBytes += event.encodedDataLength; resourceCount += 1; });
cdp.on('Network.loadingFailed', event => { errors.push(event.errorText); });
await cdp.send('Network.enable');
await cdp.send('Network.emulateNetworkConditions', {
  offline: false,
  latency: profile.rtt_ms_target,
  downloadThroughput: profile.down_mbps_target * 1_000_000 / 8,
  uploadThroughput: profile.down_mbps_target * 1_000_000 / 8
});
await cdp.send('Emulation.setCPUThrottlingRate', { rate: cpu });
await page.addInitScript(() => {
  window.__lab = { lcp: null, lcpTag: null, lcpText: null, cls: 0 };
  new PerformanceObserver(list => {
    const entries = list.getEntries();
    if (entries.length) {
      const last = entries.at(-1);
      window.__lab.lcp = last.startTime;
      window.__lab.lcpTag = last.element?.tagName ?? null;
      window.__lab.lcpText = last.element?.textContent?.trim().slice(0, 100) ?? null;
    }
  }).observe({ type: 'largest-contentful-paint', buffered: true });
  new PerformanceObserver(list => {
    for (const entry of list.getEntries()) if (!entry.hadRecentInput) window.__lab.cls += entry.value;
  }).observe({ type: 'layout-shift', buffered: true });
});

const start = new Date().toISOString();
let validity = 'valid';
let failure = null;
let metrics = {};
await context.tracing.start({ screenshots: true, snapshots: true, sources: false });
try {
  const response = await page.goto(`${base}${route}`, { waitUntil: 'networkidle', timeout: 30000 });
  documentStatus = response?.status() ?? null;
  if (documentStatus !== 200) throw new Error(`document HTTP ${documentStatus}`);
  await page.getByTestId('meaningful-content').waitFor({ timeout: 15000 });
  await page.waitForTimeout(750);
  metrics = await page.evaluate(() => {
    const nav = performance.getEntriesByType('navigation')[0];
    const paint = performance.getEntriesByType('paint');
    return {
      lcp_ms: window.__lab.lcp,
      lcp_element_tag: window.__lab.lcpTag,
      lcp_element_text: window.__lab.lcpText,
      fcp_ms: paint.find(entry => entry.name === 'first-contentful-paint')?.startTime ?? null,
      cls: window.__lab.cls,
      document_ttfb_ms: nav ? nav.responseStart - nav.requestStart : null,
      content_visible_proxy_ms: performance.now(),
      data_version: document.querySelector('[data-version]')?.getAttribute('data-version') ?? null
    };
  });
  if (metrics.lcp_ms == null || metrics.fcp_ms == null || metrics.document_ttfb_ms == null) throw new Error('required navigation metric missing');
  if (metrics.data_version !== '1') throw new Error(`unexpected page data version ${metrics.data_version}`);
  if (errors.length) throw new Error(`network failures: ${errors.join('; ')}`);
} catch (error) {
  validity = 'invalid';
  failure = String(error);
} finally {
  await context.tracing.stop({ path: tracePath.pathname });
  await context.close();
  await browser.close();
}

const record = {
  run_id: runId,
  kind: 'main_browser_navigation',
  started_at: start,
  finished_at: new Date().toISOString(),
  config_sha256: configHash,
  git_commit: git(['rev-parse', 'HEAD']),
  git_dirty: Boolean(git(['status', '--porcelain'])),
  framework, mode, workload, network_profile: network, cpu_slowdown: cpu,
  plan_index: planIndex,
  plan_hash: args['plan-hash'] ?? null,
  block_id: args['block-id'] ?? null,
  scenario_group: args['scenario-group'] ?? null,
  profile_target: profile, viewport: config.viewport,
  navigation: config.navigation,
  browser_cache_state: 'fresh_context',
  page_cache_state: mode === 'isr' ? 'prewarmed_two_direct_reads' : 'mode_default',
  prewarm,
  api_fixture_sha256: health.fixture_sha256,
  api_data_version_at_start: health.data_version,
  node_version: process.version,
  browser_version: browserVersion,
  os: { platform: platform(), arch: arch(), release: release(), logical_cpus: cpus().length },
  document_status: documentStatus,
  encoded_transfer_bytes: encodedBytes,
  resource_count: resourceCount,
  validity, failure,
  metrics,
  trace_path: `data/main/raw/traces/${runId}.zip`
};
const handle = await open(rawPath, 'wx');
await handle.writeFile(`${JSON.stringify(record, null, 2)}\n`);
await handle.close();
const manifestPath = new URL('manifest.csv', rawDir);
const header = 'run_id,started_at,framework,mode,workload,network_profile,cpu_slowdown,validity,document_status,lcp_ms,fcp_ms,cls,document_ttfb_ms,encoded_transfer_bytes,raw_path,trace_path\n';
try { await open(manifestPath, 'wx').then(handle => handle.writeFile(header).then(() => handle.close())); } catch (error) { if (error.code !== 'EEXIST') throw error; }
await appendFile(manifestPath, [runId, start, framework, mode, workload, network, cpu, validity, documentStatus ?? '', metrics.lcp_ms ?? '', metrics.fcp_ms ?? '', metrics.cls ?? '', metrics.document_ttfb_ms ?? '', encodedBytes, `data/main/raw/${runId}.json`, record.trace_path].join(',') + '\n');
console.log(JSON.stringify({ run_id: runId, validity, failure, metrics, encoded_transfer_bytes: encodedBytes, raw_path: `data/main/raw/${runId}.json` }));
if (validity !== 'valid') process.exitCode = 1;

function sha(value) { return createHash('sha256').update(value).digest('hex'); }
function git(args) { return execFileSync('git', args, { cwd: root.pathname, encoding: 'utf8' }).trim(); }
