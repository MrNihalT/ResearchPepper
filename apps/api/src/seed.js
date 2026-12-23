import { createHash } from 'node:crypto';
import { mkdirSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

export const SEED = 20261223;
const adjectives = ['Amber', 'Birch', 'Cedar', 'Dawn', 'Elm', 'Fern', 'Grove', 'Harbor'];
const nouns = ['Lamp', 'Chair', 'Table', 'Shelf', 'Vase', 'Desk', 'Clock', 'Rug'];

function random(seed) {
  let state = seed >>> 0;
  return () => {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    return state / 2 ** 32;
  };
}

export function generateFixture() {
  const next = random(SEED);
  const products = Array.from({ length: 48 }, (_, index) => {
    const id = `p-${String(index + 1).padStart(3, '0')}`;
    const name = `${adjectives[index % adjectives.length]} ${nouns[Math.floor(index / adjectives.length) % nouns.length]}`;
    return {
      id,
      name,
      category: ['lighting', 'furniture', 'decor'][index % 3],
      price_cents: 1200 + Math.floor(next() * 8800),
      description: `${name} is a sample catalogue item for a controlled rendering study.`
    };
  });
  return {
    schema_version: 1,
    seed: SEED,
    article: {
      id: 'article-001',
      title: 'A Guide to Thoughtful Spaces',
      paragraphs: [
        'A room can change with a small adjustment to light, proportion, or texture.',
        'This fixed article is shared across rendering modes so the content comparison is controlled.',
        'Products in the sample catalogue are synthetic and do not represent real inventory.'
      ]
    },
    products
  };
}

export const canonicalFixture = JSON.stringify(generateFixture());
export const fixtureHash = createHash('sha256').update(canonicalFixture).digest('hex');

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const target = new URL('../fixtures/catalogue.json', import.meta.url);
  mkdirSync(new URL('../fixtures/', import.meta.url), { recursive: true });
  writeFileSync(target, `${JSON.stringify(generateFixture(), null, 2)}\n`);
  process.stdout.write(`${fixtureHash}  canonical fixture\n`);
}
