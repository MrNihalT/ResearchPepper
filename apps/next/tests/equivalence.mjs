import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFile, mkdir, writeFile } from 'node:fs/promises';
import { execFileSync } from 'node:child_process';
import { chromium } from 'playwright';

const api = 'http://127.0.0.1:4300';
const sites = { next: 'http://127.0.0.1:4400', nuxt: 'http://127.0.0.1:4500' };
const modes = ['csr', 'ssr', 'ssg', 'isr'];
const workloads = ['content', 'catalogue', 'interactive'];
const root = new URL('../../../', import.meta.url);

function sha(value) { return createHash('sha256').update(value).digest('hex'); }
const css = {};
for (const [name, file] of Object.entries({ next: 'apps/next/app/styles.css', nuxt: 'apps/nuxt/app/assets/styles.css' })) {
  css[name] = sha(await readFile(new URL(file, root)));
}
assert.equal(css.next, css.nuxt, 'CSS source assets differ');
const health = await (await fetch(`${api}/health`)).json();
assert.ok(health.fixture_sha256, 'API fixture hash missing');

await fetch(`${api}/test/reset`, { method: 'POST' });
const browser = await chromium.launch({ channel: 'chrome', headless: true });
const rows = [];
try {
  for (const mode of modes) for (const workload of workloads) {
    const pair = {};
    for (const [framework, base] of Object.entries(sites)) {
      const context = await browser.newContext({ viewport: { width: 390, height: 844 } });
      const page = await context.newPage();
      const response = await page.goto(`${base}/${mode}/${workload}`, { waitUntil: 'networkidle' });
      assert.equal(response.status(), 200, `${framework}/${mode}/${workload}`);
      await page.getByTestId('meaningful-content').waitFor();
      pair[framework] = {
        text: (await page.locator('main').innerText()).replace(/\s+/g, ' ').trim(),
        version: await page.locator('[data-version]').getAttribute('data-version'),
        cards: await page.locator('.card').count(),
        document_bytes: (await response.body()).length
      };
      await context.close();
    }
    const sameText = pair.next.text === pair.nuxt.text;
    const sameCards = pair.next.cards === pair.nuxt.cards;
    rows.push({ mode, workload, same_text: sameText, same_card_count: sameCards, next_version: pair.next.version, nuxt_version: pair.nuxt.version, next_document_bytes: pair.next.document_bytes, nuxt_document_bytes: pair.nuxt.document_bytes });
    console.log(`${sameText && sameCards ? 'MATCH' : 'DIFF'} ${mode}/${workload} version ${pair.next.version}/${pair.nuxt.version}`);
  }
} finally { await browser.close(); }

const report = {
  kind: 'implementation_equivalence_audit_not_performance_result',
  generated_at: new Date().toISOString(),
  git_commit: execFileSync('git', ['rev-parse', 'HEAD'], { cwd: root.pathname, encoding: 'utf8' }).trim(),
  api_fixture_sha256: health.fixture_sha256,
  source_css_sha256: css.next,
  caveat: 'Nuxt local SWR is first-request generated; Next ISR is build-time generated. Document byte sizes are diagnostic only and not a balanced performance metric.',
  rows
};
await mkdir(new URL('evidence/', root), { recursive: true });
await writeFile(new URL('evidence/equivalence-audit.json', root), `${JSON.stringify(report, null, 2)}\n`);
assert.ok(rows.every(row => row.same_text && row.same_card_count), 'Visible content parity failed');
