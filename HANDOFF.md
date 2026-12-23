# Append-only handoff log

No handoff has been made yet. The active session is in progress. See `PROGRESS.md`.

## 2026-12-23T13:22:00+05:30 — HND-0001 — From Codex to Nihal T / next agent

Phase/status: Exploratory pilot and review package complete through the limited gates recorded in `CODEX.md`; Phase 22 submission is pending. Release commit `7983c98` contains the paper, code, figures, derived tables, raw archive, and phase logs. The pilot was collected from the earlier clean commit `4aceb48` after the plan was frozen.

Files/artifacts: `paper/main.docx` (editable four-page Word draft), `paper/review.pdf`, `paper/review-notes.md`, `evidence/pilot-audit.md`, `data/derived/`, `figures/`, `reproducibility/pilot-raw.tar.gz`, `raw-manifest.json`, `environment.json`, and replay scripts. The three original researcher files remain under ignored `data/`, not Git.

Decisions: User requested a pilot paper for review and supplied sole author name Nihal T; no affiliation was supplied. The paper does not claim a completed main study or validated selection model. Conditional SvelteKit/load/dashboard phases were deferred under the December 25 priority. The venue poster provides a 25 December 2026 full-paper date, not a verified cutoff time or upload route.

Checks/results: 216/216 planned navigation visits passed validity; 72 matched blocks; all SSR–CSR and SSG–CSR LCP differences negative in this local pilot. Focused raw probe recorded 14 freshness events and 24 cart-readiness trials. 437 raw archive members passed checksum verification; isolated replay matched all four derived files; final Word/PDF four-page render was visually inspected, including figure/caption and reference flow. Final Word SHA-256 `9a935e66b0bf721b66cc20cd6ada437f19cf1b8efd703da383039b4f067ecc92`; PDF SHA-256 `b6877b9e66f8c30c6f2ea0ffdd4569b2f6429d9dd37cf06256f9d5ebaf183190`.

Claim limitations: one macOS host on loopback; synthetic pages; three repeats per cell; nominal CPU 6× yielded about 3× calibration-loop slowdown; Nuxt SWR and Next ISR initial states differ; no concurrent load, field metrics, main experiment, or held-out policy validation. `model/selector.py` is a proposal only. The same agent wrote and audited the manuscript; independent author/supervisor scientific review remains necessary.

Next smallest task: Nihal T reviews the Word and PDF, adds affiliation if required, confirms abstract/pilot eligibility and the complete submission template/route/cutoff with the organizer, and approves any final scientific claims. Then revise the manuscript to the actual template and submit only with explicit author action/authorization. A future main study needs a new frozen protocol and independent holdout.
