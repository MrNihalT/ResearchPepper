import assert from 'node:assert/strict';

const site = process.env.NUXT_BASE_URL ?? 'http://127.0.0.1:4500';
const api = process.env.API_BASE_URL ?? 'http://127.0.0.1:4300';
const modes = ['csr', 'ssr', 'ssg', 'isr'];
const workloads = ['content', 'catalogue', 'interactive'];
const meaningful = { content: 'A Guide to Thoughtful Spaces', catalogue: 'Amber Lamp', interactive: 'Amber Lamp' };

async function read(mode, workload) {
  const response = await fetch(`${site}/${mode}/${workload}`, { cache: 'no-store' });
  const html = await response.text();
  assert.equal(response.status, 200, `${mode}/${workload}`);
  if (mode === 'csr') assert.ok(!html.includes(meaningful[workload]), `${mode}/${workload} rendered meaningful HTML`);
  else {
    assert.ok(html.includes(`data-mode="${mode}"`), `${mode}/${workload} missing mode marker`);
    assert.ok(html.includes(meaningful[workload]), `${mode}/${workload} missing meaningful content`);
  }
  return { html, cacheControl: response.headers.get('cache-control') };
}

function version(html) { return /data-version="(\d+)"/.exec(html)?.[1]; }

try {
  await fetch(`${api}/test/reset`, { method: 'POST' });
  for (const mode of modes) for (const workload of workloads) await read(mode, workload);
  console.log('12/12 Nuxt routes return expected initial HTML behavior');
  const before = await read('isr', 'content');
  assert.equal(version(before.html), '1');
  const bump = await fetch(`${api}/test/version`, { method: 'POST' });
  assert.equal((await bump.json()).data_version, 2);
  assert.equal(version((await read('ssr', 'content')).html), '2');
  assert.equal(version((await read('ssg', 'content')).html), '1');
  console.log('Nuxt SSR refreshed at request; SSG retained build-time version');
  await new Promise(resolve => setTimeout(resolve, 5500));
  const stale = await read('isr', 'content');
  assert.equal(version(stale.html), '1');
  let fresh;
  for (let attempt = 0; attempt < 20; attempt++) {
    await new Promise(resolve => setTimeout(resolve, 250));
    fresh = await read('isr', 'content');
    if (version(fresh.html) === '2') break;
  }
  assert.equal(version(fresh.html), '2');
  console.log(`Nuxt SWR served stale then fresh, Cache-Control: ${stale.cacheControl}`);
} finally {
  await fetch(`${api}/test/reset`, { method: 'POST' });
}
