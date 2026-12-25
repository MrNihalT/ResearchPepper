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

## 2026-12-25T10:43:00+05:30 — HND-0003 — From Antigravity to Nihal T / next agent

Phase/status: Full local empirical package complete, independently replayed, figure-fixed, and committed (supersedes uncommitted CHG-0035 state). Only human/external Phase 21–22 gates remain: independent human scientific review and exact ICETCSIT 2027 submission instructions/submission on today's 2026-12-25 poster date.

Files/artifacts: current editable five-page Word `paper/main.docx` (`a9a328cf949a83891471ad76b3fdf2e5a9797f8e30e7798800f9c818d1bca383`), rendered `paper/review.pdf` (`4b0bc93a57c6c5fec1cae6aeaf7bd7cce663a56b167bdba0944b03c1f1c737aa`), fixed unclipped `figures/main-lcp-fast-column.png` (`e7d2476c47104bbc6c5903375ca628b6435962e10e042c50ece35acb34408597`) and `figures/main-lcp-slow-column.png` (`c9537a6324c7c91123bf63aac20e97462fb67c68fd588fb0e6d6b051dbedecdc`), `paper/full-review-notes.md`, `references/venue-verification.md`, `reproducibility/replay_supplements.py`, and preserved pre-supplement backups `paper/main-before-supplements.docx` and `paper/review-before-supplements.pdf` plus earlier pilot files (`paper/pilot.docx`, `paper/pilot-review.pdf`).

Checks/results: `python3 reproducibility/replay_main.py` matched 964 raw files / 10 outputs; `python3 reproducibility/replay_supplements.py` matched 5 archives / 12 outputs; `python3 reproducibility/replay.py` matched 437 pilot raw files / 4 outputs. Fixed `analysis/main_plot.py` (`right=.99` → `.93`) so `Warm ISR/SWR` no longer clips on the right edge of Figs. 1 and 2; rebuilt media inside `paper/main.docx` (exact `(927, 1592)` PNG size) and re-rendered/inspected all 5 A4 pages of `paper/review.pdf`. Verified all hardcoded numbers against `evidence/profile-calibration.json`, `data/main/derived/holdout-summary.json`, `data/supplement/backend/derived/deltas.csv`, `data/supplement/interaction/v2/derived/cells.csv`, and `data/derived/data-quality.json`. Verified DOCX formatting matches poster requirements (A4, 1.25-inch margins, Times New Roman 11 pt single spacing, 14 pt bold centered title, 12 pt centered author, 2 columns, 5 pages).

Key limits and decisions: single macOS host over loopback, synthetic workloads (plus bounded UCI Online Retail convenience snapshot), nominal CPU 6× ≈ 3× loop slowdown, prewarmed ISR vs. Node SWR non-equivalent cold states, LCP-only selector objective with negative superiority finding (selector 6 ms median regret vs. fixed SSR 0 ms), single freshness cycle, frame-scheduling-sensitive interaction proxy (not INP), single-run k6 cells sharing host. Conditional Phases 06 (SvelteKit) and 19 (viewer) stay deferred. `references/venue-verification.md` flags that ICETCS 2027 (BMSCE) is an unrelated conference — do not use its site/template.

Next smallest task: Nihal T performs final human review of `paper/review.pdf` and `paper/main.docx`, verifies the exact ICETCSIT 2027 upload route, cutoff time/timezone, full template, and any AI-disclosure rules (applying the disclosure note in `paper/full-review-notes.md`), and submits directly if approved. No email, registration, payment, or submission has been attempted by any agent.

## 2026-12-25T12:26:00+05:30 — HND-0004 — From Antigravity to Nihal T / next agent

Phase/status: Expanded literature, polished manuscript, rebuilt `paper/main.docx` / `paper/review.pdf`, and added standalone `paper/overleaf/` LaTeX bundle (CHG-0037). All local/technical work is complete and committed; only human scientific/disclosure review and ICETCSIT submission remain.

Files/artifacts: `paper/main.docx` (`396c127e2bf5b79e9777efb47d1fb6f8ac621b9b4972170286934a726d992736`), `paper/review.pdf` (`3c4d7dbef4203f115ea7be18c9029630a8a65209910d295f89108d994a159ecc`), `paper/overleaf/` (`main.tex`, `references.bib`, `main-lcp-fast-column.png`, `main-lcp-slow-column.png`, `README.md`), updated `paper/build_full.py` (stdlib OOXML fallback), `references/bibliography.bib`, `references/search-log.md`, `references/literature-matrix.csv`, `paper/full-review-notes.md`.

Checks/results: 13 verified references (IEEE Access 2024/2025, IEEE ICEEIE 2025, IEEE INFOTEH 2026, ACM The Web Conference 2025, Springer WEBIST/LNBIP 2025, IOP MSE 2020, IETF RFC 5861, official docs, UCI dataset). Editorial review addressed: removed leftover prompt sentence from Introduction, eliminated repetitive disclaimers across sections (consolidated into Section 7), split Section 6 into five short subsections, decompressed Abstract. All 5 rendered A4 pages visually inspected (clean unclipped figures, balanced final reference columns). Overleaf `main.tex` passed citation/brace/image consistency checks (13/13 keys matched). Underlying data/results unchanged (verified at commit `1eda595`).

Limits: Four newly cited papers used verified metadata/abstract summaries rather than full-text reading (no detailed quantitative claims imported from them). Local `pdflatex` is absent, so `paper/overleaf/main.tex` should be compiled on Overleaf if used. Use institutional/venue Turnitin or iThenticate for official similarity scoring, and follow any venue AI-use disclosure rule truthfully.

Next smallest task: Nihal T reads `paper/review.pdf` / `paper/main.docx`, optionally compiles `paper/overleaf/` on Overleaf as a backup PDF, checks exact ICETCSIT 2027 submission instructions, and submits `paper/main.docx` (Word format per poster).

## 2026-12-25T15:40:00+05:30 — HND-0005 — From Antigravity to Nihal T / next agent

Phase/status: Added Data Availability section with `https://github.com/MrNihalT/ResearchPepper` and replaced "released in the archive" wording in `paper/build_full.py`, `paper/main.docx`, `paper/review.pdf`, and `paper/overleaf/main.tex` (CHG-0038). Page 5 verified visually (5 balanced A4 pages, unbroken URL line).

Next smallest task: Push the new commit to `https://github.com/MrNihalT/ResearchPepper`, notify the ICETCSIT coordinator of the refined title/abstract scope compared with the initial November proposal abstract, and submit `paper/main.docx`.

## 2026-12-25T15:55:00+05:30 — HND-0006 — From Antigravity to Nihal T / next agent

Phase/status: Phase 22 — Nihal T reported submitting the full paper (`paper/main.docx`, commit `76c7072`) to ICETCSIT 2027 on 2026-12-25. Awaiting organizer receipt confirmation.

Next smallest task: Push pending local commits (`76c7072` + this log commit) to `https://github.com/MrNihalT/ResearchPepper` so GitHub matches the submitted manuscript; archive the organizer's confirmation email; track the poster's upcoming dates (registration 2027-01-01, conference 2027-01-12) and any reviewer feedback.
