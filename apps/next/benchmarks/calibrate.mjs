import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { chromium } from 'playwright';
import YAML from 'yaml';

const root = new URL('../../../', import.meta.url);
const bytes = await readFile(new URL('protocol/experiment.yaml', root));
const config = YAML.parse(bytes.toString());
const configHash = createHash('sha256').update(bytes).digest('hex');
const browser = await chromium.launch({ channel: 'chrome', headless: true });
const results = [];

try {
  for (const [name, profile] of Object.entries(config.networks)) {
    for (const cpu of config.cpu_slowdown) {
      const context = await browser.newContext({ viewport: config.viewport, serviceWorkers: 'block' });
      const page = await context.newPage();
      await page.goto('http://127.0.0.1:4400/', { waitUntil: 'load' });
      const cdp = await context.newCDPSession(page);
      await cdp.send('Network.enable');
      await cdp.send('Network.emulateNetworkConditions', {
        offline: false,
        latency: profile.rtt_ms_target,
        downloadThroughput: profile.down_mbps_target * 1_000_000 / 8,
        uploadThroughput: profile.down_mbps_target * 1_000_000 / 8
      });
      await cdp.send('Emulation.setCPUThrottlingRate', { rate: cpu });
      const samples = await page.evaluate(async () => {
        const out = [];
        for (let i = 0; i < 4; i++) {
          const oneStart = performance.now();
          const tiny = await fetch(`http://127.0.0.1:4300/api/calibration?bytes=1&sample=${i}-${Math.random()}`, { cache: 'no-store' });
          await tiny.arrayBuffer();
          const tinyMs = performance.now() - oneStart;
          const largeStart = performance.now();
          const large = await fetch(`http://127.0.0.1:4300/api/calibration?bytes=262144&sample=${i}-${Math.random()}`, { cache: 'no-store' });
          const body = await large.arrayBuffer();
          const largeMs = performance.now() - largeStart;
          if (!tiny.ok || !large.ok || body.byteLength !== 262144) throw new Error('calibration response invalid');
          out.push({ tiny_ms: tinyMs, large_ms: largeMs, body_bytes: body.byteLength });
        }
        let sum = 0;
        for (let i = 0; i < 1000000; i++) sum += Math.sqrt(i);
        const cpuStart = performance.now();
        for (let i = 0; i < 40000000; i++) sum += Math.sqrt(i);
        return { samples: out, cpu_loop_ms: performance.now() - cpuStart, cpu_checksum: sum };
      });
      results.push({ network: name, cpu_slowdown: cpu, target: profile, ...samples,
        median_tiny_ms: median(samples.samples.map(item => item.tiny_ms)),
        median_large_ms: median(samples.samples.map(item => item.large_ms)) });
      console.log(`${name} CPU ${cpu}x: tiny ${Math.round(results.at(-1).median_tiny_ms)} ms, 256 KiB ${Math.round(results.at(-1).median_large_ms)} ms, CPU loop ${Math.round(samples.cpu_loop_ms)} ms`);
      await context.close();
    }
  }
} finally { await browser.close(); }

const fast = results.find(item => item.network === 'fast' && item.cpu_slowdown === 1);
const slow = results.find(item => item.network === 'slow' && item.cpu_slowdown === 1);
const fastCpu6 = results.find(item => item.network === 'fast' && item.cpu_slowdown === 6);
const checks = {
  slow_payload_slower_than_fast: slow.median_large_ms > fast.median_large_ms * 2,
  cpu6_loop_slower_than_cpu1: fastCpu6.cpu_loop_ms > fast.cpu_loop_ms * 2,
  slow_tiny_slower_than_fast: slow.median_tiny_ms > fast.median_tiny_ms * 2
};
const report = {
  kind: 'browser_profile_calibration_not_rendering_result',
  generated_at: new Date().toISOString(),
  git_commit: execFileSync('git', ['rev-parse', 'HEAD'], { cwd: root.pathname, encoding: 'utf8' }).trim(),
  config_sha256: configHash,
  browser_version: browser.version(),
  method: 'Chrome CDP Network.emulateNetworkConditions and Emulation.setCPUThrottlingRate; four fetches per profile; loopback test payload 1 byte vs 262144 bytes',
  checks, results
};
await mkdir(new URL('evidence/', root), { recursive: true });
await writeFile(new URL('evidence/profile-calibration.json', root), `${JSON.stringify(report, null, 2)}\n`);
assert.ok(Object.values(checks).every(Boolean), 'empirical profile separation failed');

function median(values) { const sorted = [...values].sort((a, b) => a - b); return (sorted[1] + sorted[2]) / 2; }
