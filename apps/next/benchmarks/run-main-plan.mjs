import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { execFileSync, spawnSync } from 'node:child_process';
import { appendFile, mkdir, readFile } from 'node:fs/promises';

const root = new URL('../../../', import.meta.url);
const plan = JSON.parse(await readFile(new URL('config/main-plan.json', root), 'utf8'));
assert.equal(plan.plan_sha256, createHash('sha256').update(JSON.stringify(plan.rows)).digest('hex'));
assert.equal(plan.rows.length, 480);
const configHash = createHash('sha256').update(await readFile(new URL('protocol/main-study.yaml', root))).digest('hex');
assert.equal(plan.config_sha256, configHash);
const dirty = execFileSync('git', ['status', '--porcelain'], { cwd: root.pathname, encoding: 'utf8' }).trim();
assert.equal(dirty, '', 'commit the main run plan and harness before collecting outcomes');
const progressPath = new URL('data/main/raw/main-progress.jsonl', root);
await mkdir(new URL('data/main/raw/', root), { recursive: true });
let completed = new Set();
try { completed = new Set((await readFile(progressPath, 'utf8')).trim().split('\n').filter(Boolean).map(line => JSON.parse(line)).filter(entry => entry.exit_code === 0).map(entry => entry.index)); } catch (error) { if (error.code !== 'ENOENT') throw error; }
let consecutiveFailures = 0;
for (const row of plan.rows) {
  if (completed.has(row.index)) continue;
  const args = [new URL('apps/next/benchmarks/main-run.mjs', root).pathname,
    '--framework', row.framework, '--mode', row.mode, '--workload', row.workload,
    '--network', row.network, '--cpu', String(row.cpu), '--plan-index', String(row.index),
    '--plan-hash', plan.plan_sha256, '--block-id', row.block_id, '--scenario-group', row.scenario_group];
  const result = spawnSync(process.execPath, args, { cwd: root.pathname, encoding: 'utf8', timeout: 90000 });
  const output = result.stdout?.trim().split('\n').at(-1) ?? '';
  const entry = { index: row.index, exit_code: result.status, output, error: result.error ? String(result.error) : null };
  await appendFile(progressPath, `${JSON.stringify(entry)}\n`);
  console.log(`${row.index + 1}/${plan.rows.length} ${row.framework}/${row.mode}/${row.workload}/${row.network}/cpu${row.cpu}: ${result.status === 0 ? 'ok' : 'FAILED'}`);
  consecutiveFailures = result.status === 0 ? 0 : consecutiveFailures + 1;
  if (consecutiveFailures >= 3) throw new Error('three consecutive failed trials; inspect raw evidence before resume');
}
