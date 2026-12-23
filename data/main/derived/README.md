# Main-study derived data dictionary

`analysis/main.py` derives these files from the 480 valid observations in the frozen 480-row plan. One earlier invalid attempt, with its raw JSON and trace, remains in the archive. The script audits the whole archive and requires one valid observation for every planned index. Units and interpretation:

- `main-quality.json`: plan/attempt/validity counts, missing or duplicate valid indices, audit errors, single Git/browser/fixture identities, trial-duration seconds, LCP element-tag counts, and final Next cache headers from the two prewarm reads.
- `main-summary.csv`: 96 framework × mode × workload × network × CPU-target cells, `n=5` each. LCP/FCP/TTFB are milliseconds; encoded transfer is bytes; CLS is unitless. Min/max are observed ranges.
- `main-pairs.csv`: 120 within-framework matched four-mode blocks. Each `*_minus_csr_ms` is an LCP difference; negative means less LCP than CSR.
- `main-network-median.csv`: 30 raw visits per framework × mode × network profile, pooled across workloads and CPU targets. This is a descriptive mixture of the fixed workload/CPU conditions.
- `main-effects.csv`: 30 paired block differences per framework × network × comparison, with negative/zero/positive counts and median in milliseconds.
- `main-effect-bootstrap.csv`: 5000 resamples within six fixed workload × CPU strata (five observations per stratum). Percentile endpoints describe those fixed local scenarios; they are not population or multiplicity-adjusted confidence intervals.
- `main-order-check.json`: four chronological quartiles of 120 valid visits each after subtracting their mode-cell median LCP; a coarse drift check.
- `selector-training.json`: 360 training visits, training-only mode medians and selected mode for each framework × workload × network. The policy hash binds these choices to the frozen constraints and tie rule.
- `holdout-policy.csv` and `holdout-summary.json`: six whole-scenario held-out framework × workload groups (120 visits); eligible-mode medians, selected/manual choices, regret, fixed baselines, and six-group descriptive resampling. Lower LCP is the only measured utility objective; no server-cost or field benefit is inferred.

The main records do not combine the earlier 216-visit pilot. See `evidence/main-audit.md` and `protocol/main-study.md` for the failed-attempt handling, cache states, holdout boundary, and scientific limits.
