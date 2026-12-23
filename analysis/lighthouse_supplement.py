"""Audit and summarize the post-main Lighthouse navigation study."""
import csv
import hashlib
import json
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/supplement/lighthouse/raw"
OUT = ROOT / "data/supplement/lighthouse/derived"
CONFIG = ROOT / "config/lighthouse-supplement.json"
FIELDS = ("lcp_ms", "fcp_ms", "tbt_ms", "cls", "speed_index_ms")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    config = json.loads(CONFIG.read_text())
    config_hash = sha(CONFIG)
    expected = {f"{framework}-{mode}-{workload}-r{repeat}"
                for repeat in range(1, config["repeats"] + 1)
                for framework in config["frameworks"]
                for mode in config["modes"]
                for workload in config["workloads"]}
    files = list(RAW.glob("*.meta.json"))
    ids = {p.name.removesuffix(".meta.json") for p in files}
    assert ids == expected, f"missing={expected - ids}, extra={ids - expected}"
    groups = defaultdict(list)
    errors = []
    version_set = set()
    chrome_set = set()
    report_hashes = {}
    for id in sorted(ids):
        meta_path = RAW / f"{id}.meta.json"
        report_path = RAW / f"{id}.json"
        meta = json.loads(meta_path.read_text())
        report = json.loads(report_path.read_text())
        report_hashes[id] = {"meta_sha256": sha(meta_path), "report_sha256": sha(report_path)}
        if meta["config_sha256"] != config_hash or meta["exit_code"] != 0 or meta["error"] or report.get("runtimeError"):
            errors.append(id)
        version_set.add(report["lighthouseVersion"])
        chrome_set.add(report["environment"]["hostUserAgent"])
        assert report["configSettings"]["throttlingMethod"] == config["method"]
        assert report["configSettings"]["screenEmulation"]["width"] == config["screen"]["width"]
        for field, audit in (("lcp_ms", "largest-contentful-paint"), ("fcp_ms", "first-contentful-paint"), ("tbt_ms", "total-blocking-time"), ("cls", "cumulative-layout-shift"), ("speed_index_ms", "speed-index")):
            assert meta["metrics"][field] == report["audits"][audit]["numericValue"]
        if meta["mode"] == "isr" and (len(meta["prewarm"]) != config["isr_prewarm_reads"] or any(p["status"] != 200 or p["version"] != "1" for p in meta["prewarm"])):
            errors.append(f"{id}:bad-prewarm")
        groups[(meta["framework"], meta["mode"], meta["workload"])].append(meta["metrics"])
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "cells.csv").open("w", newline="") as handle:
        fields = ["framework", "mode", "workload", "n"] + [f"{field}_median" for field in FIELDS] + ["lcp_min_ms", "lcp_max_ms"]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for (framework, mode, workload), metrics in sorted(groups.items()):
            row = {"framework": framework, "mode": mode, "workload": workload, "n": len(metrics)}
            for field in FIELDS:
                row[f"{field}_median"] = round(statistics.median(m[field] for m in metrics), 3)
            row["lcp_min_ms"] = round(min(m["lcp_ms"] for m in metrics), 3)
            row["lcp_max_ms"] = round(max(m["lcp_ms"] for m in metrics), 3)
            writer.writerow(row)
    audit = {"kind": "supplementary_lighthouse_navigation", "expected_runs": len(expected), "found_runs": len(ids), "invalid_runs": errors, "config_sha256": config_hash, "lighthouse_versions": sorted(version_set), "chrome_user_agents": sorted(chrome_set), "report_hashes": report_hashes, "limitations": "Lighthouse simulated mobile profile and three repeats per cell differ from the original CDP main design; do not pool or generalize."}
    (OUT / "audit.json").write_text(json.dumps(audit, indent=2) + "\n")
    print(f"{len(ids)} reports, {len(groups)} cells, {len(errors)} errors")
    assert not errors


if __name__ == "__main__":
    main()
