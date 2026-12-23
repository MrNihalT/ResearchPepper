#!/usr/bin/env python3
"""Replay derived pilot tables from the raw archive in an isolated temp tree."""

import hashlib
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = ["data-quality.json", "navigation-summary.csv", "navigation-pairs.csv", "paired-lcp-bootstrap.csv"]
subprocess.run(["python3", str(ROOT / "reproducibility/verify_raw.py")], check=True)
with tempfile.TemporaryDirectory(prefix="rendering-replay-") as tmp:
    base = Path(tmp)
    for file in ["analysis/analyze.py", "config/pilot-plan.json"]:
        target = base / file
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / file, target)
    with tarfile.open(ROOT / "reproducibility/pilot-raw.tar.gz", "r:gz") as archive:
        for member in archive.getmembers():
            if not member.isfile() or not member.name.startswith("data/raw/") or ".." in Path(member.name).parts:
                raise SystemExit(f"Unsafe member: {member.name}")
            target = base / member.name
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.extractfile(member) as source, target.open("wb") as dest:
                shutil.copyfileobj(source, dest)
    result = subprocess.run(["python3", "analysis/analyze.py"], cwd=base, capture_output=True, text=True)
    if result.returncode:
        raise SystemExit(result.stdout + result.stderr)
    for name in FILES:
        expected = hashlib.sha256((ROOT / "data/derived" / name).read_bytes()).hexdigest()
        actual = hashlib.sha256((base / "data/derived" / name).read_bytes()).hexdigest()
        if expected != actual:
            raise SystemExit(f"Derived mismatch: {name}: {expected} != {actual}")
        print(f"MATCH {name} {actual}")
print("Clean temporary replay matched all four released derived files")
