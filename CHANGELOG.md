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

## 2026-12-23T13:15:00+05:30 — Phase 12 — Agent: Codex — Change ID: CHG-0011
Goal: Execute and audit the frozen randomized pilot.
Changed: append-only raw navigation records/traces, `analysis/analyze.py`, derived validity/pair/summary tables, `evidence/pilot-audit.md`.
Reason: DEC-0005 and Phase 12 pilot gate.
Verification: collection from clean commit `4aceb48` completed 216/216 visits; all plan indices unique and valid, no missing or failed planned rows; total trial duration 498.74 s; 72 matched blocks; chronological quartile residual medians all 0 ms. Pre-plan smoke and separate focused record excluded from navigation analysis.
Impact: pilot observations are exploratory and do not constitute a main experiment or power estimate.
Limitations/known failures: three repetitions per cell, one host, loopback/CDP emulation, no Lighthouse.
Commit: pending release commit
Next: focused freshness probe and descriptive figures.

## 2026-12-23T13:15:00+05:30 — Phase 14 — Agent: Codex — Change ID: CHG-0012
Goal: Observe data freshness and cart readiness in both frameworks.
Changed: `apps/next/benchmarks/focused.mjs` and one focused raw record.
Reason: Phase 14 pilot path; Next ISR/Nuxt SWR require separate cache evidence.
Verification: 14 response events show controlled post-change SSR version 2, SSG version 1, and stale version 1 then fresh version 2 on both cache routes; 24 cart probes reached a visible update. First attempt clicked before hydration and failed; retry loop at 25 ms produced the successful record.
Impact: interaction gap median 26.55 ms is a polling-bound readiness proxy only, not INP.
Limitations/known failures: one version-change sequence; initial cache warm-up included residue; no field responsiveness claim.
Commit: pending release commit
Next: analyze and report with cache caveats.

## 2026-12-23T13:15:00+05:30 — Phase 16 — Agent: Codex — Change ID: CHG-0013
Goal: Derive pilot summaries and reproducible narrow figures.
Changed: `analysis/`, `data/derived/`, `figures/`, data dictionary.
Reason: Report the frozen pilot without inferential overclaim.
Verification: 72 summary rows with n=3, 72 paired block rows, 24 exploratory bootstrap rows; all 72 SSR–CSR and 72 SSG–CSR LCP differences negative; figure files regenerated and visually checked. `reproducibility/replay.py` later matched all four derived files from a clean temporary tree.
Impact: paper uses within-framework descriptive medians and ranges.
Limitations/known failures: no confirmatory inference or multiplicity-adjusted tests.
Commit: pending release commit
Next: prepare Word paper.

## 2026-12-23T13:15:00+05:30 — Phase 20 — Agent: Codex — Change ID: CHG-0014
Goal: Prepare a four-page editable pilot paper for Nihal T's review.
Changed: `paper/build.py`, `paper/main.docx`, `paper/review.pdf`, `paper/review-notes.md`.
Reason: User selected a pilot paper and supplied sole author name Nihal T.
Verification: bundled Python and LibreOffice rendered 4 A4 pages; both figures, all pages, margins/fonts, two-column body, references and author were visually/structurally inspected. PDF text contains the key result, author and DOI. Word SHA-256 `aebb50192c1546c8f1bedec03c4b0cf6ebce03f1928ab58f162f166b78545e77`; PDF SHA-256 `a8dac45f6581b9dc6cbbbb5af4e6fc2edbdeaf68d5b7cf40add9e3452c1e9f67`.
Impact: manuscript explicitly labels the study exploratory; no validated model contribution.
Limitations/known failures: no affiliation supplied, organizer template/eligibility/cutoff route unconfirmed, author scientific review pending.
Commit: pending release commit
Next: author and venue review.

## 2026-12-23T13:15:00+05:30 — Phase 21 — Agent: Codex — Change ID: CHG-0015
Goal: Package and replay raw evidence without modifying observations.
Changed: `reproducibility/package_raw.py`, `verify_raw.py`, `replay.py`, `environment.json`, archive/manifest, audit and README.
Reason: Phase 21 traceability and handoff requirement.
Verification: 437 archive files each matched manifest checksum; 7,390,968-byte archive SHA-256 `89d90bde7fb6050aa2282da9d1417699b35c9f7f60620950e39466bf1653d90c`; isolated temporary replay matched SHA-256 of all four derived files. Python compilation, JS syntax and `git diff --check` passed. Manuscript claim/source mapping documented in `evidence/pilot-audit.md`.
Impact: released data are independently rerunnable by a person with the repository and Python.
Limitations/known failures: same agent performed the script and manuscript audit; independent human review remains open.
Commit: pending release commit
Next: freeze release commit and seek researcher/organizer review of the pilot package.

## 2026-12-23T13:18:00+05:30 — Phase 20 — Agent: Codex — Change ID: CHG-0016
Goal: Keep figures with captions and complete references within the final four-page render.
Changed: `paper/build.py`, regenerated `paper/main.docx` and `paper/review.pdf`.
Reason: Visual review found a figure/caption page split and a reference split across columns.
Verification: re-rendered four A4 pages and visually inspected the final affected pages; figure captions and each citation now stay with their content. Final Word SHA-256 `9a935e66b0bf721b66cc20cd6ada437f19cf1b8efd703da383039b4f067ecc92`; final PDF SHA-256 `b6877b9e66f8c30c6f2ea0ffdd4569b2f6429d9dd37cf06256f9d5ebaf183190`. These supersede the preliminary CHG-0014 hashes.
Impact: no result or claim changed.
Limitations/known failures: author and organizer review still pending.
Commit: pending release commit
Next: commit and hand off the review package.

## 2026-12-23T13:20:00+05:30 — Phase 21 — Agent: Codex — Change ID: CHG-0017
Goal: Normalize released CSV line endings for a clean Git diff.
Changed: `analysis/analyze.py` and three `data/derived/*.csv` files.
Reason: `git diff --cached --check` flagged Python CSV's default CRLF as trailing whitespace.
Verification: derived files regenerated with LF, isolated replay matched all four released derived hashes, figures regenerated without numerical changes, staged diff check passed.
Impact: no observation, numerical result, or manuscript claim changed.
Limitations/known failures: independent human review remains open.
Commit: pending release commit
Next: freeze release commit.

## 2026-12-23T13:22:00+05:30 — Phase 22 handoff — Agent: Codex — Change ID: CHG-0018
Goal: Record the released pilot and exact remaining submission decisions.
Changed: `HANDOFF.md`, `PROGRESS.md`.
Reason: End-of-session handoff rule in `CODEX.md`/`CLAUDE.md`.
Verification: release commit `7983c98` exists; final archive replay and four-page paper inspection recorded above.
Impact: no experimental data or manuscript content changed.
Limitations/known failures: abstract eligibility, pilot acceptance, upload route, cutoff time/timezone, complete template, affiliation, and author approval remain unknown; Phase 22 is not passed.
Commit: this handoff commit
Next: author and organizer review.

## 2026-12-23T22:50:00+05:30 — Phase 02 supplement — Agent: Codex — Change ID: CHG-0026
Goal: Freeze a concrete completion plan for the researcher's full local study request.
Changed: `protocol/full-research-completion.md`; pinned Lighthouse package and lockfile; updated phase/status record.
Reason: The user asked to finish the research, including measurements in milliseconds, and supplied local-only/data/affiliation decisions.
Verification: Existing 480-visit plan and raw archive are unchanged; Lighthouse version pinned at 13.9.1; UCI Online Retail is an official CC BY 4.0 source. Supplementary outcomes had not been collected at the time of protocol commit `a7716b3`.
Impact: Supplementary studies are post-main exploratory evidence and cannot be retroactively called the original blind holdout.
Limitations/known failures: organizer acceptance notice, template, upload route and cutoff time are not supplied; independent human scientific review remains open.
Commit: `a7716b3`.
Next: collect and audit supplementary observations.

## 2026-12-23T22:59:00+05:30 — Phase 09 supplement — Agent: Codex — Change ID: CHG-0027
Goal: Cross-check navigation performance with a pinned independent instrument.
Changed: 72 Lighthouse raw JSON/meta pairs, derived 24-cell summary and audit, compressed raw archive, `evidence/lighthouse-supplement.md`, and phase status.
Reason: Phase 09's Lighthouse gap and the researcher's full-study request.
Verification: 72/72 planned audits have exit code 0, no report runtime error and matching config hash. Archive SHA-256 `c12d32b998ab523307dc8d08420b58bef197b9f842accad9fd9ff085d6dbc733`; `python3 analysis/lighthouse_supplement.py` reconstructs 24 cells with n=3 and no invalid report.
Impact: Separate mobile-simulation observations are available; original 480-visit CDP study is unchanged.
Limitations/known failures: one host, three repetitions, simulated throttling, no scripted interaction; do not pool with CDP data or call it field validation.
Commit: pending.
Next: freeze this derived release, then run k6 load separately.

## 2026-12-23T23:15:00+05:30 — Phase 15 supplement — Agent: Codex — Change ID: CHG-0028
Goal: Measure bounded concurrent HTTP response behavior and process resources.
Changed: 24 k6 raw JSON event streams and metadata, 24-cell derived table and audit, compressed archive, `evidence/load-supplement.md`, and phase status.
Reason: Full local research request and the conditional Phase 15 gate.
Verification: 24/24 cells exit 0; 29,995 measured-window requests with zero HTTP failures; 30 server/generator resource samples per cell. Archive SHA-256 `17dc3aa2ba55abb7cab0c35145f1c8d1ca10dd4dadf3c8d4364e00734a10855e`; `python3 analysis/load_supplement.py` reports zero audit failures.
Impact: Local HTTP load p50/p95/p99 and sampled CPU/RSS are now measured, separately from browser render metrics.
Limitations/known failures: one 30-second window/cell, fixed mode order, shared-host generator and server, no CDN or saturation breakpoint; k6 ignored nonfatal `gracefulStop` option.
Commit: pending.
Next: collect scripted interaction and real-data sensitivity, then revise the Word paper and replay all evidence.

## 2026-12-23T23:18:00+05:30 — Phase 14 protocol correction — Agent: Codex — Change ID: CHG-0029
Goal: Correct the interaction endpoint before the full scripted-click matrix.
Changed: v2 interaction config and runner, protocol amendment, v1 pilot archive and defect note, new raw namespace.
Reason: The first runner stopped at a DOM mutation, which may precede display; it did not match the planned visible-update proxy.
Verification: 21 initial attempts preserved (20 DOM-timing values, one interruption failure) in archive SHA-256 `708964758c4417a0577bbd9e9265d53895a5f5e44d43a70425f564442381e2f3`; v2 code syntax and Git diff checks pass.
Impact: v1 values are excluded; v2 will report a post-paint opportunity proxy rather than field INP or exact pixel presentation.
Limitations/known failures: the double animation frame is a proxy, not a guaranteed presentation timestamp.
Commit: pending v2 pre-outcome commit.
Next: commit v2, collect 160 planned trials, audit and archive.

## 2026-12-23T23:24:00+05:30 — Phase 14 supplement — Agent: Codex — Change ID: CHG-0030
Goal: Measure a bounded scripted interaction under the main local profiles.
Changed: 160 v2 raw JSON/traces, 32-cell derived summary and audit, compressed raw archive, `evidence/interaction-supplement.md`, and phase status.
Reason: The researcher's full-study request and the Phase 14 interaction gate.
Verification: 160/160 planned trials valid, five per cell, zero audit errors; raw archive SHA-256 `4fea42afe50207761cd70a1e574929be7b51155bb71cd185b33cfe33238aa9cd`; `python3 analysis/interaction_supplement.py` reproduces 32 cell summaries.
Impact: Pointerdown-to-DOM and post-paint opportunity proxy milliseconds are measured, with the v1 pilot excluded.
Limitations/known failures: the double-frame proxy reverses direction under CPU emulation despite slower DOM handling, so it cannot support an INP or slower-device benefit claim; freshness has one version-change cycle only.
Commit: pending.
Next: real-data sensitivity and backend-delay extension, then revise paper and audit replay.

## 2026-12-23T23:28:00+05:30 — Real-data protocol — Agent: Codex — Change ID: CHG-0031
Goal: Test whether the local rendering findings change under real historical product descriptions/prices.
Changed: official UCI source inventory, deterministic 48-product extraction script/fixture, alternate API fixture path and currency display, 96-visit real-data config and runner.
Reason: The researcher authorized choosing a public dataset for the full local research.
Verification: source ZIP SHA-256 `f5385cbb54bbebf7196389109c6b0621faab0c304e3702548165e71c84aede8b`; 541,909 rows scanned, 3,802 valid distinct codes, 48 selected; canonical fixture SHA-256 `ee4a6fa7e37fa1c036e99421da669573f10f96b4d23beec41b205d64b77a243b`; five API functional tests pass with loopback permission; runner syntax and Git diff checks pass.
Impact: new treatment is a separate post-main data-content sensitivity study; original synthetic raw and internal holdout remain unchanged.
Limitations/known failures: historical UK transaction data, first 48 codes are a deterministic convenience sample, synthetic category labels, no live deployment or external model validation.
Commit: pending pre-outcome commit.
Next: commit protocol, rebuild both apps against separate source API, check parity, collect 96 visits.

## 2026-12-23T23:35:00+05:30 — Real-data sensitivity — Agent: Codex — Change ID: CHG-0032
Goal: Audit the public-data product-content extension without changing the original main result.
Changed: 96 UCI-backed raw JSON/traces, 32-cell and matched synthetic comparison tables, compressed archive, `evidence/realdata-supplement.md`, and phase status.
Reason: Researcher-authorized public dataset extension under the frozen post-main protocol.
Verification: 96/96 valid visits and traces, no source/product/price/cache mismatch; archive SHA-256 `81419ab181414a6c59a4a589912febf2369d1117d6613e971f1e526acd171a48`; `python3 analysis/realdata_supplement.py` reports zero audit errors.
Impact: bounded content sensitivity suggests the broad local CSR gap persists; small near ties among other modes vary.
Limitations/known failures: historical first-48-code snapshot, synthetic categories, separate app build/code revision, three repeats, one host; not a causal dataset effect or external model validation.
Commit: pending.
Next: restore original builds, run backend-delay extension, revise manuscript and replay.

## 2026-12-23T23:37:00+05:30 — Phase 11 extension protocol — Agent: Codex — Change ID: CHG-0033
Goal: Measure the effect of an added 200 ms frontend-to-API path on page navigation under matched Next.js builds.
Changed: separate Next build-directory option, baseline/delayed configuration, 80-visit randomized browser runner, protocol clarification and phase status.
Reason: Complete the focused backend-path extension after the local load and UCI sensitivity studies.
Verification: runner syntax and Git diff checks pass; baseline builds restored to original synthetic fixture after the UCI study. The existing Phase 11 probe verified a direct 200 ms proxy path, but the new browser outcomes have not yet been collected.
Impact: adds a separate post-main backend-delay treatment; original main raw dataset remains unchanged.
Limitations/known failures: Next.js only, loopback proxy, separate builds, no packet-level or CDN delay.
Commit: pending pre-outcome commit.
Next: commit protocol, build/start delayed instance, verify source paths and collect 80 visits.

## 2026-12-23T23:42:00+05:30 — Phase 11 extension — Agent: Codex — Change ID: CHG-0034
Goal: Verify browser-level effects of a controlled frontend-to-API delay across Next rendering modes.
Changed: 80 raw JSON/traces, 16-cell and eight-delay derived tables, compressed archive, evidence note, and CODEX phase status.
Reason: Completion of the focused backend-path study after protocol commit `aed8990`.
Verification: 80/80 valid visits; expected fixture/version/product/cache and CSR API path; zero audit errors. Archive SHA-256 `c2e14935d548aa0ea8bf0321f23411afc7d21260fd7ae1f420e5323c20039fe2`; analysis script regenerates cell and delta tables.
Impact: observed CSR/SSR LCP additions of 156–172 ms and SSR-only document TTFB addition about 169 ms support the local path explanation; SSG and warmed ISR show minimal change.
Limitations/known failures: Next.js only, 200 ms loopback proxy, one host and five repeats/cell; no CDN or variable real backend.
Commit: pending.
Next: clean replay, manuscript update and final visual review.

## 2026-12-23T23:49:00+05:30 — Phases 16, 18, 20–22 — Agent: Codex — Change ID: CHG-0035
Goal: Release the complete local empirical paper with traceable supplemental results and an honest submission gate.
Changed: `paper/build_full.py`, current five-page `paper/main.docx` and `paper/review.pdf`, preserved earlier main-only version, `paper/full-review-notes.md`, `reproducibility/replay_supplements.py`, status/README files and venue verification note.
Reason: The researcher asked to complete the full local research and full paper with millisecond testing, while specifying local-only validation and Independent Researcher affiliation.
Verification: bundled Python built Word from audited main/supplement tables; bundled LibreOffice rendered five A4 pages; every page image was visually inspected. Structural checks confirmed two-column body, 1.25-inch margins, author/affiliation and A4. Word SHA-256 `bcc602baed29c9b5180e27b1119339e93cd7938f5f9266f03e2ac905dec54212`; PDF SHA-256 `416c1ee8de2da3ae323f4a5e0675ffbb38949c5237d9529defde0036c506aa61`. `replay_main.py` verified 964 raw files and ten derived outputs; `replay_supplements.py` verified five raw archives and reproduced twelve derived outputs in a clean temporary tree.
Impact: current paper includes the 480-visit main study, 120-visit internal holdout and five separately labeled post-main checks; selector superiority is still not claimed. Phase 20 passes for author review, Phase 21 scripted replay passes with human review open, Phase 22 submission remains open.
Limitations/known failures: no external host/field validation by researcher choice; same agent performed audit; exact ICETCSIT upload route, cutoff, complete template and acceptance notice unavailable. A similarly named ICETCS venue is unrelated.
Commit: pending release commit.
Next: commit handoff and obtain author scientific approval/actual organizer instructions before any submission.

## 2026-12-23T13:24:00+05:30 — Phases 13/17/18 — Agent: Codex — Change ID: CHG-0019
Goal: Freeze the new main-study and model-validation design before outcome collection.
Changed: `protocol/main-study.md`, `main-study.yaml`, `config/main-plan.json`, `model/main-policy.json`, new main harness/runner, `.gitignore`, and live phase status.
Reason: User clarified the intended deliverable is a full empirical paper; DEC-0007.
Verification: Node syntax checks passed; generated 480 unique indexed planned visits; main config SHA-256 `47d11336d660de2da11f28ca1bc62c7d13b6a6e6ade9651acca559ccc5c5c415`; plan SHA-256 `5a3724ac882cef06cb0459189ff36532905e3d2c3bd891841595722abcaca62c`; local API and both production frontend ports responded with HTTP 200. No new main result has been collected.
Impact: pilot manuscript will be revised only after main audit and holdout validation.
Limitations/known failures: one host and browser emulation persist; server cost and field metrics unmeasured; prewarmed cache comparison does not establish cold-cache equivalence.
Commit: pending protocol freeze commit
Next: commit clean plan/harness, then collect main observations.

## 2026-12-23T22:31:00+05:30 — Phase 13 — Agent: Codex — Change ID: CHG-0020
Goal: Collect the frozen four-mode main local study separately from the pilot.
Changed: append-only `data/main/raw/` records and traces; `reproducibility/main-raw.tar.gz`, `main-raw-manifest.json`, `main-environment.json`.
Reason: User requested a full empirical paper; protocol/main-policy committed as `6ecb101` before new outcomes.
Verification: 481 attempts yielded 480 valid unique planned indices, zero missing or duplicate valid rows; one invalid Nuxt SWR attempt at plan index 320 displayed stale data version 2 and was retained before a fresh-run-ID replacement. One commit/browser/fixture hash; 481 traces. Sum of trial durations 1102.88 s; median 1.78 s.
Impact: the main study is independent of the earlier 216 pilot observations but remains pilot-informed and local.
Limitations/known failures: one host, browser emulation, prewarm did not guarantee equivalent cache state.
Commit: pending main release commit
Next: analyze and replay the main dataset.

## 2026-12-23T22:31:00+05:30 — Phase 16 — Agent: Codex — Change ID: CHG-0021
Goal: Produce auditable main tables, effects, intervals and figures.
Changed: `analysis/main.py`, `main_plot.py`, `data/main/derived/`, `figures/main-lcp-*.png`, `evidence/main-audit.md`.
Reason: Phase 16 gate on the predeclared 480-row main matrix.
Verification: 96 mode cells (n=5), 120 matched four-mode blocks, 12 stratified fixed-scenario bootstrap comparisons; all SSR/SSG/cache−CSR paired differences negative in each framework/network row. LCP element tags recorded (content H2; catalogue/interactive P); chronological quartile cell-centered median residuals all 0 ms. Archive/replay matches all ten derived files.
Impact: paper uses within-framework descriptive LCP differences; no p-values or population/field generalization.
Limitations/known failures: intervals conditional on fixed local scenarios; no server cost, concurrent load or CDN evidence.
Commit: pending main release commit
Next: evaluate frozen policy on held-out groups.

## 2026-12-23T22:31:00+05:30 — Phases 17–18 — Agent: Codex — Change ID: CHG-0022
Goal: Train a transparent constrained page selector and evaluate it on whole held-out scenarios.
Changed: `model/main-policy.json` was frozen pre-outcome; `data/main/derived/selector-training.json`, `holdout-policy.csv`, and `holdout-summary.json` now report results.
Reason: RQ3 and DEC-0007/0008.
Verification: 360 training visits, 120 held-out visits across six framework × workload groups; median selector regret 6 ms, 6/6 groups within 20 ms of best eligible, fixed SSR median regret 0 ms, fixed ISR/SWR 4 ms, fixed CSR 1244 ms. Manual-minus-selector median 0 ms; interactive group differences 1136/1348 ms favor selector versus manual CSR. Whole scenario groups excluded from training.
Impact: no selector-superiority claim; the negative fixed-SSR comparison is reported.
Limitations/known failures: internal same-host holdout, LCP-only objective, no server-resource utility or external validation.
Commit: pending main release commit
Next: revise manuscript with the actual result.

## 2026-12-23T22:31:00+05:30 — Phase 20 — Agent: Codex — Change ID: CHG-0023
Goal: Replace the historical pilot proposal with a full local-study Word manuscript for author review.
Changed: `paper/build_full.py`, current `paper/main.docx` and `review.pdf`; preserved `paper/pilot.docx` and `pilot-review.pdf`; `paper/full-review-notes.md`; root/reproduction README.
Reason: User explicitly wants a full paper rather than only the pilot.
Verification: bundled Python/LibreOffice rendered current Word to four A4 pages; all final pages visually checked, two figures/captions and references readable, two-column body and 1.25-inch margins verified structurally. Word SHA-256 `b15ba69a0a642fff6593bf22c25f372dd93fe0372723bfcdffc94d1242e5a494`; PDF SHA-256 `04b2e1b2a662c5a52ed388f3ac115c4b5d3127791c3b8cf8f8a280b7b05f7875`.
Impact: manuscript now contains 480 valid main visits and internal holdout, accurately reports one invalid attempt and lack of selector superiority.
Limitations/known failures: no author affiliation supplied; organizer template/eligibility/route/cutoff unconfirmed; human scientific review pending.
Commit: pending main release commit
Next: replay, claim audit and author review.

## 2026-12-23T22:31:00+05:30 — Phase 21 — Agent: Codex — Change ID: CHG-0024
Goal: Release an independently runnable raw-to-paper evidence path.
Changed: `reproducibility/package_main.py`, `replay_main.py`, `make_main_environment.py`, main archive/manifest/environment, derived data dictionary and `evidence/main-audit.md`.
Reason: Phase 21 reproducibility gate.
Verification: 964 raw files checksum-verified; deterministic archive SHA-256 `aad590b2da93c5d70f96fe1da939c822c5f5c3b5b2ec8f3c14e323e5a1ade87d`; isolated temporary replay matched all ten derived files. Python compilation and Git diff checks pass. Full-paper numerical claims map to the derived tables; source citations map to supplied/primary texts and official framework docs.
Impact: another person can replay the full local study without an AI agent.
Limitations/known failures: same agent performed replay/claim audit; independent human review remains necessary.
Commit: pending main release commit
Next: commit, hand off and await author/organizer review.

## 2026-12-23T22:33:00+05:30 — Phase 22 handoff — Agent: Codex — Change ID: CHG-0025
Goal: Record the released full-study package and exact remaining submission decisions.
Changed: `HANDOFF.md`, `PROGRESS.md`.
Reason: End-of-session handoff requirement and user's request to resume accurately after interruption.
Verification: release commit `d9068a5` exists; main raw replay, four-page Word/PDF inspection and artifact hashes are recorded above.
Impact: no experimental data or manuscript content changed.
Limitations/known failures: author/supervisor scientific review, affiliation if required, abstract eligibility, upload route, cutoff time/timezone, complete template, and disclosure/anonymity rules remain unresolved; Phase 22 is not passed.
Commit: this handoff commit
Next: author and organizer review.

## 2026-12-25T10:43:00+05:30 — Phases 20–22 — Agent: Antigravity — Change ID: CHG-0036
Goal: Finish the interrupted Codex CHG-0035 wrap-up, independently verify all archives and manuscript claims, fix figure label clipping, and commit a clean release.
Changed: `analysis/main_plot.py` (`right=.99` → `.93`), regenerated `figures/main-lcp-fast-column.png` and `figures/main-lcp-slow-column.png`, updated matching-dimension media in `paper/main.docx`, re-rendered `paper/review.pdf`, updated `paper/full-review-notes.md`, `PROGRESS.md`, `CODEX.md`, and appended `HND-0003` to `HANDOFF.md`.
Reason: Codex hit its usage limit with CHG-0035 uncommitted and without `HND-0003`. Visual inspection of `paper/review.pdf` page 3 revealed right-edge clipping of the `R` in `Warm ISR/SWR` in both figures.
Verification: `python3 reproducibility/replay_main.py` (964 raw files, 10/10 derived match), `python3 reproducibility/replay_supplements.py` (5/5 archive hashes, 12/12 derived match), and `python3 reproducibility/replay.py` (437 pilot raw files, 4/4 derived match) all exited 0. `python3 -m py_compile` passed. All hardcoded claims checked against derived JSON/CSV and `evidence/profile-calibration.json`. DOCX structural check confirmed A4, 1.25-inch margins, Times New Roman 11 pt single spacing, 14 pt bold centered title, 12 pt centered author, 2 columns. LibreOffice rendered 5 A4 pages; all 5 visually inspected, confirming unclipped `Warm ISR/SWR` in Figs. 1 and 2. Updated hashes: `paper/main.docx` `a9a328cf949a83891471ad76b3fdf2e5a9797f8e30e7798800f9c818d1bca383`; `paper/review.pdf` `4b0bc93a57c6c5fec1cae6aeaf7bd7cce663a56b167bdba0944b03c1f1c737aa`; `main-lcp-fast-column.png` `e7d2476c47104bbc6c5903375ca628b6435962e10e042c50ece35acb34408597`; `main-lcp-slow-column.png` `c9537a6324c7c91123bf63aac20e97462fb67c68fd588fb0e6d6b051dbedecdc`.
Impact: Fixes a visible figure-label defect without altering any benchmark observation, derived table, statistical value, or scientific claim.
Limitations/known failures: `python-docx` is only in a cached Python 3.12 uv wheel while host Python is 3.15, so DOCX images were replaced directly in-zip at identical `(927, 1592)` PNG dimensions without XML changes. Independent human scientific review, acceptance notice, exact ICETCSIT upload route, cutoff time/timezone, complete template, and submission remain open (Phase 22).
Commit: this release commit.
Next: Nihal T reviews `paper/review.pdf` / `paper/main.docx`, confirms organizer instructions for today's Dec 25 deadline, and submits if satisfied.

## 2026-12-25T12:26:00+05:30 — Phases 01 & 20 — Agent: Antigravity — Change ID: CHG-0037
Goal: Expand verified IEEE/Springer/standards references, improve manuscript prose per editorial review, rebuild Word/PDF, and add a standalone Overleaf LaTeX package.
Changed: `references/bibliography.bib`, `references/search-log.md`, `references/literature-matrix.csv`, `paper/build_full.py` (added offline stdlib OOXML builder + revised prose + 13 references), regenerated `paper/main.docx` and `paper/review.pdf`, created `paper/overleaf/` (`main.tex`, `references.bib`, figures, `README.md`), updated `paper/full-review-notes.md`, `PROGRESS.md`, `CODEX.md`, and appended `HND-0004` to `HANDOFF.md`.
Reason: User requested additional IEEE/Scopus/journal references, addressing Claude's editorial review items (leftover prompt sentence, repeated disclaimers, compressed Abstract/Section 6), and an Overleaf LaTeX copy alongside the Word and PDF files.
Verification: All 5 new DOIs/records verified via web search before citing (metadata/abstract level recorded honestly in `search-log.md`). `py_compile`, `build_full.py`, and LibreOffice PDF conversion exited 0. Overleaf check confirmed 13 BibTeX keys = 13 `\cite{}` calls (0 missing, 0 unused), braces 91/91, no leftover prompt wording, and both PNGs present. All 5 rendered pages of `paper/review.pdf` visually inspected (balanced columns on page 5, unclipped `Warm ISR/SWR` in Figs. 1–2). Hashes: `paper/main.docx` `396c127e2bf5b79e9777efb47d1fb6f8ac621b9b4972170286934a726d992736`; `paper/review.pdf` `3c4d7dbef4203f115ea7be18c9029630a8a65209910d295f89108d994a159ecc`; `paper/overleaf/main.tex` `4bfdd1233e268595d7e50c1d91e85998c97d9f42245ae1503ef7bd50d8c30364`; `paper/overleaf/references.bib` `1552c040a91e6376f3f31a6c0fdfbcd6d180db326d69778ce6f9b3a27330dde1`.
Impact: Strengthens literature coverage and prose readability with zero changes to underlying raw data, derived metrics, or scientific conclusions.
Limitations/known failures: Full PDF text was not read for Savenko2025, Kowalczyk2024, Fahrudin2025, or Vepsalainen2025 (only verified metadata/abstract summaries were used for high-level statements). Overleaf `.tex` was checked structurally but not compiled with `pdflatex` locally (not installed on host). Official plagiarism screening (Turnitin/iThenticate) and venue AI-disclosure compliance remain author/venue steps.
Commit: this release commit.
Next: Nihal T reviews `paper/review.pdf` / `paper/main.docx` (and optionally compiles `paper/overleaf/` on Overleaf), verifies ICETCSIT instructions, applies any AI-use disclosure rule, and submits.

## 2026-12-25T15:40:00+05:30 — Phase 20 — Agent: Antigravity — Change ID: CHG-0038
Goal: Add the public GitHub repository URL (`https://github.com/MrNihalT/ResearchPepper`) in a Data Availability section and remove vague "released" wording.
Changed: `paper/build_full.py`, `paper/main.docx`, `paper/review.pdf`, `paper/overleaf/main.tex`, `paper/full-review-notes.md`, `PROGRESS.md`, and `HANDOFF.md` (`HND-0005`).
Reason: Reviewer flagged missing link for "released"/"archived" data; researcher supplied public repo `https://github.com/MrNihalT/ResearchPepper` (verified reachable via `git ls-remote`, already holding `e7f1f82`).
Verification: `grep -ci "released"` returned 0 for both `build_full.py` and `main.tex`. Rebuilt `paper/main.docx` and re-rendered `paper/review.pdf` (5 balanced A4 pages; page 5 visually inspected — URL renders on one unbroken line). Hashes: `paper/main.docx` `858b927e34e5ab26b7ded29f3cc3f385df26e1494ffff148bcc0fe0a6f65587a`; `paper/review.pdf` `f7a335945c91d56542bcf1ebdaa2d71b5f66df06e319ee4d069593dc93dd28b5`; `paper/overleaf/main.tex` `d4501dddab609261d69953038b18f95ba2aa134c30556c95bab32b65a091056a`.
Impact: Resolves missing data-availability link without altering any experimental result.
Limitations/known failures: Push this new commit to GitHub so `main.docx`/`review.pdf`/`overleaf/main.tex` on GitHub include the link. Researcher must notify the ICETCSIT coordinator that the final paper's title and scope were refined from the initial proposal abstract.
Commit: this release commit.
Next: Push commit to GitHub, send coordinator note about updated title/abstract scope, and submit `paper/main.docx`.

## 2026-12-25T15:55:00+05:30 — Phase 22 — Agent: Antigravity — Change ID: CHG-0039
Goal: Record the researcher-reported full-paper submission to ICETCSIT 2027.
Changed: `PROGRESS.md`, `CODEX.md`, `CHANGELOG.md`, `HANDOFF.md` (`HND-0006`).
Reason: Nihal T confirmed in chat that the full paper was submitted.
Verification: No manuscript, code, or data files modified. Submission status is recorded as researcher-reported until organizer receipt confirmation arrives.
Impact: Closes active submission preparation; retains pending receipt/review follow-up.
Limitations/known failures: Push commits `76c7072` and this log commit to GitHub if not yet pushed so the public repo matches the submitted manuscript.
Commit: this log commit.
Next: Save organizer receipt confirmation and prepare for any revision/registration/presentation request (Jan 1, 2027 registration / Jan 12, 2027 conference per poster).
