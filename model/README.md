# Proposed page rule (Phase 17, unvalidated)

`selector.py` makes transparent feasibility recommendations from freshness, indexability, and private-data requirements. Its rules were written **after** the exploratory navigation pilot. It was not trained on a training split or evaluated on held-out scenario groups. No measured utility, regret, win rate, or superiority claim is available. The paper does not use this proposal as a result.

Before a full Phase 17/18 pass, freeze a measured utility and constraints, collect a new dataset, train or fix thresholds without consulting the holdout, and compare against the fixed and manual policies in `config/hybrid-policy.json` on held-out scenario groups. Treat Next ISR and Nuxt local SWR separately where their cache states differ.
