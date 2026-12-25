# Web rendering research

This repository contains a **two-framework, four-route main local study** with a whole-scenario internal model holdout, an earlier exploratory pilot, the editable five-page full paper ([paper/main.docx](paper/main.docx)), its PDF render ([paper/review.pdf](paper/review.pdf)), and an Overleaf LaTeX bundle ([paper/overleaf/](paper/overleaf/)) for Nihal T, Independent Researcher. The selector did not beat fixed SSR on held-out median regret. Later local Lighthouse, interaction, load, backend-delay and real-data checks are archived separately under `reproducibility/` and `data/supplement/`.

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

The **full paper's main dataset** is frozen in `reproducibility/main-raw.tar.gz`. Run `python3 reproducibility/replay_main.py` to verify all 964 archived raw files and reproduce all ten main derived outputs in a clean temporary tree. From extracted raw files, run `python3 analysis/main.py` and `MPLCONFIGDIR=tmp/matplotlib python3 analysis/main_plot.py` to regenerate tables and figures. See `data/main/derived/main-summary.csv` for per-cell medians/ranges (five visits per cell), `main-pairs.csv` for 120 matched blocks, `holdout-policy.csv` for all six selector evaluations, and `evidence/main-audit.md` for interpretation and limitations. The main plan is in `config/main-plan.json`; the policy is in `model/main-policy.json`; the environment is in `reproducibility/main-environment.json`.

The earlier pilot remains separately frozen in `reproducibility/pilot-raw.tar.gz`. Run `python3 reproducibility/replay.py` to reproduce its four derived files; see `evidence/pilot-audit.md`. Pilot observations were not merged into the main result or held-out score.

## Check supplementary measurements

Run `python3 reproducibility/replay_supplements.py` to verify the five supplementary raw archive hashes and reproduce all twelve derived outputs in a clean temporary directory. The phase evidence notes are `evidence/lighthouse-supplement.md`, `evidence/load-supplement.md`, `evidence/interaction-supplement.md`, `evidence/realdata-supplement.md`, and `evidence/backend-delay-supplement.md`. Per-cell millisecond tables are under `data/supplement/*/derived/`. The interaction v1 pilot was excluded and archived separately; see `evidence/interaction-v1-pilot-defect.md`.

The UCI Online Retail snapshot is a documented 48-product historical convenience sample; see `references/uci-retail-source.md`. The original ZIP is not in Git. The source script requires `openpyxl` and the official ZIP hash; its derived product-only fixture is committed. The original synthetic API and both production builds were restored after the separate real-data run.

The **current five-page full manuscript** is `paper/main.docx`, its visual review copy is `paper/review.pdf`, and its source is `paper/build_full.py`. The prior main-study-only and pilot versions are preserved under `paper/`. The supplied abstract, reference PDF, and conference poster under `data/` are ignored by Git; their hashes are in `references/source-inventory.md`. The licensed reference PDF is excluded from the release.

The main study is local and pilot-informed. Five repetitions per cell and one host do not establish a general rendering-mode ranking or field benefit. The researcher reports that the abstract was accepted and selected “Independent Researcher” as affiliation; the acceptance notice, upload route, cutoff time, complete organizer template, and final author scientific approval remain outstanding. No submission has been made.
