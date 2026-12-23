# Reproduction status

The implementation gates are being verified. No performance dataset or paper results have been released. The shared API test suite, production builds, HTML/cache checks, and browser parity checks are currently available. The local licensed PDF files in `data/` are intentionally not part of Git. See `references/source-inventory.md` for their hashes and `PROGRESS.md` for gate status.

## Current commands

1. With Node.js 24.22.1, run `cd apps/api && npm run seed && npm test`.
2. Keep `ALLOW_TEST_MUTATION=1 npm start` running in `apps/api` on loopback.
3. Run `cd apps/next && npm ci && npm run build && npm start`.
4. Run `cd apps/nuxt && npm ci && npm run build && NITRO_HOST=127.0.0.1 NITRO_PORT=4500 npm start`.
5. From the repository root, run `node tests/verify-next.mjs` and `node tests/verify-nuxt.mjs` sequentially. Each resets the API version but does not clear a framework's page cache; rebuilding may be needed for a clean initial version.
6. Run `npm run test:browser` from `apps/next` for Next.js, or set `NEXT_BASE_URL=http://127.0.0.1:4500` for Nuxt. This launches an installed Chrome via Playwright.

The experiment harness, calibrated profiles, raw measurements, analysis, and model are not yet present. Do not cite implementation checks as performance results.
