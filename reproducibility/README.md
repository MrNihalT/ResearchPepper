# Reproduce the rendering studies

## Current full-paper main study

The current paper uses `main-raw.tar.gz` (964 archived files; SHA-256 `aad590b2da93c5d70f96fe1da939c822c5f5c3b5b2ec8f3c14e323e5a1ade87d`) and `main-raw-manifest.json`. The archive retains 480 valid visits, one invalid cache-contaminated attempt, 481 traces, and progress/manifest files. `main-environment.json` records the frozen collection commit, browser, plan/policy hashes, and lockfile hashes. The ten derived outputs and data dictionary are under `data/main/derived/`. From the repository root:

```sh
python3 reproducibility/replay_main.py
python3 analysis/main.py
MPLCONFIGDIR=tmp/matplotlib python3 analysis/main_plot.py
```

The replay checksum-verifies all raw members, extracts them into an isolated temporary tree, rederives the ten outputs, and compares their SHA-256 values. Direct analysis requires the raw archive to be extracted at repository root if `data/main/raw/` is absent. `paper/build_full.py` uses the audited tables to build the current editable Word manuscript; render and inspect every page before submission. The main-study holdout is **internal** and restricted to the stated slow-network/CPU-target-6 scenario groups. It does not establish selector superiority over fixed SSR or external validity.

## Post-main local supplements

Run `python3 reproducibility/replay_supplements.py` from the repository root. It verifies the SHA-256 of five frozen raw archives, safely extracts them in a clean temporary tree, reruns each analysis script, and compares all twelve derived outputs byte-for-byte with the committed tables. The studies are Lighthouse navigation (72 reports), k6 HTTP load (24 cells and 29,995 measured-window requests), corrected pointer clicks (160 trials), UCI product-snapshot sensitivity (96 visits), and Next.js backend delay (80 visits). Their raw archives are named `lighthouse-supplement-raw.tar.gz`, `load-supplement-raw.tar.gz`, `interaction-v2-raw.tar.gz`, `realdata-supplement-raw.tar.gz`, and `backend-delay-supplement-raw.tar.gz`. Configs and units are in `config/*-supplement.json` and the corresponding evidence/data-dictionary notes. The 21 initial DOM-only click attempts are separately preserved in `interaction-v1-pilot-raw.tar.gz` and excluded.

These studies were planned after the original main outcomes. They must not be pooled with the 480-visit main matrix or treated as a new blind selector holdout. The UCI source workbook is not in Git; `references/uci-retail-source.md` gives its official URL, license, ZIP hash and deterministic product-only extraction rule. `paper/build_full.py` reads the committed supplementary tables to regenerate the current five-page Word paper.

## Historical exploratory pilot

The prior pilot is frozen in `pilot-raw.tar.gz` (437 files; SHA-256 `89d90bde7fb6050aa2282da9d1417699b35c9f7f60620950e39466bf1653d90c`). The three researcher-supplied source files under `data/` are ignored by Git, including the licensed reference PDF. Its observed toolchain is in `environment.json`. Reproduce it with:

```sh
python3 reproducibility/verify_raw.py
python3 reproducibility/replay.py
python3 analysis/analyze.py
MPLCONFIGDIR=tmp/matplotlib python3 analysis/plot_columns.py
```

The pilot replay verifies raw members and compares four derived-file hashes. For direct pilot analysis, extract the archive at the repository root first if `data/raw/` is absent. The plotting scripts require Matplotlib. `paper/build.py` regenerates the archived pilot Word document `paper/pilot.docx`. Pilot observations are excluded from the main dataset and its holdout.

A new collection must use production builds and running API/Next/Nuxt servers, record its own environment and plan, and keep raw observations append-only. Do not reuse either archived dataset as a new independent holdout.
