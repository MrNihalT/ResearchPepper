#!/usr/bin/env python3
"""Create a deterministic checksum manifest and archive for the main study."""
import gzip,hashlib,io,json,tarfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];RAW=ROOT/'data/main/raw';OUT=ROOT/'reproducibility/main-raw.tar.gz';MAN=ROOT/'reproducibility/main-raw-manifest.json'
files=sorted(p for p in RAW.rglob('*') if p.is_file())
entries=[{'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]
MAN.write_text(json.dumps({'kind':'main_raw_checksum_manifest','files':entries},indent=2)+'\n')
with OUT.open('wb') as stream:
 with gzip.GzipFile(fileobj=stream,mode='wb',mtime=0,filename='') as zipped:
  with tarfile.open(fileobj=zipped,mode='w') as archive:
   for path in files:
    data=path.read_bytes();info=tarfile.TarInfo(str(path.relative_to(ROOT)));info.size=len(data);info.mtime=0;info.uid=info.gid=0;info.uname=info.gname='';info.mode=0o644;archive.addfile(info,io.BytesIO(data))
print(json.dumps({'files':len(files),'archive_bytes':OUT.stat().st_size,'archive_sha256':hashlib.sha256(OUT.read_bytes()).hexdigest(),'manifest_sha256':hashlib.sha256(MAN.read_bytes()).hexdigest()}))
