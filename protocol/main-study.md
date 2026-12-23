# Main local study protocol v1 — freeze before new observations

Date: 2026-12-23, Asia/Kolkata. This follows the completed exploratory pilot because the researcher wants a full empirical paper. The previous pilot remains separate and is not merged with the new main dataset. The planned intervention is rendering mode within each framework; the 48-item API fixture and three workload routes remain unchanged. All collection code, config, and randomized order must be committed before the first main trial.

## Design

Two frameworks × four routes/modes × three workloads × two calibrated network targets × two nominal CPU targets × five repetitions = **480 new browser visits**. Within each workload × network × CPU × repetition block, framework/mode order is randomized with seed 202612231. Each navigation gets a fresh browser context. The `isr` route is prewarmed by direct HTTP reads immediately before its browser visit, recording prewarm response codes and Next cache headers. This compares **warm page-cache states** only; Next ISR and Nuxt Node SWR first requests remain non-equivalent. API data version must be 1 throughout. A failed trial stays in raw data; the runner stops after three consecutive failures. No valid row is silently dropped.

Primary outcome: browser LCP (ms), recorded with LCP element tag and text snippet where available. Secondary: FCP, CLS, document TTFB, encoded transfer bytes, and HTML data version. The Chrome/Playwright profile, viewport, single loopback host, and one browser build are the same as the pilot. Lighthouse, field INP, concurrent server cost, and real mobile conditions are not part of this study; they must remain limitations in the paper.

## Analysis and policy validation

Audit planned/found/valid/missing runs, hashes, trace integrity, API version, browser and Git identity, and cache prewarm log. Report per-cell medians, observed ranges and n=5. Compare each non-CSR mode to CSR within framework/workload/network/CPU/repetition blocks. Use paired block bootstrap for interval descriptions (5000 resamples) and explicitly state multiplicity and local-scenario limits. Avoid p-values or population-generalization claims from one host.

Before viewing main outcomes, reserve the three **slow-network, nominal CPU-6 scenario groups** (content, catalogue, interactive), across both frameworks, as the held-out test. That is 120 visits; the remaining 360 visits are training. No condition from a held-out group may influence mode selection or utility normalization. `model/main-policy.json` freezes eligibility and tie rules. For each framework × workload × network, pool training CPU strata and select the eligible mode with minimum median LCP; any option within 20 ms of that minimum is treated as a near tie, resolved by a predeclared workload preference. The 20 ms tolerance is a practical decision threshold, not a statistical equivalence test. No learned threshold or weight is tuned on the holdout.

The held-out score is median LCP per framework × workload × network × CPU group, with constraints applied before comparison. Report selected-mode regret versus the measured best eligible mode, win/tie rate within 20 ms, comparison with each fixed eligible global mode and the frozen manual hybrid map. The objective is constrained LCP, **not** total cost or user experience. Server-resource cost is unmeasured; no overall optimality claim follows. A holdout from the same host and synthetic application is internal validation only, not independent external validation.

## Interpretation and stopping rules

Cache expiry and different framework shells can affect results; report their observed state and avoid a pure cross-framework causal ranking. The nominal 6× CPU setting produced about a 3× calibration-loop slowdown, so do not label it an actual sixfold device slowdown. If fewer than 480 planned rows are valid, disclose the missingness and narrow the paper. If the model's held-out performance is weak, report it, not a benefit claim. The researcher/supervisor must check all claims before submission.
