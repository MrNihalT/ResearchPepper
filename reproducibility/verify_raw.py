#!/usr/bin/env python3
"""Verify that the released raw archive exactly matches its checksum manifest."""

import hashlib
import json
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT / "reproducibility" / "raw-manifest.json").read_text())
expected = {entry["path"]: entry for entry in manifest["files"]}
seen = set()
with tarfile.open(ROOT / "reproducibility" / "pilot-raw.tar.gz", "r:gz") as archive:
    for member in archive.getmembers():
        if not member.isfile() or member.name not in expected or member.name in seen:
            raise SystemExit(f"unexpected/duplicate entry: {member.name}")
        data = archive.extractfile(member).read()
        entry = expected[member.name]
        if len(data) != entry["bytes"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
            raise SystemExit(f"checksum mismatch: {member.name}")
        seen.add(member.name)
if seen != set(expected):
    raise SystemExit(f"missing entries: {sorted(set(expected) - seen)}")
print(f"Verified {len(seen)} raw files against manifest")
