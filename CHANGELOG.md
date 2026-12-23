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

## 2026-12-23T12:47:00+05:30 — Phase 09 — Agent: Codex — Change ID: CHG-0007
Goal: Produce a machine-readable browser trial with trace and validity metadata.
Changed: `apps/next/benchmarks/run.mjs`, YAML parser lockfile, `benchmarks/README.md`, raw directory marker.
Reason: Phase 09 pilot gate.
Verification: `npm run pilot:smoke` exit 0; raw JSON, manifest row, and 35 KB Playwright trace created with run ID `2026-12-23T07-10-28-254Z-e1f67826`; checksums in `evidence/smoke-run.md`.
Impact: smoke run is excluded from the later frozen plan; no comparative result.
Limitations/known failures: Lighthouse config, interaction timing, server resource capture, and cache-state capture remain outside this pilot harness.
Commit: uncommitted
Next: calibrate profiles before comparing modes.

## 2026-12-23T12:47:00+05:30 — Phase 10 — Agent: Codex — Change ID: CHG-0008
Goal: Verify browser network and CPU target separation.
Changed: deterministic API calibration payload; `apps/next/benchmarks/calibrate.mjs`; calibration evidence.
Reason: Phase 10 gate.
Verification: API five tests pass; first calibration exited 1 because short CPU loop did not separate reliably and is preserved in `evidence/profile-calibration-attempt1.json`. Longer-loop calibration exited 0; fast/slow median 256 KiB fetch about 258/1615 ms at CPU 1×; CPU loop about 37/122 ms under nominal 1×/6×. See `evidence/profile-calibration.json`.
Impact: do not describe nominal CPU 6× as an empirically exact sixfold device slowdown.
Limitations/known failures: loopback/CDP profile emulation, not real devices or internet paths.
Commit: uncommitted
Next: isolate frontend-to-backend delay.

## 2026-12-23T12:47:00+05:30 — Phase 11 — Agent: Codex — Change ID: CHG-0009
Goal: Separate browser and server-to-API delay paths and define cache states.
Changed: `benchmarks/backend-proxy.mjs`, `benchmarks/cache-states.md`, `benchmarks/check-backend-path.mjs`, path evidence.
Reason: Phase 11 gate.
Verification: five paired requests; 200 ms delay proxy added median 209 ms to SSR response headers and about 1 ms to CSR document response; `evidence/backend-path.json`. Previous production tests verified SSG staleness and Next ISR/Nuxt SWR stale-fresh sequences.
Impact: server-to-API delay is a focused path test, not merged with browser network condition.
Limitations/known failures: delay proxy is not packet-level emulation; CDN absent.
Commit: uncommitted
Next: freeze an honestly scoped pilot matrix.

## 2026-12-23T12:47:00+05:30 — Phase 12 — Agent: Codex — Change ID: CHG-0010
Goal: Freeze randomized exploratory visit order before comparative browser observations.
Changed: protocol pilot amendment, YAML framework/mode scope, deterministic 216-row `config/pilot-plan.json`, plan runner.
Reason: DEC-0004/0005 and Phase 08 cache-equivalence finding.
Verification: plan generator exits 0; 216 rows; config SHA-256 `ca12ac0e2ea323aa65451f04ed2df477333c9ecb4388c39ac550f9d12253b0aa`; plan SHA-256 `0312e6a6c029ff73fcbaf3adb3f8d9fdde4b4b272889b91e3d8e630b575f67ef`.
Impact: this is a pilot revision, not a main-study protocol lock; no outcome patterns used to select cells.
Limitations/known failures: plan not yet executed; runtime, failure rate, and variance unknown.
Commit: uncommitted
Next: commit plan, stop extra proxy/server instances, run pilot from clean tree.
