import assert from 'node:assert/strict';

const site = process.env.NEXT_BASE_URL ?? 'http://127.0.0.1:4400';
const api = process.env.API_BASE_URL ?? 'http://127.0.0.1:4300';
const modes = ['csr', 'ssr', 'ssg', 'isr'];
const workloads = ['content', 'catalogue', 'interactive'];
const meaningful = {
  content: 'A Guide to Thoughtful Spaces',
  catalogue: 'Amber Lamp',
  interactive: 'Amber Lamp'
};

async function read(mode, workload) {
  const response = await fetch(`${site}/${mode}/${workload}`, { cache: 'no-store' });
  const html = await response.text();
  assert.equal(response.status, 200, `${mode}/${workload}`);
  assert.match(html, new RegExp(`data-mode="${mode}"`));
  assert.match(html, new RegExp(`data-workload="${workload}"`));
  if (mode === 'csr') {
    assert.doesNotMatch(html, new RegExp(meaningful[workload]));
    assert.match(html, /Loading content/);
  } else {
    assert.match(html, new RegExp(meaningful[workload]));
  }
  return { html, cache: response.headers.get('x-nextjs-cache') };
}

try {
  await fetch(`${api}/test/reset`, { method: 'POST' });
  for (const mode of modes) for (const workload of workloads) await read(mode, workload);
  console.log('12/12 routes return expected meaningful HTML behavior');

  const isrBefore = await read('isr', 'content');
  assert.ok(isrBefore.html.includes('data-version="1"'), 'ISR initial version was not 1');
  const bump = await fetch(`${api}/test/version`, { method: 'POST' });
  assert.equal((await bump.json()).data_version, 2);

  const ssr = await read('ssr', 'content');
  const ssg = await read('ssg', 'content');
  assert.ok(ssr.html.includes('data-version="2"'), 'SSR did not refresh to version 2');
  assert.ok(ssg.html.includes('data-version="1"'), 'SSG did not retain version 1');
  console.log('SSR refreshed at request; SSG remained build-time version');

  await new Promise(resolve => setTimeout(resolve, 5500));
  const stale = await read('isr', 'content');
  assert.ok(stale.html.includes('data-version="1"'), 'ISR did not serve stale version');
  let fresh;
  for (let attempt = 0; attempt < 20; attempt++) {
    await new Promise(resolve => setTimeout(resolve, 250));
    fresh = await read('isr', 'content');
    if (fresh.html.includes('data-version="2"')) break;
  }
  assert.ok(fresh.html.includes('data-version="2"'), 'ISR did not regenerate to version 2');
  console.log(`ISR stale response then refreshed; cache headers: before=${isrBefore.cache}, stale=${stale.cache}, fresh=${fresh.cache}`);
} finally {
  await fetch(`${api}/test/reset`, { method: 'POST' });
}
