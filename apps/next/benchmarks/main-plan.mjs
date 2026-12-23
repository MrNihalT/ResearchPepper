import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFile, writeFile } from 'node:fs/promises';
import YAML from 'yaml';

const root = new URL('../../../', import.meta.url);
const configBytes = await readFile(new URL('protocol/main-study.yaml', root));
const config = YAML.parse(configBytes.toString());
assert.equal(config.status, 'main_lab_study');
assert.deepEqual(config.modes, ['csr', 'ssr', 'ssg', 'isr']);
assert.deepEqual(config.frameworks, ['next', 'nuxt']);
assert.equal(config.repetitions, 5);
const configHash = sha(configBytes);
let state = config.seed >>> 0;
const random = () => { state = (Math.imul(state, 1664525) + 1013904223) >>> 0; return state / 2 ** 32; };
const rows = [];
for (const workload of config.workloads) for (const network of Object.keys(config.networks)) for (const cpu of config.cpu_slowdown) for (let repetition = 1; repetition <= config.repetitions; repetition++) {
  const blockId = `${workload}-${network}-cpu${cpu}-rep${repetition}`;
  const cells = config.frameworks.flatMap(framework => config.modes.map(mode => ({ framework, mode })));
  for (let i = cells.length - 1; i > 0; i--) { const j = Math.floor(random() * (i + 1)); [cells[i], cells[j]] = [cells[j], cells[i]]; }
  for (const cell of cells) rows.push({ index: rows.length, block_id: blockId, scenario_group: `${workload}-${network}-cpu${cpu}`, repetition, workload, network, cpu, ...cell });
}
assert.equal(rows.length, 480);
const plan = { schema_version: 1, kind: 'main_local_navigation_study', config_sha256: configHash, plan_sha256: sha(JSON.stringify(rows)), random_seed: config.seed, rows };
await writeFile(new URL('config/main-plan.json', root), `${JSON.stringify(plan, null, 2)}\n`);
console.log(JSON.stringify({ cells: rows.length, config_sha256: configHash, plan_sha256: plan.plan_sha256 }));

function sha(value) { return createHash('sha256').update(value).digest('hex'); }
