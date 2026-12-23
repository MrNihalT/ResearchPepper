import assert from 'node:assert/strict';
import { writeFile } from 'node:fs/promises';
import { execFileSync } from 'node:child_process';

const origins = { baseline: 'http://127.0.0.1:4400', delayed: 'http://127.0.0.1:4401' };
async function toHeaders(url) {
  const start = performance.now();
  const response = await fetch(url, { cache: 'no-store' });
  const headerMs = performance.now() - start;
  await response.arrayBuffer();
  assert.equal(response.status, 200, url);
  return headerMs;
}
const proxyDirectMs = await toHeaders('http://127.0.0.1:4600/api/article');
assert.ok(proxyDirectMs > 180, 'delay proxy did not impose 200 ms on direct API path');
for (const mode of ['ssr', 'csr']) for (const origin of Object.values(origins)) await toHeaders(`${origin}/${mode}/content`);
const samples = [];
for (let index = 0; index < 5; index++) {
  const row = { index };
  for (const mode of ['ssr', 'csr']) {
    row[`${mode}_baseline_ms`] = await toHeaders(`${origins.baseline}/${mode}/content`);
    row[`${mode}_delayed_ms`] = await toHeaders(`${origins.delayed}/${mode}/content`);
  }
  samples.push(row);
}
const ssrDelta = median(samples.map(row => row.ssr_delayed_ms - row.ssr_baseline_ms));
const csrDelta = median(samples.map(row => row.csr_delayed_ms - row.csr_baseline_ms));
const checks = { ssr_frontend_to_backend_delay_observed: ssrDelta > 150, csr_document_not_backend_delayed: Math.abs(csrDelta) < 100 };
const report = {
  kind: 'backend_path_calibration_not_rendering_result',
  generated_at: new Date().toISOString(),
  git_commit: execFileSync('git', ['rev-parse', 'HEAD'], { encoding: 'utf8' }).trim(),
  method: 'Two Next.js production instances from one build; baseline API at :4300, delayed API through 200 ms loopback proxy at :4600; Node fetch time to document response headers; five paired samples.',
  proxy_direct_ms: proxyDirectMs,
  median_ssr_added_ms: ssrDelta,
  median_csr_document_added_ms: csrDelta,
  checks,
  samples
};
await writeFile('evidence/backend-path.json', `${JSON.stringify(report, null, 2)}\n`);
console.log(JSON.stringify({ proxy_direct_ms: Math.round(proxyDirectMs), median_ssr_added_ms: Math.round(ssrDelta), median_csr_document_added_ms: Math.round(csrDelta), checks }));
assert.ok(Object.values(checks).every(Boolean), 'backend path check failed');

function median(values) { return [...values].sort((a, b) => a - b)[2]; }
