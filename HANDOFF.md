# Append-only handoff log

No handoff has been made yet. The active session is in progress. See `PROGRESS.md`.

## 2026-12-23T13:22:00+05:30 — HND-0001 — From Codex to Nihal T / next agent

Phase/status: Exploratory pilot and review package complete through the limited gates recorded in `CODEX.md`; Phase 22 submission is pending. Release commit `7983c98` contains the paper, code, figures, derived tables, raw archive, and phase logs. The pilot was collected from the earlier clean commit `4aceb48` after the plan was frozen.

Files/artifacts: `paper/main.docx` (editable four-page Word draft), `paper/review.pdf`, `paper/review-notes.md`, `evidence/pilot-audit.md`, `data/derived/`, `figures/`, `reproducibility/pilot-raw.tar.gz`, `raw-manifest.json`, `environment.json`, and replay scripts. The three original researcher files remain under ignored `data/`, not Git.

Decisions: User requested a pilot paper for review and supplied sole author name Nihal T; no affiliation was supplied. The paper does not claim a completed main study or validated selection model. Conditional SvelteKit/load/dashboard phases were deferred under the December 25 priority. The venue poster provides a 25 December 2026 full-paper date, not a verified cutoff time or upload route.

Checks/results: 216/216 planned navigation visits passed validity; 72 matched blocks; all SSR–CSR and SSG–CSR LCP differences negative in this local pilot. Focused raw probe recorded 14 freshness events and 24 cart-readiness trials. 437 raw archive members passed checksum verification; isolated replay matched all four derived files; final Word/PDF four-page render was visually inspected, including figure/caption and reference flow. Final Word SHA-256 `9a935e66b0bf721b66cc20cd6ada437f19cf1b8efd703da383039b4f067ecc92`; PDF SHA-256 `b6877b9e66f8c30c6f2ea0ffdd4569b2f6429d9dd37cf06256f9d5ebaf183190`.

Claim limitations: one macOS host on loopback; synthetic pages; three repeats per cell; nominal CPU 6× yielded about 3× calibration-loop slowdown; Nuxt SWR and Next ISR initial states differ; no concurrent load, field metrics, main experiment, or held-out policy validation. `model/selector.py` is a proposal only. The same agent wrote and audited the manuscript; independent author/supervisor scientific review remains necessary.

Next smallest task: Nihal T reviews the Word and PDF, adds affiliation if required, confirms abstract/pilot eligibility and the complete submission template/route/cutoff with the organizer, and approves any final scientific claims. Then revise the manuscript to the actual template and submit only with explicit author action/authorization. A future main study needs a new frozen protocol and independent holdout.

## 2026-12-23T22:33:00+05:30 — HND-0002 — From Codex to Nihal T / next agent

Phase/status: The user clarified they want a full empirical paper. The current full local-study package is in release commit `d9068a5`, following a pre-outcome main-plan commit `6ecb101`. `CODEX.md` and `PROGRESS.md` list passed local gates and Phase 22 external blockers. The older 216-visit pilot remains separately preserved; do not confuse `paper/pilot.docx` with current `paper/main.docx`.

Artifacts: current editable four-page Word `paper/main.docx`, rendered `paper/review.pdf`, `paper/full-review-notes.md`, `evidence/main-audit.md`, `data/main/derived/`, `figures/main-lcp-*.png`, `reproducibility/main-raw.tar.gz`, its manifest/environment, and `analysis/main.py` / `reproducibility/replay_main.py`. Original researcher PDFs/JPG remain ignored under `data/`.

Checks/results: frozen 480-row plan produced 480 valid unique observations plus one preserved invalid Nuxt SWR source-version-2 attempt, replaced with a new run ID. Main archive has 964 checksum-verified files and SHA-256 `aad590b2da93c5d70f96fe1da939c822c5f5c3b5b2ec8f3c14e323e5a1ade87d`. Isolated replay reproduced ten derived outputs. Main paper rendered to four A4 pages; all pages, figures/captions, and references visually inspected. Final Word SHA-256 `b15ba69a0a642fff6593bf22c25f372dd93fe0372723bfcdffc94d1242e5a494`; PDF SHA-256 `04b2e1b2a662c5a52ed388f3ac115c4b5d3127791c3b8cf8f8a280b7b05f7875`.

Policy result: the pre-outcome selector used 360 training visits and 120 whole-scenario held-out visits. Median regret was 6 ms, 6/6 groups within the 20 ms near-tie band, but fixed SSR had 0 ms median regret. Do not claim selector superiority. Manual-minus-selector median LCP difference was 0 ms. The two interactive group gains versus the frozen manual CSR assignment were 1136 and 1348 ms; four other groups matched the manual assignment.

Limits and decisions: one host, loopback/CDP emulation, synthetic pages, five repeats/cell, imperfect ISR/SWR cache-state equivalence, LCP-only model objective, no server cost or external/field validation. The same agent authored and audited the paper; Nihal T must verify scientific claims/citations. The researcher supplied sole author name Nihal T and confirmed only the **25 December 2026** date. No affiliation, complete organizer template, upload route, cutoff time/timezone, abstract eligibility, or author approval is on record. No email, registration, payment, or submission was attempted.

Next smallest task: Nihal T/supervisor reviews `paper/main.docx` and `paper/review.pdf`, supplies any required affiliation and organizer instructions, then approves a corrected submission-ready package. If chat usage interrupts work, start from this handoff and the clean Git state; the benchmark and derived archive need no rerun absent a concrete audit issue.
