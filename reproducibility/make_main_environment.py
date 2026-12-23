#!/usr/bin/env python3
"""Record the frozen main-study toolchain and released artifact hashes."""

import hashlib
import json
import platform
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
quality = json.loads((ROOT / "data/main/derived/main-quality.json").read_text())
plan = json.loads((ROOT / "config/main-plan.json").read_text())


def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


record = {
    "kind": "main_local_study_environment",
    "collection_git_commit": quality["git_commits"][0],
    "platform": platform.platform(),
    "machine": platform.machine(),
    "node": subprocess.check_output(["node", "--version"], text=True).strip(),
    "python_analysis": subprocess.check_output(["python3", "--version"], text=True).strip(),
    "chrome_browser_version_from_raw": quality["browser_versions"][0],
    "plan_sha256": plan["plan_sha256"],
    "config_sha256": plan["config_sha256"],
    "policy_sha256": sha("model/main-policy.json"),
    "api_fixture_canonical_sha256_from_raw": quality["fixture_hashes"][0],
    "next_lock_sha256": sha("apps/next/package-lock.json"),
    "nuxt_lock_sha256": sha("apps/nuxt/package-lock.json"),
    "main_raw_archive_sha256": sha("reproducibility/main-raw.tar.gz"),
    "main_raw_manifest_sha256": sha("reproducibility/main-raw-manifest.json"),
    "main_raw_file_count": len(json.loads((ROOT / "reproducibility/main-raw-manifest.json").read_text())["files"]),
    "valid_visits": quality["valid"],
    "invalid_attempts_retained": len(quality["invalid_attempts"]),
    "scope": "one-host local loopback main lab study; 120-visit internal scenario holdout, no external validation",
}
(ROOT / "reproducibility/main-environment.json").write_text(json.dumps(record, indent=2) + "\n")
print(json.dumps(record, indent=2))
