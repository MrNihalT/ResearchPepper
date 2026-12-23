import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { execFileSync, spawnSync } from 'node:child_process';
import { mkdirSync, readFileSync, writeFileSync, existsSync } from 'node:fs';
import { join, resolve } from 'node:path';

const root = resolve(import.meta.dirname, '..');
const configPath = join(root, 'config/lighthouse-supplement.json');
const configBytes = readFileSync(configPath);
const config = JSON.parse(configBytes);
const hash = createHash('sha256').update(configBytes).digest('hex');
const cli = join(root, 'tools/lighthouse/node_modules/.bin/lighthouse');
const out = join(root, 'data/supplement/lighthouse/raw');
mkdirSync(out, { recursive: true });
const health = await fetch('http://127.0.0.1:4300/health').then(r => r.json());
assert.equal(health.data_version, config.source_data_version);
assert.ok(existsSync(cli), 'install locked Lighthouse package first');
const gitCommit = execFileSync('git', ['rev-parse', 'HEAD'], { cwd: root, encoding: 'utf8' }).trim();
const gitDirty = Boolean(execFileSync('git', ['status', '--porcelain'], { cwd: root, encoding: 'utf8' }).trim());
assert.equal(gitDirty, false, 'commit protocol and script before observations');
const rows = [];
for (const repeat of Array.from({ length: config.repeats }, (_, i) => i + 1)) {
  for (const [framework, base] of Object.entries(config.frameworks)) {
    for (const mode of config.modes) for (const workload of config.workloads) {
      const id = `${framework}-${mode}-${workload}-r${repeat}`;
      const jsonPath = join(out, `${id}.json`);
      const metaPath = join(out, `${id}.meta.json`);
      if (existsSync(metaPath)) continue;
      const url = `${base}/${mode}/${workload}`;
      const prewarm = [];
      if (mode === 'isr') for (let i = 0; i < config.isr_prewarm_reads; i++) {
        const response = await fetch(url, { cache: 'no-store' });
        const html = await response.text();
        prewarm.push({ status: response.status, version: /data-version="(\d+)"/.exec(html)?.[1] ?? null, next_cache: response.headers.get('x-nextjs-cache') });
        assert.equal(response.status, 200);
      }
      const startedAt = new Date().toISOString();
      const result = spawnSync(cli, [url, '--only-categories=performance', '--output=json', `--output-path=${jsonPath}`, '--chrome-flags=--headless=new --no-sandbox', '--quiet', `--throttling-method=${config.method}`, `--form-factor=${config.form_factor}`, '--screenEmulation.mobile=true', `--screenEmulation.width=${config.screen.width}`, `--screenEmulation.height=${config.screen.height}`, `--screenEmulation.deviceScaleFactor=${config.screen.deviceScaleFactor}`], { cwd: root, encoding: 'utf8', timeout: 90000 });
      let metrics = null;
      let runtimeError = null;
      if (result.status === 0 && existsSync(jsonPath)) {
        try {
          const report = JSON.parse(readFileSync(jsonPath));
          const audits = report.audits;
          metrics = { lcp_ms: audits['largest-contentful-paint']?.numericValue ?? null, fcp_ms: audits['first-contentful-paint']?.numericValue ?? null, tbt_ms: audits['total-blocking-time']?.numericValue ?? null, cls: audits['cumulative-layout-shift']?.numericValue ?? null, speed_index_ms: audits['speed-index']?.numericValue ?? null };
          runtimeError = report.runtimeError ?? null;
        } catch (error) { runtimeError = String(error); }
      }
      const record = { id, started_at: startedAt, finished_at: new Date().toISOString(), framework, mode, workload, repeat, url, config_sha256: hash, git_commit: gitCommit, fixture_sha256: health.fixture_sha256, lighthouse_version: '13.9.1', node_version: process.version, chrome_version: null, prewarm, exit_code: result.status, signal: result.signal, error: result.error?.message ?? runtimeError, stderr_tail: result.stderr?.slice(-1200) ?? '', report_path: existsSync(jsonPath) ? `data/supplement/lighthouse/raw/${id}.json` : null, metrics };
      if (existsSync(jsonPath)) {
        const report = JSON.parse(readFileSync(jsonPath));
        record.chrome_version = report.environment?.hostUserAgent ?? null;
      }
      writeFileSync(metaPath, `${JSON.stringify(record, null, 2)}\n`, { flag: 'wx' });
      rows.push(record);
      process.stdout.write(`${id} ${metrics?.lcp_ms?.toFixed(0) ?? 'invalid'} ms LCP; exit ${result.status}\n`);
    }
  }
}
process.stdout.write(`${rows.length} new Lighthouse observations; config ${hash}\n`);
