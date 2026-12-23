# Pilot protocol v0.1 — frozen before browser results

Date: 2026-12-23, Asia/Kolkata. This is a **pilot-only** protocol. No browser results have been viewed. The researcher/supervisor must approve any material scope reduction from the supplied abstract before a conference manuscript claims completion. This document is intended to be versioned in Git; record any revision in `DECISIONS.md` before collecting confirmatory data.

## Research boundary and gap

The supplied abstract proposes CSR, SSR, SSG, and ISR across selected frontend technologies and three workloads, under varying network and client processing conditions, followed by a context-aware selection model. The three full primary studies read for Phase 01 compare CSR/SSR/hybrid or React/Next, but none reports the same within-framework four-mode, three-workload matrix with explicit freshness behavior and held-out page-level selection validation. This is a bounded literature observation, not a claim of global novelty. See `references/search-log.md` and `references/literature-matrix.csv`.

## Pilot questions and hypotheses

- RQ1: Within a framework and workload, how do verified mode implementations differ in initial load, interaction readiness, and freshness? Expect effect sizes to vary by workload; no directional result is assumed.
- RQ2: Do calibrated browser network and CPU profiles modify those within-framework differences? Test mode × network and mode × CPU descriptively.
- RQ3: Can a predeclared utility select eligible modes on held-out scenario groups better than fixed-mode and manual-map baselines? This remains a proposal if there are too few independent scenario groups or no full data.
- RQ4, cross-framework consistency, is evaluated only if Next.js and Nuxt mode equivalence passes Phase 05/08. Server-to-backend latency is a focused later trial, not part of the main pilot matrix.

## Implementation and experimental unit

Shared API fixture: 48 seeded synthetic products, fixed article, version mutation, and bounded `delay_ms`, with canonical SHA-256 in every response. Workloads: content article, paginated/filterable catalogue, and interactive search/cart/quantity flow. Each of the 12 route cells per framework must expose the same meaningful content and supported actions. Client-only cart state cannot be represented as a shared static artifact; mark unsupported cells N/A with reason.

Unit: one direct-navigation page visit in a fresh browser context under one framework × mode × workload × network × CPU condition. Same-site navigation, cache hit, backend-delay, freshness, and interaction trials are separate experiments. No population/field inference is intended.

Candidate pilot matrix: Next.js first, 4 modes × 3 workloads × 2 calibrated client networks × 2 CPU profiles × 3 repetitions = 144 visits. Add Nuxt only after Next.js parity and time review, yielding a candidate 288 visits. The three repeats are exploratory and not sufficient for precise effects. A final matrix and repeat count must be frozen after a timed pilot and variance review, before confirmatory runs. Any missing cell is reported as missing, never silently substituted.

Profiles are *targets pending empirical calibration*: fast 10 Mbps/40 ms RTT and slow 1.6 Mbps/300 ms RTT; CPU 1× and 6×. Viewport 390 × 844 CSS pixels. Use one pinned browser build. One framework runs at a time on local production servers and the same API version. Disable browser cache for cold navigation; explicitly reset server/page cache and log warm versus cold. Randomize mode order within workload/network/CPU blocks with a recorded seed, warm servers first, and repeat a reference cell each session.

## Outcomes and instruments

Primary pilot outcomes: LCP in milliseconds; visible-content-to-control-ready latency in milliseconds for the scripted flow; and article freshness lag in seconds for eligible cached modes. The latter is a focused trial, not pooled with navigation trials. Secondary: FCP, CLS, document TTFB, encoded transfer bytes, and frontend/backend CPU and peak memory if collection is reliable. No interaction means no INP observation. A scripted lab interaction may yield an INP-like observation only if the method and browser support are recorded; never call TBT INP. HTML visibility is checked, not search ranking.

Each raw row must contain run ID, timestamp, Git commit, route, framework/mode/workload, browser and API versions, fixture hash, data version, profile and measured calibration, browser and page-cache states, run order, instrument exit code, HTTP status, validity flag, and trace path. Preserve failed runs. `data/raw/` is append-only.

## Exclusions, analysis, and model

Predeclared invalid trials: browser crash, failed navigation, non-2xx document, missing trace for a required metric, incomplete profile calibration, content/parity failure, or known cache-state contamination. Record and count every failure; do not replace a failed observation without a new run ID and reason. High but valid timings stay in the analysis. A paused/failed backend invalidates the affected block, not merely the slowest cell.

Start with medians, IQR, all individual points, and descriptive within-framework paired/block comparisons. If a confirmatory design becomes feasible, preselect bootstrap intervals clustered by block and a family-wise correction for primary comparisons before seeing outcomes. Three-repeat pilot estimates are exploratory only; no unqualified significance claims.

The model is a design-time rule with eligibility constraints for freshness and HTML visibility. Its utility weights and normalization must be fixed using training data only. Hold out whole workload × network × CPU groups or a later session, never individual repeats from training scenarios. Compare to each eligible fixed mode and a frozen manual hybrid page map. If scenarios are too few for independent validation, report a proposed model only.

## Internal audit before main experiment

The abstract's four modes, three workload classes, varying network/CPU, and model are represented. Differences between Next.js and Nuxt cache semantics must be documented. Browser-only throttling does not delay SSR server-to-API fetch. Loopback and one-host contention limit generalization. No full paper, result table, or model-performance claim may use this draft alone. The full-paper venue route/cutoff/template and abstract eligibility remain unverified.

## Phase 12 pilot amendment — 2026-12-23

The implementation audit found that Next.js ISR is pre-generated during the build while Nuxt local SWR generates on first request. Their first-visit states cannot be treated as a balanced four-mode direct-navigation factor. The exploratory navigation pilot is therefore frozen as **two frameworks × three comparable initial modes (CSR, SSR, SSG) × three workloads × two calibrated network settings × two CPU target settings × three repetitions = 216 visits**. ISR/SWR is a separate freshness and warm-cache study, with mechanism names preserved. This is a scope reduction from the original abstract for a pilot paper; it must be described explicitly and accepted by the researcher/supervisor before submission.

Calibration evidence is in `evidence/profile-calibration.json`: the slow 256 KiB loopback transfer was much slower than the fast transfer, and the nominal Chrome 6× CPU setting made the chosen loop about three times slower. The settings are targets; measured separation, not exact device equivalence, is claimed. `evidence/profile-calibration-attempt1.json` preserves the failed short-loop CPU check. `evidence/backend-path.json` isolates a 200 ms server-to-API delay in SSR document response timing. One browser smoke trial established output and trace integrity; its timing is not used to choose outcomes or omit cells.

The pilot run plan is generated deterministically from `protocol/experiment.yaml` and saved with a hash in `config/pilot-plan.json` before the 216 visits. Within each workload × network × CPU × repetition block, framework and mode order is randomized with the predeclared seed. All trials use new browser contexts. No confirmatory p-values or model validation will be claimed from the three-repeat pilot. The manuscript approved by the researcher is an honestly labeled pilot/work-in-progress draft for review, pending venue eligibility and submission instructions.
