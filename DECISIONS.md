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
