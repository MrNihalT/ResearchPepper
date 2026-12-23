#!/usr/bin/env python3
"""Record the actual pilot toolchain and checksums used in the release."""

import hashlib
import json
import platform
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def version(command):
    return subprocess.check_output(command, text=True).strip()


record = {
    "kind": "exploratory_pilot_environment",
    "pilot_git_commit": json.loads((ROOT / "data/derived/data-quality.json").read_text())["git_commits"][0],
    "platform": platform.platform(),
    "machine": platform.machine(),
    "node": version(["node", "--version"]),
    "python_analysis": version(["python3", "--version"]),
    "chrome_browser_version_from_raw": json.loads((ROOT / "data/derived/data-quality.json").read_text())["browser_versions"][0],
    "plan_sha256": json.loads((ROOT / "config/pilot-plan.json").read_text())["plan_sha256"],
    "config_sha256": json.loads((ROOT / "config/pilot-plan.json").read_text())["config_sha256"],
    "api_fixture_file_sha256": sha("apps/api/fixtures/catalogue.json"),
    "api_fixture_canonical_sha256_from_raw": json.loads((ROOT / "data/derived/data-quality.json").read_text())["api_fixture_sha256"][0],
    "next_lock_sha256": sha("apps/next/package-lock.json"),
    "nuxt_lock_sha256": sha("apps/nuxt/package-lock.json"),
    "raw_archive_sha256": sha("reproducibility/pilot-raw.tar.gz"),
    "raw_manifest_sha256": sha("reproducibility/raw-manifest.json"),
    "raw_file_count": len(json.loads((ROOT / "reproducibility/raw-manifest.json").read_text())["files"]),
    "analysis_scripts": ["analysis/analyze.py", "analysis/plot.py", "analysis/plot_columns.py"],
    "scope": "local loopback, one host, exploratory pilot; no CDN or independent holdout",
}
(ROOT / "reproducibility/environment.json").write_text(json.dumps(record, indent=2) + "\n")
print(json.dumps(record, indent=2))
