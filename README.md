# A Controlled Local Study of Web Rendering Modes and a Held-Out Page Selector

- **Author:** Nihal T (Independent Researcher)
- **Target Venue:** International Conference on Emerging Trends in Computer Science and Information Technology (ICETCSIT 2027)
- **Repository:** https://github.com/MrNihalT/ResearchPepper

This repository contains the full experimental codebase, frozen benchmark protocols, raw data archives, derived tables, analysis scripts, figures, and manuscript files for a controlled local empirical comparison of **CSR**, **SSR**, **SSG**, and **revalidating caches** (Next.js ISR / Nuxt Node-server SWR) across **Next.js** and **Nuxt**.

---

## Read the Paper

| Format | File | Description |
| --- | --- | --- |
| **PDF (Recommended to read)** | [paper/review.pdf](paper/review.pdf) | 5-page A4 formatted review copy with Figures 1–2 and 13 references |
| **Word (Editable)** | [paper/main.docx](paper/main.docx) | Editable manuscript matching ICETCSIT 2027 poster formatting |
| **Overleaf / LaTeX** | [paper/overleaf/](paper/overleaf/) | Standalone LaTeX package ([main.tex](paper/overleaf/main.tex), [references.bib](paper/overleaf/references.bib), figures, [README.md](paper/overleaf/README.md)) |

---

## Key Results at a Glance

### Main Browser Study (480 valid visits)

Design: `2 frameworks × 4 modes × 3 workloads × 2 network targets × 2 nominal CPU targets × 5 repetitions = 480` valid unique visits (1 invalid stale-version Nuxt SWR attempt retained and replaced). Measured in headless Chrome via Playwright over loopback on a single macOS arm64 host (`390 × 844` viewport).

**Pooled LCP medians (ms, `n = 30` per cell):**

| Framework | Network | CSR | SSR | SSG | Warm ISR / SWR | Median SSR − CSR (95% bootstrap) |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| **Next.js** | Fast | 350 | 128 | 126 | 126 | −228 ms (`[-228, -218]`) |
| **Next.js** | Slow | 1770 | 664 | 668 | 668 | −1106 ms (`[-1106, -1102]`) |
| **Nuxt** | Fast | 372 | 126 | 128 | 130 | −242 ms (`[-244, -240]`) |
| **Nuxt** | Slow | 2010 | 670 | 670 | 676 | −1340 ms (`[-1344, -1336]`) |

*See [figures/main-lcp-fast-column.png](figures/main-lcp-fast-column.png), [figures/main-lcp-slow-column.png](figures/main-lcp-slow-column.png), and [evidence/main-audit.md](evidence/main-audit.md) for all 96 mode cells and 120 matched blocks.*

### Internal Whole-Scenario Holdout (360 train / 120 held-out visits)

Held-out scenario: `slow network + nominal CPU 6×` across 6 framework × workload groups ([model/main-policy.json](model/main-policy.json), [data/main/derived/holdout-summary.json](data/main/derived/holdout-summary.json)).

| Policy | Median Regret vs. Best Eligible | Notes |
| --- | ---: | --- |
| **Constrained selector** | 6 ms | 6/6 groups within the frozen 20 ms near-tie band |
| **Fixed SSR** | **0 ms** | Best baseline — selector did **not** beat fixed SSR |
| **Fixed ISR / SWR** | 4 ms | Warm-cache baseline |
| **Fixed CSR** | 1244 ms | Slowest baseline |

### Post-Main Supplementary Studies (archived separately)

| Study | Scope | Key Finding | Details |
| --- | --- | --- | --- |
| **Lighthouse 13.9.1** | 72 mobile-sim audits | Content LCP median: Next CSR/SSR 2103/602 ms; Nuxt 751/751 ms; TBT = 0, CLS = 0 | [evidence/lighthouse-supplement.md](evidence/lighthouse-supplement.md) |
| **Concurrent HTTP Load (k6)** | 24 cells (1/5/20 VUs), 29,995 reqs | 0 HTTP failures; at 20 VUs p95: Next SSR/SSG 32.9/4.8 ms, Nuxt 14.1/4.5 ms | [evidence/load-supplement.md](evidence/load-supplement.md) |
| **Scripted Click Interaction (v2)** | 160 pointer-click trials | CPU 1×→6× DOM median 0.9→3.2 ms; double-rAF proxy 35.4→29.3 ms (frame-scheduling sensitive) | [evidence/interaction-supplement.md](evidence/interaction-supplement.md) |
| **Real-Data Sensitivity (UCI)** | 96 visits, 48 real products | Median \|real − synthetic\| LCP diff: 4 ms (max 16 ms); CSR gap persists in 8/8 groups | [evidence/realdata-supplement.md](evidence/realdata-supplement.md) |
| **Backend API Delay (Next.js)** | 80 visits, 200 ms API proxy | CSR LCP +156/+164 ms (TTFB +0 ms); SSR LCP +164/+172 ms (TTFB ≈ +169 ms); SSG/ISR +0–12 ms | [evidence/backend-delay-supplement.md](evidence/backend-delay-supplement.md) |

---

## Repository Structure

```text
.
├── apps/
│   ├── api/                 # Deterministic versioned 48-product Node API (port 4300)
│   ├── next/                # Production Next.js app (CSR/SSR/SSG/ISR, port 4400) + harnesses
│   └── nuxt/                # Production Nuxt app (CSR/SSR/SSG/SWR, port 4500)
├── analysis/                # Python derivation and figure-generation scripts
├── benchmarks/              # Backend delay proxy (port 4600) and cache-state notes
├── config/                  # Frozen plans and benchmark configuration JSONs
├── data/
│   ├── derived/             # Exploratory pilot derived tables (216 visits)
│   ├── main/derived/        # Main study derived tables (480 visits + 120 holdout)
│   └── supplement/          # Five supplementary derived datasets (12 output files)
├── evidence/                # Audit reports, calibration records, and defect logs
├── figures/                 # Publication figures (PNG/PDF)
├── model/                   # Pre-outcome constrained page-selection policy
├── paper/
│   ├── main.docx            # Editable Word manuscript
│   ├── review.pdf           # Formatted 5-page A4 review PDF
│   ├── build_full.py        # Reproducible manuscript builder (uses audited tables)
│   └── overleaf/            # Standalone LaTeX/Overleaf bundle
├── protocol/                # Frozen main, pilot, and supplementary protocols
├── references/              # BibTeX bibliography, literature matrix, UCI source note
├── reproducibility/         # Raw data archives (.tar.gz), manifests, and replay scripts
└── tests/                   # Mode verification scripts for Next.js and Nuxt
```

---

## Reproduce All Results Offline

Requires **Python 3** (no browser, servers, or internet needed). Each script verifies SHA-256 checksums of its raw archive, extracts to a temporary directory, rederives all tables, and compares outputs byte-for-byte:

```sh
# Main 480-visit study (964 raw files -> 10 derived outputs)
python3 reproducibility/replay_main.py

# Five supplementary studies (5 raw archives -> 12 derived outputs)
python3 reproducibility/replay_supplements.py

# Earlier 216-visit exploratory pilot (437 raw files -> 4 derived outputs)
python3 reproducibility/replay.py
```

See [reproducibility/README.md](reproducibility/README.md) for environment manifests, archive hashes, and direct analysis commands.

---

## Run the Applications Locally

Requires **Node.js 24.22.1**. Start the three production servers in separate terminals:

```sh
# 1. Shared versioned API (http://127.0.0.1:4300)
cd apps/api && npm run seed && npm test && ALLOW_TEST_MUTATION=1 npm start

# 2. Next.js production app (http://127.0.0.1:4400)
cd apps/next && npm ci && npm run build && npm start

# 3. Nuxt production app (http://127.0.0.1:4500)
cd apps/nuxt && npm ci && npm run build && NITRO_HOST=127.0.0.1 NITRO_PORT=4500 npm start
```

Available routes on both frontends: `/{csr|ssr|ssg|isr}/{content|catalogue|interactive}`

*(On Nuxt, `isr` maps to its local Node-server `swr: 5` route; see [evidence/mode-verification.md](evidence/mode-verification.md).)*

Verify mode behavior and interaction parity:

```sh
node tests/verify-next.mjs
node tests/verify-nuxt.mjs
cd apps/next && npm run test:browser
NEXT_BASE_URL=http://127.0.0.1:4500 npm run test:browser
```

> **Security note:** `ALLOW_TEST_MUTATION=1` enables a local in-memory data-version toggle used only for freshness testing. Do not expose these servers to the public internet.

---

## Rebuild the Manuscript

```sh
# Regenerate Figures 1 and 2 from audited summary CSVs
MPLCONFIGDIR=tmp/matplotlib python3 analysis/main_plot.py

# Rebuild paper/main.docx from audited derived tables
python3 paper/build_full.py
```

To compile the LaTeX version, upload all files inside [paper/overleaf/](paper/overleaf/) to Overleaf with compiler **pdfLaTeX** and main document `main.tex`.

---

## Scope & Limitations

- All experiments ran on **one macOS arm64 host over loopback** with no CDN, real network path, or physical mobile hardware.
- Browser throttling is emulation (`nominal 6× CPU` yielded ≈ `3.2–3.3×` slowdown on a calibration loop).
- Next.js ISR is prebuilt at build time, while Nuxt local SWR generates on its first request; prewarming matches warm-cache navigation, not cold starts.
- The whole-scenario policy holdout is **internal** (same host and application as training) and optimizes LCP without a server-cost weight.
- The k6 load suite runs one 30-second window per cell sharing a host with the generator; the double-frame click proxy is frame-scheduling sensitive and is **not** field INP.
- The UCI Online Retail snapshot is a deterministic 48-product historical convenience sample with synthetic UI category labels, used for content sensitivity only.
- Failed/excluded attempts are preserved transparently: one stale-version Nuxt SWR main attempt (`data/main/raw`) and 21 DOM-only v1 interaction pilot attempts ([evidence/interaction-v1-pilot-defect.md](evidence/interaction-v1-pilot-defect.md)).

---

## Third-Party Data & References

- Licensed reference PDFs and organizer images are excluded from this repository; citations and DOIs are provided in [references/bibliography.bib](references/bibliography.bib).
- The historical real-data sensitivity fixture derives from the **UCI Online Retail** dataset (Daqing Chen, 2015, DOI: `10.24432/C5BW33`, **CC BY 4.0**). See [references/uci-retail-source.md](references/uci-retail-source.md) for the exact source hash and deterministic selection script.

---

## Citation

```bibtex
@misc{nihalt2026rendering,
  author       = {Nihal T},
  title        = {A Controlled Local Study of Web Rendering Modes and a Held-Out Page Selector},
  year         = {2026},
  howpublished = {GitHub repository},
  url          = {https://github.com/MrNihalT/ResearchPepper}
}
```
