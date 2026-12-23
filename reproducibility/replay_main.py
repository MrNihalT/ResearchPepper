#!/usr/bin/env python3
"""Verify and replay the frozen main study in a clean temporary tree."""
import hashlib,json,shutil,subprocess,tarfile,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
MAN=json.loads((ROOT/'reproducibility/main-raw-manifest.json').read_text());EXPECTED={e['path']:e for e in MAN['files']}
DERIVED=['main-quality.json','main-summary.csv','main-pairs.csv','main-order-check.json','main-network-median.csv','main-effects.csv','main-effect-bootstrap.csv','selector-training.json','holdout-policy.csv','holdout-summary.json']
with tempfile.TemporaryDirectory(prefix='rendering-main-replay-') as tmp:
 base=Path(tmp)
 for path in ['analysis/main.py','config/main-plan.json','model/main-policy.json']:
  target=base/path;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/path,target)
 seen=set()
 with tarfile.open(ROOT/'reproducibility/main-raw.tar.gz','r:gz') as archive:
  for member in archive.getmembers():
   if not member.isfile() or member.name not in EXPECTED or member.name in seen or '..' in Path(member.name).parts:raise SystemExit(f'bad archive member {member.name}')
   data=archive.extractfile(member).read();entry=EXPECTED[member.name]
   if len(data)!=entry['bytes'] or hashlib.sha256(data).hexdigest()!=entry['sha256']:raise SystemExit(f'checksum mismatch {member.name}')
   target=base/member.name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data);seen.add(member.name)
 if seen!=set(EXPECTED):raise SystemExit('missing archive members')
 print(f'Verified {len(seen)} main raw files')
 result=subprocess.run(['python3','analysis/main.py'],cwd=base,capture_output=True,text=True)
 if result.returncode:raise SystemExit(result.stdout+result.stderr)
 for name in DERIVED:
  expected=hashlib.sha256((ROOT/'data/main/derived'/name).read_bytes()).hexdigest()
  actual=hashlib.sha256((base/'data/main/derived'/name).read_bytes()).hexdigest()
  if actual!=expected:raise SystemExit(f'derived mismatch {name}')
  print(f'MATCH {name} {actual}')
print('Main study replay matched all released derived outputs')
