# Main local study and held-out selector audit — 2026-12-23

## Frozen design and collection

The main plan was committed in `6ecb101` before its first observation. `config/main-plan.json` has plan hash `5a3724ac882cef06cb0459189ff36532905e3d2c3bd891841595722abcaca62c`; `model/main-policy.json` has SHA-256 `a9e37febb8a3ad58a54291baaea04b3349f76fac2e5d6be8f4c8fc4dbf2b9b93`. The pilot had already been viewed, so this protocol is pilot-informed. The main matrix is 2 frameworks × 4 routes × 3 workloads × 2 network targets × 2 CPU targets × 5 repetitions = **480 planned visits**, distinct from the earlier 216 pilot visits. The last three slow-network/nominal-CPU-6 scenario groups across both frameworks (120 visits) were reserved as the internal holdout before collection.

`analysis/main.py` found **481 raw attempts: 480 valid observations covering all 480 unique plan indices, plus one retained invalid attempt**. There were no missing or duplicate valid indices, no audit errors, and one collection Git commit (`6ecb101`), Chrome version (`159.0.8154.113`), and canonical fixture hash (`08e1b2755a6d47d99e2ae4fa346e606c8b4f2a56bb31cead0bd337bc95fad1fc`). Sum of trial durations was 1102.88 s, median 1.78 s. Four chronological quartiles of 120 valid visits had cell-centered median residual 0 ms; mean residuals were −0.13, +0.23, −0.07, and −0.13 ms. This coarse check found no obvious drift; it is not a time-series analysis.

The invalid raw run `2026-12-23T08-09-46-856Z-b4aee1e9` (plan index 320, Nuxt SWR interactive/fast/CPU target 1) displayed source version 2 after the API had been reset to version 1. The harness flagged it invalid. The runner later generated a **new run ID** for that plan index; the original failed JSON and trace remain in `reproducibility/main-raw.tar.gz`. No raw observation was edited or silently deleted. This also illustrates that two prewarm reads do not guarantee cache state after a prior version change.

Next ISR's second prewarm response had `HIT` in 57/60 valid visits and `STALE` in 3/60. Nuxt SWR provides no equivalent `x-nextjs-cache` header; two successful direct prewarm reads were recorded for each valid route. The fourth-route comparison is therefore **requested warm-page-cache behavior**, not proven identical cache states. Every valid visit used a fresh browser context. LCP element tags were recorded: the content workload used `H2`; the catalogue and interactive workloads used `P` in both frameworks and all four modes. This improves element-level comparability but does not make the implementations byte-identical.

## Browser result summary

Pooled across three workloads and two CPU targets, each row below has 30 valid visits per mode. Values are median LCP in milliseconds in CSR / SSR / SSG / prewarmed ISR or SWR order. Paired median effects come from 30 within-framework matched blocks per network profile.

| Framework | Network | Mode medians (ms) | Median SSR−CSR (ms) | Median SSG−CSR (ms) | Median cache−CSR (ms) |
| --- | --- | --- | ---: | ---: | ---: |
| Next.js | fast | 350 / 128 / 126 / 126 | −228 | −224 | −218 |
| Nuxt | fast | 372 / 126 / 128 / 130 | −242 | −244 | −238 |
| Next.js | slow | 1770 / 664 / 668 / 668 | −1106 | −1100 | −1104 |
| Nuxt | slow | 2010 / 670 / 670 / 676 | −1340 | −1334 | −1330 |

Every one of the 30 SSR−CSR, 30 SSG−CSR, and 30 cache−CSR paired differences per framework/network row was negative. The 5000-resample intervals in `main-effect-bootstrap.csv` are **descriptive conditional intervals** for these fixed local scenario strata. Their narrowness must not be read as a population guarantee, framework ranking, or proof of statistical equivalence. No p-values or multiple-comparison superiority claims are made. Per-cell n=5 values and observed ranges appear in `main-summary.csv` and the manuscript figures.

## Held-out selector: result includes a negative comparison

The rule in `model/main-policy.json` excludes catalogue SSG for the stated five-second freshness need, chooses lowest training median LCP among eligible modes, and resolves options within 20 ms through a frozen workload preference. Training used 360 visits and did not inspect the 120 held-out slow-network/CPU-target-6 visits. The holdout has six framework × workload groups, five repetitions per mode. The trained selector chose SSG content, prewarmed ISR/SWR catalogue, and SSG interactive for both frameworks.

| Framework | Workload | Selected | Selected LCP | Best eligible | Regret | Manual-map LCP |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Next.js | content | SSG | 664 | 664 | 0 | 664 |
| Next.js | catalogue | ISR | 672 | 668 | 4 | 672 |
| Next.js | interactive | SSG | 676 | 664 | 12 | 1812 |
| Nuxt | content | SSG | 672 | 664 | 8 | 672 |
| Nuxt | catalogue | SWR | 680 | 676 | 4 | 680 |
| Nuxt | interactive | SSG | 680 | 672 | 8 | 2028 |

Median selector regret was **6 ms**, and all six selected groups were within the predeclared 20 ms near-tie band of the measured eligible best. **Fixed SSR had zero median regret**, fixed ISR/SWR 4 ms, and fixed CSR 1244 ms. The selector therefore did **not** beat the strongest fixed baseline. It matched the manual page map in four groups and improved the two interactive groups by 1136 and 1348 ms against manual CSR, but the six-group median manual-minus-selector difference was 0 ms (descriptive resample interval 0 to 1242 ms). No general selector superiority or field benefit is claimed.

## Reproduction, source and claim limits

`reproducibility/main-raw.tar.gz` contains 964 files (raw JSON, traces, progress and manifest). SHA-256: `aad590b2da93c5d70f96fe1da939c822c5f5c3b5b2ec8f3c14e323e5a1ade87d`; manifest SHA-256: `0fe8749f14d939a4fb180828f32d33ad67a99e228dcdfc25cdcb9b2c984b7992`. `python3 reproducibility/replay_main.py` checksum-verified every member, unpacked into a clean temporary tree, reran the analysis, and matched all ten released derived outputs byte for byte. This is scripted replay by the same agent, not independent human scientific review.

One host, loopback/CDP emulation, synthetic data, three page types, one browser build, five repeats/cell, framework shell differences, and imperfect cache-state matching limit interpretation. The nominal Chrome CPU 6× target produced about a 3× calibration-loop slowdown. Server resources, concurrent load, real network paths, field INP/Core Web Vitals, SEO ranking, and external model validation were not measured. The separate freshness sequence has one version-change event; the 24 click attempts use 25 ms polling and are not INP. The manuscript references the supplied full base paper, two verified primary full texts, and official Next/Nuxt documentation; targeted literature review does not prove unique novelty. The same agent collected, analyzed, drafted, and checked this study; Nihal T must review claims/citations and decide submission.
