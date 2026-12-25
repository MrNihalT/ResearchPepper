# Decision record

## 2026-12-23T12:21:00+05:30 — DEC-0001 — Codex — uncommitted

Decision: Start a modest local lab implementation while source-document retrieval and venue verification remain open. Do not claim Phase 00 or 01 passed until their evidence gates are met. Do not run a confirmatory experiment until the protocol and implementation gates pass.

Reason: The December 25 critical path in `CODEX.md` prioritizes starting the shared API and first framework, and the local source files are missing. This decision does not alter research scope or approve a scientific gate waiver.

Owner action: Supply the three source files or a private accessible location; confirm abstract eligibility, full-paper route, cutoff, template, and authorship with the organizer/supervisor.

## 2026-12-23T12:27:00+05:30 — DEC-0002 — Codex — uncommitted

Decision: Freeze `protocol/experiment-protocol.md` v0.1 and `experiment.yaml` for pilot work, using two calibrated network targets, two CPU profiles, three workloads, four modes, and three exploratory repetitions in Next.js first. Add Nuxt only after Next.js parity and a runtime review. No confirmatory run is authorized by this pilot freeze.

Reason: The supplied abstract calls for varied environments and a model; the December 25 critical path requires a bounded, honest experiment. Three repetitions estimate feasibility and variance only. Any later main-run design must be logged before viewing its outcomes.

Open: The organizer route, cutoff, and eligibility need human confirmation. The supervisor/researcher owns any change to the abstract's two-framework scope.

## 2026-12-23T12:38:00+05:30 — DEC-0003 — Codex — uncommitted

Decision: Label Nuxt's local `swr: 5` route as regeneration-like caching in the implementation and dataset. It may be compared with Next.js ISR only under explicitly matched warm-cache and post-expiry states. The first-request state is non-equivalent because Nuxt generates then while Next.js pre-generates at build time. Keep both observed mechanisms in the audit; do not claim native CDN ISR on the Node server.

Reason: Nuxt 4 rendering documentation describes Node-server SWR caching and distinguishes CDN ISR; production response and freshness tests confirm local stale-while-revalidate behavior. Next.js production build lists its ISR routes as prerendered.

Source: https://nuxt.com/docs/4.x/guide/concepts/rendering and https://nextjs.org/docs/app/guides/incremental-static-regeneration; `evidence/mode-verification.md`.

## 2026-12-23T12:47:00+05:30 — DEC-0004 — Codex — uncommitted

Decision: Prepare an honestly labeled pilot/work-in-progress paper for the researcher to review if full two-framework validation cannot be completed reliably before the 25 December deadline. The researcher explicitly selected this option in chat. This does not establish abstract acceptance, a submission route, cutoff time, or organizer permission for pilot papers.

## 2026-12-23T12:47:00+05:30 — DEC-0005 — Codex — uncommitted

Decision: Freeze a 216-visit exploratory navigation pilot over Next.js and Nuxt CSR/SSR/SSG, all three workloads, two calibrated network targets, two CPU targets, and three repetitions. Study Next ISR and Nuxt SWR as separate cache/freshness mechanisms. No confirmatory or held-out model superiority claim will be made from the pilot alone.

Reason: Phase 08 revealed non-equivalent first-request ISR/SWR states; Phase 10 measured enough profile separation for an exploratory pilot, but the nominal 6× CPU setting produced only about a 3× loop slowdown. A three-repeat matrix is inadequate for strong precise effects. This is a pilot scope reduction from Source A and requires researcher/supervisor review before submission.

Evidence: `protocol/experiment-protocol.md` Phase 12 amendment; `config/pilot-plan.json` SHA-256 `0312e6a6c029ff73fcbaf3adb3f8d9fdde4b4b272889b91e3d8e630b575f67ef`.

## 2026-12-23T13:15:00+05:30 — DEC-0006 — Codex — release commit pending

Decision: Name Nihal T as sole manuscript author, as provided in chat, and omit affiliation because none was supplied. Prepare an editable four-page Word paper and PDF review render labeled as an exploratory pilot. Do not recast the 216-run pilot as the planned main experiment or claim an independently validated selection model.

Reason: The researcher selected a pilot paper for review, confirmed the 25 December full-paper date, and supplied the sole author name. The measured three-repeat dataset and non-equivalent cache states do not support stronger claims. Final scientific approval, abstract eligibility, organizer formatting/submission instructions, and affiliation remain with the researcher/supervisor.

## 2026-12-23T13:24:00+05:30 — DEC-0007 — Codex — main plan pending commit

Decision: In response to the researcher's clarification that they want a full empirical paper, collect a new 480-visit main local dataset and evaluate a frozen page-mode selector on a whole-scenario holdout before revising the paper. Keep the 216-visit pilot separate. Compare CSR, SSR, SSG, and prewarmed ISR/Node SWR with cache mechanism disclosed. Reserve the three slow-network/nominal-CPU-6 scenario groups across both frameworks (120 visits) for internal validation. Use constrained LCP as the selector objective; do not claim server-cost or overall optimality. Do not claim submission readiness before author/organizer review.

Reason: The existing four-page Word file is a full-length pilot report, not the completed study proposed in the supplied abstract. The user asked to submit a full paper. A new precommitted dataset and held-out evaluation are necessary for stronger empirical and selection claims. The pilot was already viewed, so the new design is pilot-informed rather than a wholly independent preregistration.

Open: The user has only confirmed the date 25 December; upload route, cutoff time, complete template, eligibility, and affiliation remain unknown.

## 2026-12-23T22:31:00+05:30 — DEC-0008 — Codex — main analysis release pending

Decision: Report the whole-scenario holdout as an internal validation with a negative superiority comparison. The constrained selector had 6 ms median regret and all six groups within the frozen 20 ms near-tie band, but fixed SSR had 0 ms median regret. Do not retune the 20 ms threshold, eligibility, tie order, or holdout groups after viewing these outcomes. Preserve the one invalid cache-contaminated attempt and its new-run-ID replacement. Use the full local-study paper as the current manuscript and retain the pilot as a historical artifact.

Reason: The pre-outcome policy was frozen in `6ecb101`; the measured result does not support a claim that the selector is better than the strongest fixed baseline. One Nuxt SWR prewarm sequence served data version 2 after the API reset to 1, showing a real cache-state limitation. The main paper can report a complete controlled local study without implying field or overall optimality.

Open: Author/supervisor scientific review and actual organizer full-paper instructions remain necessary before submission. The researcher has confirmed only 25 December 2026 as the date.

## 2026-12-23T23:47:00+05:30 — DEC-0009 — Codex — final local package pending commit

Decision: Treat the full research deliverable as a complete **local controlled empirical package** with post-main supplementary instruments and a five-page Word paper. The researcher chose local-only validation, selected “Independent Researcher” as affiliation, reported abstract acceptance, and authorized a public dataset choice. Use a deterministic UCI Online Retail product snapshot only as content sensitivity, not a new blind policy holdout. Keep Phase 06 SvelteKit and Phase 19 viewer conditional and outside the two-framework paper. Report the negative selector-superiority result and the click-proxy timing artifact. Preserve every raw archive and defect attempt.

Reason: The 25 December full-paper target favors a coherent two-framework empirical paper with measured milliseconds and transparent limits. Adding a third framework or viewer would not repair the lack of external hosts or independent human review. The exact ICETCSIT upload route, cutoff, complete template and acceptance notice are still unavailable; an unrelated ICETCS website must not be used.

Owner action: Nihal T/supervisor reviews scientific claims and citations, provides original organizer instructions or acceptance notice, and authorizes submission if satisfied. No submission, registration or payment is implied.
