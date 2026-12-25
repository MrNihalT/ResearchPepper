"""Verify and derive every post-main supplementary study in a clean temporary tree."""
import hashlib
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUDIES = [
    ("lighthouse", "lighthouse-supplement-raw.tar.gz", "c12d32b998ab523307dc8d08420b58bef197b9f842accad9fd9ff085d6dbc733", "lighthouse_supplement.py", "lighthouse", ["cells.csv", "audit.json"]),
    ("load", "load-supplement-raw.tar.gz", "17dc3aa2ba55abb7cab0c35145f1c8d1ca10dd4dadf3c8d4364e00734a10855e", "load_supplement.py", "load", ["cells.csv", "audit.json"]),
    ("interaction", "interaction-v2-raw.tar.gz", "4fea42afe50207761cd70a1e574929be7b51155bb71cd185b33cfe33238aa9cd", "interaction_supplement.py", "interaction/v2", ["cells.csv", "audit.json"]),
    ("realdata", "realdata-supplement-raw.tar.gz", "81419ab181414a6c59a4a589912febf2369d1117d6613e971f1e526acd171a48", "realdata_supplement.py", "realdata", ["cells.csv", "comparison.csv", "audit.json"]),
    ("backend", "backend-delay-supplement-raw.tar.gz", "c2e14935d548aa0ea8bf0321f23411afc7d21260fd7ae1f420e5323c20039fe2", "backend_delay_supplement.py", "backend", ["cells.csv", "deltas.csv", "audit.json"]),
]
CONFIGS = ["lighthouse-supplement.json", "load-supplement.json", "interaction-supplement.json", "realdata-supplement.json", "backend-delay-supplement.json"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    with tempfile.TemporaryDirectory(prefix="research-supplement-replay-") as temp:
        temp = Path(temp)
        for config in CONFIGS:
            target = temp / "config" / config
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / "config" / config, target)
        target = temp / "data/main/derived/main-summary.csv"
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / "data/main/derived/main-summary.csv", target)
        for name, archive_name, expected_hash, script_name, subdir, outputs in STUDIES:
            archive = ROOT / "reproducibility" / archive_name
            assert sha(archive) == expected_hash, f"{name}: archive hash mismatch"
            raw_parent = temp / "data/supplement" / subdir
            raw_parent.mkdir(parents=True, exist_ok=True)
            with tarfile.open(archive, "r:gz") as tar:
                members = [member for member in tar.getmembers() if not member.name.startswith("._") and "/._" not in member.name]
                for member in members:
                    resolved = (raw_parent / member.name).resolve()
                    assert resolved.is_relative_to(raw_parent.resolve()) and member.name.startswith("raw"), member.name
                tar.extractall(raw_parent, members=members, filter="data")
            script = temp / "analysis" / script_name
            script.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / "analysis" / script_name, script)
            result = subprocess.run([sys.executable, "-B", str(script)], cwd=temp, capture_output=True, text=True)
            assert result.returncode == 0, f"{name}: {result.stdout}\n{result.stderr}"
            for output in outputs:
                generated = raw_parent / "derived" / output
                committed = ROOT / "data/supplement" / subdir / "derived" / output
                assert sha(generated) == sha(committed), f"{name}: derived {output} mismatch"
            print(f"{name}: archive SHA-256 verified; {len(outputs)} derived outputs match; {result.stdout.strip()}")


if __name__ == "__main__":
    main()
