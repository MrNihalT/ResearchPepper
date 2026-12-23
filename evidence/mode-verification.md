# Mode and workload verification — 2026-12-23

Development machine: macOS arm64; Node 24.22.1; Next.js 16.4.6 / React 19.3.1; Nuxt 4.7.1 / Nitro 2.14.0 / Vue 3.5.48; shared API fixture SHA-256 `08e1b2755a6d47d99e2ae4fa346e606c8b4f2a56bb31cead0bd337bc95fad1fc`.

Commands and observed results:

| Check | Result |
| --- | --- |
| `cd apps/next && npm run build` | Exit 0; Next printed CSR/SSR as dynamic and SSG/ISR routes as prerendered static HTML. |
| `node tests/verify-next.mjs` | Exit 0; 12/12 initial HTML checks; SSR showed changed source immediately; SSG stayed at build version; ISR served stale then fresh. |
| `cd apps/next && npm run test:browser` | Exit 0; content, catalogue pagination/filter, and interactive search/cart passed in all four modes. |
| `cd apps/nuxt && npm run build` | Exit 0; node-server build and six prerendered routes, including three SSG routes. |
| `node tests/verify-nuxt.mjs` | Exit 0; 12/12 initial HTML checks; SSR fresh, SSG fixed, local SWR stale then fresh with `s-maxage=5, stale-while-revalidate`. |
| `cd apps/next && NEXT_BASE_URL=http://127.0.0.1:4500 npm run test:browser` | Exit 0; same 12 browser interaction flows passed in Nuxt. |
| `cd apps/next && node tests/equivalence.mjs` | Exit 0; all 12 visible-content and card-count pairs matched. See `evidence/equivalence-audit.json`. CSS source files have identical SHA-256. |

Visual review: four 390 × 844 screenshots of Next.js interactive routes and the Nuxt SSR interactive screenshot were inspected; the captured layouts showed the same text, cards, controls, and spacing. Screenshots are under ignored `tmp/screenshots/` and should be recaptured for an independent audit. No pixel-perfect claim is made.

Important mode difference: Next.js ISR routes were generated during `next build`; Nuxt local `swr: 5` routes were generated on the first request. Their first-request states are not equivalent. Warm cached hits and post-expiry stale/fresh responses are candidates for a narrower comparison, subject to Phase 08/12 protocol checks. Nuxt's `swr` is not represented as CDN ISR. This distinction follows [Nuxt's rendering documentation](https://nuxt.com/docs/4.x/guide/concepts/rendering) and the observed local responses. [Next.js's ISR guide](https://nextjs.org/docs/app/guides/incremental-static-regeneration) documents the self-hosted production behavior.

The checks validate implementation behavior, not comparative speed or a research conclusion. No calibrated network or CPU profile has been run.
