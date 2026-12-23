# Reproduce the exploratory pilot

The code, configurations, derived tables, figures, manuscript, raw checksum manifest, and 7.1 MB raw archive are in this repository. The three researcher-supplied source files under `data/` are ignored by Git, including the licensed reference PDF. The archive contains 437 raw files (216 planned navigation JSON records and traces, plus smoke/focused records and progress/manifest files); it has SHA-256 `89d90bde7fb6050aa2282da9d1417699b35c9f7f60620950e39466bf1653d90c`. Read `environment.json` for the observed toolchain and checksums. No external data service is needed for replay.

From the repository root, with Python 3 and Node 24 installed:

```sh
python3 reproducibility/verify_raw.py
python3 reproducibility/replay.py
python3 analysis/analyze.py
MPLCONFIGDIR=tmp/matplotlib python3 analysis/plot_columns.py
```

The replay unpacks only verified `data/raw/` members into a temporary tree and compares four derived-file hashes. For direct analysis, extract the archive at the repository root first if `data/raw/` is absent. The plotting scripts require Matplotlib. Regenerate the editable paper with the bundled/documented Python dependencies and `python3 paper/build.py`; render `paper/main.docx` to PDF and inspect every page before use.

The experiment is a local loopback pilot. A new collection must use production builds and running API/Next/Nuxt servers as described in the root `README.md`, record its own environment and plan, and keep observations append-only. Do not reuse the archived trial IDs or treat this archive as a held-out validation set.
