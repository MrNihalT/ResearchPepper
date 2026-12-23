# Web rendering research

This repository implements the phased plan in [CODEX.md](CODEX.md). It contains a **two-framework exploratory pilot**, its raw and derived evidence, and an editable four-page paper for Nihal T to review. The full main experiment and held-out selection-model validation have not been completed. [PROGRESS.md](PROGRESS.md) gives each phase's current gate state.

## See the pages and items

The fixed 48-product dataset is `apps/api/fixtures/catalogue.json`. With the three production servers running, visit `http://127.0.0.1:4400/ssr/catalogue` for Next.js or `http://127.0.0.1:4500/ssr/catalogue` for Nuxt. Replace `ssr` with `csr`, `ssg`, or `isr`, and `catalogue` with `content` or `interactive`. The local `isr` label on Nuxt represents its Node-server SWR route; see `evidence/mode-verification.md` for the difference.

## Build and functional checks

Use Node 24.22.1. In separate terminals from the repository root:

```sh
cd apps/api && npm run seed && npm test && ALLOW_TEST_MUTATION=1 npm start
cd apps/next && npm ci && npm run build && npm start
cd apps/nuxt && npm ci && npm run build && NITRO_HOST=127.0.0.1 NITRO_PORT=4500 npm start
```

Then run `node tests/verify-next.mjs` and `node tests/verify-nuxt.mjs` sequentially. The API mutation endpoint is a local test feature; do not expose these servers publicly. Framework cache state can survive an API reset, so rebuild for a clean static/cache verification. For browser interaction flows, run `cd apps/next && npm run test:browser`; set `NEXT_BASE_URL=http://127.0.0.1:4500` to target Nuxt.

## Check measured performance

The published pilot is frozen in `reproducibility/pilot-raw.tar.gz`. Run `python3 reproducibility/verify_raw.py` and `python3 reproducibility/replay.py` to check archive checksums and independently derive the four released tables. For a direct local analysis after extracting the archive, run `python3 analysis/analyze.py`; then `MPLCONFIGDIR=tmp/matplotlib python3 analysis/plot_columns.py` to regenerate the manuscript figures. See `data/derived/navigation-summary.csv` for per-cell medians/ranges (three visits per cell), `navigation-pairs.csv` for the 72 matched blocks, and `evidence/pilot-audit.md` for interpretation and limits. The frozen plan is in `config/pilot-plan.json` and the recorded environment in `reproducibility/environment.json`.

The manuscript is `paper/main.docx`, the visual review copy is `paper/review.pdf`, and its source is `paper/build.py`. The source abstract, reference PDF, and conference poster under `data/` are ignored by Git; their hashes are in `references/source-inventory.md`. The licensed reference PDF is excluded from the release.

The study is local and exploratory. Three repetitions per cell and one host do not establish a general rendering-mode ranking. Submission eligibility, route, cutoff time, and complete organizer template still require confirmation.
