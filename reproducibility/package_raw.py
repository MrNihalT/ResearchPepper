#!/usr/bin/env python3
"""Package append-only raw files with checksums in a deterministic archive."""

import gzip
import hashlib
import io
import json
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "reproducibility" / "pilot-raw.tar.gz"
MANIFEST = ROOT / "reproducibility" / "raw-manifest.json"
files = sorted(path for path in RAW.rglob("*") if path.is_file() and path.name != ".gitkeep")
entries = []
for path in files:
    data = path.read_bytes()
    entries.append({"path": str(path.relative_to(ROOT)), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
manifest = {"kind": "pilot_raw_checksum_manifest", "files": entries}
MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n")
with OUTPUT.open("wb") as stream:
    with gzip.GzipFile(fileobj=stream, mode="wb", mtime=0, filename="") as zipped:
        with tarfile.open(fileobj=zipped, mode="w") as archive:
            for path in files:
                data = path.read_bytes()
                info = tarfile.TarInfo(str(path.relative_to(ROOT)))
                info.size = len(data)
                info.mtime = 0
                info.uid = info.gid = 0
                info.uname = info.gname = ""
                info.mode = 0o644
                archive.addfile(info, io.BytesIO(data))
print(json.dumps({"files": len(entries), "archive_bytes": OUTPUT.stat().st_size, "archive_sha256": hashlib.sha256(OUTPUT.read_bytes()).hexdigest(), "manifest_sha256": hashlib.sha256(MANIFEST.read_bytes()).hexdigest()}))
