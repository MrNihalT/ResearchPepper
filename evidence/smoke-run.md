# Pilot harness smoke — 2026-12-23

`cd apps/next && npm run pilot:smoke` exited 0 and wrote a valid raw JSON row and Playwright trace. This is a pipeline check, not a comparative result. The trial used Next.js SSR/content, fast network target, CPU 1×, Chrome 159.0.8154.113, API fixture hash `08e1b2755a6d47d99e2ae4fa346e606c8b4f2a56bb31cead0bd337bc95fad1fc`. Its raw record includes a Git dirty flag because the harness was still under development; it is excluded from any later pilot-plan analysis.

| Artifact | SHA-256 |
| --- | --- |
| `data/raw/2026-12-23T07-10-28-254Z-e1f67826.json` | `57481edffc501f8de11cdc2b0b6400dae853b31031ac8b4a9b669b64f2694ec5` |
| `data/raw/traces/2026-12-23T07-10-28-254Z-e1f67826.zip` | `01b10e0a7ac590981af274cadf3d3a7158ca4cd17c9d379f09544ef57628e7c8` |

These files remain local under ignored `data/raw/`; they can be regenerated, but byte-identical traces are not expected. A later release archive must include raw observations and checksums if results are reported.
