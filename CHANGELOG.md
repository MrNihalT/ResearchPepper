# Append-only change log

## 2026-12-23T12:21:00+05:30 — Phase 00 — Agent: Codex — Change ID: CHG-0001
Goal: Establish the repository and expose source-document blockers.
Changed: initialized Git; added entry-point, inventory, status, decision, and private-source handling files.
Reason: Phase 00 and December 25 critical path in `CODEX.md`; DEC-0001.
Verification: `git init -b main` exit 0; source-name search under `/Users/nihalt/Documents` found no matches; Node/Python/Git versions recorded. Source hashes remain unverified.
Impact: no prior results exist.
Limitations/known failures: source A/B/C unavailable; official full-paper route/cutoff/template not confirmed.
Commit: uncommitted
Next: draft literature search and a small protocol; implement shared deterministic API independently.

## 2026-12-23T12:27:00+05:30 — Phases 00–02 — Agent: Codex — Change ID: CHG-0002
Goal: Verify supplied sources and establish the bounded research protocol.
Changed: source inventory; targeted search log, evidence matrix, bibliography; pilot protocol and YAML; CODEX phase table and status.
Reason: Phase 00–02 gates, December 25 target, DEC-0002.
Verification: actual SHA-256 of all three researcher files exactly matches CODEX.md; one-page abstract and six-page base paper text extracted, abstract and base-paper first page visually reviewed, poster visually reviewed; publisher/author full texts of two related primary studies read. Protocol internal audit recorded in its final section.
Impact: no measurements yet.
Limitations/known failures: literature search is targeted; full-paper route, cutoff, template, and abstract eligibility remain unverified.
Commit: uncommitted
Next: commit the protocol before browser measurements; build Next.js mode matrix.

## 2026-12-23T12:27:00+05:30 — Phase 03 — Agent: Codex — Change ID: CHG-0003
Goal: Provide the same deterministic payload and delay controls to every frontend.
Changed: `apps/api/` Node standard-library server, seeded 48-item fixture, test-only data-version mutation, bounded delay, and tests.
Reason: Phase 03 gate and pilot protocol v0.1.
Verification: `npm run seed && npm test` exit 0 under loopback permission; four tests pass, including fixture rehash, endpoints, pagination/search, observed 80 ms delay, and mutation/reset. Canonical fixture SHA-256: `08e1b2755a6d47d99e2ae4fa346e606c8b4f2a56bb31cead0bd337bc95fad1fc`. Pretty JSON SHA-256: `0a18cd33423c38f2da5bfd570671041ab98e4516750a45fa883ad342968ccd68`.
Impact: no prior experimental results.
Limitations/known failures: test mutation is in-memory and loopback-only; no database or concurrent update protocol.
Commit: uncommitted
Next: production framework routes and parity checks.

## 2026-12-23T12:38:00+05:30 — Phase 04 — Agent: Codex — Change ID: CHG-0004
Goal: Implement and verify the four Next.js modes across three workloads.
Changed: `apps/next/` production app and pinned lockfile; `tests/verify-next.mjs`.
Reason: Phase 04 gate and protocol v0.1.
Verification: `npm run build`, `node tests/verify-next.mjs`, and `npm run test:browser` each exit 0; 12 routes, stale/fresh sequence, and 12 browser flows pass. See `evidence/mode-verification.md`.
Impact: no performance observations exist.
Limitations/known failures: static interactive pages pre-render shared products while cart state remains client-only.
Commit: uncommitted
Next: compare Nuxt under documented local cache semantics.

## 2026-12-23T12:38:00+05:30 — Phase 05 — Agent: Codex — Change ID: CHG-0005
Goal: Implement and verify equivalent Nuxt routes where possible.
Changed: `apps/nuxt/` production app and pinned lockfile; `tests/verify-nuxt.mjs`.
Reason: Phase 05 gate; DEC-0003.
Verification: `npm run build`, `node tests/verify-nuxt.mjs`, and the same `test:browser` flow against port 4500 exit 0. See `evidence/mode-verification.md`.
Impact: cross-framework initial ISR/SWR first request must be excluded as non-equivalent.
Limitations/known failures: node-server SWR, not CDN ISR; npm reported 10 dependency audit advisories, not yet triaged.
Commit: uncommitted
Next: freeze hybrid policies and audit parity.

## 2026-12-23T12:38:00+05:30 — Phases 07–08 — Agent: Codex — Change ID: CHG-0006
Goal: Freeze policy baselines and audit implementation parity before timing results.
Changed: `config/hybrid-policy.json`, `apps/next/tests/equivalence.mjs`, `evidence/equivalence-audit.json`, `evidence/mode-verification.md`, reproducibility instructions.
Reason: Phase 07–08 gates and protocol v0.1.
Verification: equivalence script exits 0 with 12/12 visible-text and card-count matches, one API fixture hash, identical CSS source hash; browser interaction flows passed in both frameworks. Screenshots reviewed.
Impact: future benchmark must distinguish Nuxt SWR cold state from Next ISR build state.
Limitations/known failures: framework-generated document bytes differ; no full asset-budget equivalence claim; no calibrated performance data.
Commit: uncommitted
Next: machine-readable harness, environment manifest, and profile calibration.
