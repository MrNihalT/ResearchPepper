# Exploratory pilot audit — 2026-12-23

## Frozen plan and collection

- Plan: `config/pilot-plan.json`, SHA-256 `0312e6a6c029ff73fcbaf3adb3f8d9fdde4b4b272889b91e3d8e630b575f67ef`; committed as `4aceb48` before collection.
- Balanced design: 2 frameworks × 3 comparable modes × 3 workloads × 2 network targets × 2 CPU targets × 3 repetitions = 216 visits. Next ISR and Nuxt local SWR were excluded from this navigation matrix because their first-request cache states differ.
- Collection: 216/216 plan indices present, unique, and valid. One browser version, one Git commit, one canonical API fixture hash. No failed planned run. Three observations per mode cell; 72 matched CSR/SSR/SSG blocks. A pre-plan smoke observation and a separate focused probe are excluded by plan hash/type.
- Duration: sum of trial durations 498.74 s, median 2.22 s. This is a local runtime estimate, not a statistical power calculation. Three repetitions per cell cannot support a reliable main-study sample-size or generalizability claim.
- Order check: after subtracting each cell's three-run median LCP, chronological quartiles (54 visits each) all had median residual 0 ms and mean residuals +0.3, −0.1, +0.1, −0.1 ms. The largest within-cell LCP range was 28 ms. This coarse check found no obvious pilot drift; it is not a full warm-up or temporal-dependence study.

## Descriptive results and checks

`analysis/analyze.py` writes the validity report, 72 cell summaries, 72 paired blocks, and 24 exploratory fixed-scenario bootstrap intervals. `analysis/plot_columns.py` makes manuscript figures from the summaries. All 72 SSR–CSR and 72 SSG–CSR paired LCP differences were negative. Pooled across workload and CPU targets within each framework and network profile (18 observations per mode):

| Framework | Network | CSR median LCP | SSR | SSG | Median paired SSR–CSR | Median paired SSG–CSR |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Next.js | fast | 352 ms | 126 ms | 130 ms | −222 ms | −212 ms |
| Nuxt | fast | 370 ms | 124 ms | 126 ms | −240 ms | −244 ms |
| Next.js | slow | 1764 ms | 664 ms | 668 ms | −1106 ms | −1096 ms |
| Nuxt | slow | 2010 ms | 668 ms | 666 ms | −1340 ms | −1344 ms |

The 5000-resample intervals are descriptive only: six paired observations per framework × workload × network comparison, resampled inside fixed CPU strata, with many related comparisons. There are no inferential p-values, multiplicity-adjusted tests, or held-out scenarios. The small ranges and zero CLS readings are not population guarantees.

## Focused freshness and interaction probe

Raw record: `data/raw/focused-2026-12-23T07-32-09-964Z-96c6a2e9.json`, SHA-256 `e8a46c46f9cc887142b38435e09d9dfb41a73453b0bb2d9cef73264f37fbe11a` (14 HTML response events, 24 cart-probe trials). The prior attempt clicked before hydration and failed without a raw success record; the script was changed to retry at 25 ms intervals. The final probe reset the API, changed version 1→2, observed SSR=2 and SSG=1 in both frameworks, and observed stale 1 then fresh 2 after expiry on the ISR/SWR routes. Initial warm-up responses also show stale cache residue from previous tests; use only the controlled post-change sequence for the freshness claim. The median content-visible-to-cart-update proxy was 26.55 ms; maximum two click attempts. The retry interval dominates the proxy, so it is not INP or a measured user interaction latency.

## Threats and claim audit

- One host and loopback path; browser network emulation is not a real mobile network. The nominal 6× CPU target yielded about 3× calibration-loop slowdown.
- Synthetic products and three page types; framework shells and transfer sizes differ. Same visible text, card count, CSS source and user flows were checked, but byte-level parity is impossible across runtimes.
- LCP element was inspected on sample catalogue routes, not recorded in all 216 traces as a named element. Do not claim identical element or cause across every route.
- No CDN, independent server cost, concurrent load, field Web Vitals, SEO ranking, held-out policy evaluation, or full main experiment.
- The paper cites only the supplied full base paper, two primary full texts, and official framework docs. It states a targeted literature comparison, not exhaustive novelty.
- The manuscript reports pilot observations, cache sequence, and limitations. It does not claim an optimal hybrid or validated selection model.

## Reproduction

`python3 reproducibility/verify_raw.py` checked all 437 archive files against `raw-manifest.json`. `python3 reproducibility/replay.py` unpacked verified raw files into an isolated temporary tree, ran `analysis/analyze.py` there, and matched SHA-256 for all four derived files in `data/derived/`. Figures were regenerated from those tables. This is a clean scripted replay by the same agent, not an independent human review.
