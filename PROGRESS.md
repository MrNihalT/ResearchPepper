# Current research status

Updated: 2026-12-23 (Asia/Kolkata)
Active phase: 13 — new main local experiment for the requested full paper; frozen plan pending collection

Passed for the **exploratory local pilot**: 00–05, 07–08, calibrated/focused parts of 09–11, pilot part of 12, focused part of 14, exploratory part of 16, Word draft part of 20, and scripted replay part of 21. Conditional 06/15/19 are deferred. Phase 13 main experiment and Phase 18 held-out validation are not started. Phase 17 has an unvalidated rule proposal. The paper does not claim completion of those phases.

Pilot evidence: `config/pilot-plan.json` was frozen in commit `4aceb48` before collection. `data/raw/` contains 216/216 valid navigation visits, with traces and manifest; released archive `reproducibility/pilot-raw.tar.gz` SHA-256 `89d90bde7fb6050aa2282da9d1417699b35c9f7f60620950e39466bf1653d90c`. `data/derived/` has the validity report, 72 cell summaries, 72 matched blocks, and 24 descriptive interval rows. `evidence/pilot-audit.md` gives results, focused cache/interaction evidence, and limits. `figures/` has regenerated charts. `reproducibility/replay.py` matched all four released derived files in a clean temporary tree.

Paper: `paper/main.docx` is an editable four-page A4 pilot manuscript with Nihal T as sole author. `paper/review.pdf` was rendered from that Word file; all four pages were inspected. It has no affiliation because none was supplied. The author must verify scientific claims, citations, presentation, and eligibility before submission. `paper/review-notes.md` records the remaining checks.

Environment: Node 24.22.1; Python 3.15.1 for analysis; Chrome 159.0.8154.113; macOS arm64; framework lockfiles and release hashes in `reproducibility/environment.json`. Pilot plan SHA-256 `0312e6a6c029ff73fcbaf3adb3f8d9fdde4b4b272889b91e3d8e630b575f67ef`; canonical API fixture SHA-256 `08e1b2755a6d47d99e2ae4fa346e606c8b4f2a56bb31cead0bd337bc95fad1fc`.

Open external decisions: confirm abstract acceptance/eligibility for a pilot paper, exact full-paper upload route, cutoff time and timezone, complete Word template, affiliation (if any), and final author/supervisor approval. The supplied poster gives only the **25 December 2026** full-paper date and preliminary Word formatting. No organizer contact, registration, payment, or submission has been attempted.

Known scientific limits: local one-host loopback emulation, synthetic pages, three repetitions per cell, nominal 6× CPU producing about a 3× calibration-loop slowdown, no field or concurrent-load evidence, Nuxt SWR and Next ISR first-request difference, no held-out selection policy evaluation. The Phase 09 Lighthouse and Phase 13 main-run gates remain open. The derived bootstrap intervals are exploratory fixed-scenario descriptions.

Next smallest task: Nihal T reviews `paper/main.docx` and `paper/review.pdf`, supplies affiliation and organizer instructions if available, and decides whether the organizer accepts this clearly labeled pilot. Any expanded main study needs a newly frozen protocol and data collection after this review.

Latest verified release commit: `7983c98` (pilot evidence and manuscript); handoff entry `HND-0001` records the final artifacts and open Phase 22 decisions.

Update after user clarification (2026-12-23): The user wants a full empirical paper, not only the pilot manuscript. `protocol/main-study.md` and `main-study.yaml` now predeclare 480 **new** visits (2 frameworks × 4 modes × 3 workloads × 2 networks × 2 CPU targets × 5 repetitions), with warm ISR/SWR page caches recorded separately from first-request behavior. The whole slow-network/nominal-CPU-6 scenario groups (120 visits) are reserved as internal holdout. `model/main-policy.json` freezes eligibility and near-tie rules; `config/main-plan.json` has plan SHA-256 `5a3724ac882cef06cb0459189ff36532905e3d2c3bd891841595722abcaca62c`. The main plan and harness must be committed before any new main outcome is collected. The existing Word paper remains a pilot until the main results and holdout are audited and incorporated.
