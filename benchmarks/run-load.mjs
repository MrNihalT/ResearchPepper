import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { execFileSync, spawn } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';

const root = resolve(import.meta.dirname, '..');
const configBytes = readFileSync(join(root, 'config/load-supplement.json'));
const config = JSON.parse(configBytes);
const hash = createHash('sha256').update(configBytes).digest('hex');
const out = join(root, 'data/supplement/load/raw');
mkdirSync(out, { recursive: true });
assert.equal(execFileSync('git', ['status', '--porcelain'], { cwd: root, encoding: 'utf8' }).trim(), '', 'commit plan and code before collecting');
const gitCommit = execFileSync('git', ['rev-parse', 'HEAD'], { cwd: root, encoding: 'utf8' }).trim();
const health = await fetch('http://127.0.0.1:4300/health').then(r => r.json());
assert.equal(health.data_version, config.source_data_version);
for (const repeat of Array.from({ length: config.repeats }, (_, i) => i + 1)) for (const [framework, target] of Object.entries(config.frameworks)) for (const mode of config.modes) for (const vus of config.virtual_users) {
  const id = `${framework}-${mode}-${vus}vu-r${repeat}`;
  const metaPath = join(out, `${id}.meta.json`);
  if (existsSync(metaPath)) continue;
  const prewarm = [];
  if (mode === 'isr') for (let i = 0; i < config.isr_prewarm_reads; i++) {
    const response = await fetch(`${target.url}/${mode}/content`, { cache: 'no-store' });
    const html = await response.text();
    prewarm.push({ status: response.status, version: /data-version="(\d+)"/.exec(html)?.[1] ?? null, cache: response.headers.get('x-nextjs-cache') });
    assert.equal(response.status, 200);
  }
  const pidText = execFileSync('lsof', ['-nP', `-tiTCP:${target.port}`, '-sTCP:LISTEN'], { encoding: 'utf8' }).trim().split('\n')[0];
  const serverPid = Number(pidText);
  assert.ok(Number.isInteger(serverPid) && serverPid > 0, `missing server process for ${framework}`);
  const samples = [];
  const rawPath = join(out, `${id}.k6.json`);
  const startedAt = new Date().toISOString();
  const child = spawn('k6', ['run', '--quiet', '--out', `json=${rawPath}`, join(root, 'benchmarks/load-k6.js')], { cwd: root, env: { ...process.env, BASE_URL: target.url, MODE: mode, FRAMEWORK: framework, VUS: String(vus), DURATION_SECONDS: String(config.warmup_seconds + config.measurement_seconds) } });
  let stdout = '', stderr = '';
  child.stdout.on('data', chunk => { stdout += chunk; });
  child.stderr.on('data', chunk => { stderr += chunk; });
  const interval = setInterval(() => {
    try {
      const lines = execFileSync('ps', ['-o', 'pid=,%cpu=,rss=', '-p', `${serverPid},${child.pid}`], { encoding: 'utf8' }).trim().split('\n');
      samples.push({ at: new Date().toISOString(), processes: lines.map(line => { const [pid, cpu_percent, rss_kib] = line.trim().split(/\s+/).map(Number); return { pid, cpu_percent, rss_kib }; }) });
    } catch (error) { samples.push({ at: new Date().toISOString(), error: String(error) }); }
  }, 1000);
  const exitCode = await new Promise(resolveExit => child.on('exit', resolveExit));
  clearInterval(interval);
  const record = { id, started_at: startedAt, finished_at: new Date().toISOString(), framework, mode, vus, repeat, config_sha256: hash, git_commit: gitCommit, fixture_sha256: health.fixture_sha256, k6_version: '2.4.0', warmup_seconds: config.warmup_seconds, measurement_seconds: config.measurement_seconds, request_mix: config.request_mix, server_pid: serverPid, generator_pid: child.pid, prewarm, exit_code: exitCode, raw_path: `data/supplement/load/raw/${id}.k6.json`, stdout_tail: stdout.slice(-5000), stderr_tail: stderr.slice(-2000), samples };
  writeFileSync(metaPath, `${JSON.stringify(record, null, 2)}\n`, { flag: 'wx' });
  process.stdout.write(`${id}: exit ${exitCode}, ${samples.length} resource samples\n`);
}
