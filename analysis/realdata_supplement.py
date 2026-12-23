"""Audit the UCI product-data sensitivity run and compare matched local cells descriptively."""
import csv
import hashlib
import json
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/supplement/realdata/raw"
OUT = ROOT / "data/supplement/realdata/derived"
CONFIG = ROOT / "config/realdata-supplement.json"
MAIN = ROOT / "data/main/derived/main-summary.csv"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    config = json.loads(CONFIG.read_text())
    config_hash = sha(CONFIG)
    expected = {f"{framework}-{mode}-{workload}-{network}-r{repeat}"
                for framework in config["frameworks"]
                for mode in config["modes"]
                for workload in config["workloads"]
                for network in config["networks"]
                for repeat in range(1, config["repeats"] + 1)}
    found = {p.stem for p in RAW.glob("*.json")}
    assert found == expected, f"missing {expected-found}, extra {found-expected}"
    errors, hashes, groups, commits, browsers = [], {}, defaultdict(list), set(), set()
    for id in sorted(found):
        file, trace = RAW / f"{id}.json", RAW / f"{id}.zip"
        record = json.loads(file.read_text())
        hashes[id] = {"record_sha256": sha(file), "trace_sha256": sha(trace)}
        commits.add(record["git_commit"])
        browsers.add(record["browser_version"])
        m = record.get("metrics")
        if record["config_sha256"] != config_hash or record["fixture_sha256"] != config["fixture_sha256"] or record["document_status"] != 200 or record["error"] or m is None or not trace.stat().st_size:
            errors.append(id)
            continue
        if m["data_version"] != "1" or m["card_count"] != 12 or m["first_product_name"] != record["first_product"] or not m["first_product_price"].startswith("£"):
            errors.append(f"{id}:content")
        if record["mode"] == "isr" and (len(record["prewarm"]) != config["isr_prewarm_reads"] or any(p["status"] != 200 or p["version"] != "1" for p in record["prewarm"])):
            errors.append(f"{id}:prewarm")
        groups[(record["framework"], record["mode"], record["workload"], record["network"])].append(record)
    OUT.mkdir(parents=True, exist_ok=True)
    cells = []
    for (framework, mode, workload, network), records in sorted(groups.items()):
        cells.append({"framework": framework, "mode": mode, "workload": workload, "network": network, "cpu_target": 1, "n": len(records), "lcp_median_ms": round(statistics.median(r["metrics"]["lcp_ms"] for r in records), 3), "lcp_min_ms": round(min(r["metrics"]["lcp_ms"] for r in records), 3), "lcp_max_ms": round(max(r["metrics"]["lcp_ms"] for r in records), 3), "fcp_median_ms": round(statistics.median(r["metrics"]["fcp_ms"] for r in records), 3), "ttfb_median_ms": round(statistics.median(r["metrics"]["document_ttfb_ms"] for r in records), 3), "transfer_median_bytes": round(statistics.median(r["encoded_transfer_bytes"] for r in records), 3), "cls_median": round(statistics.median(r["metrics"]["cls"] for r in records), 5)})
    with (OUT / "cells.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(cells[0]))
        writer.writeheader()
        writer.writerows(cells)
    main_cells = {}
    with MAIN.open() as handle:
        for row in csv.DictReader(handle):
            if row["workload"] in config["workloads"] and row["cpu_target"] == "1":
                main_cells[(row["framework"], row["mode"], row["workload"], row["network"])] = row
    comparisons = []
    for row in cells:
        key = (row["framework"], row["mode"], row["workload"], row["network"])
        main = main_cells[key]
        comparisons.append({"framework": row["framework"], "mode": row["mode"], "workload": row["workload"], "network": row["network"], "real_lcp_median_ms": row["lcp_median_ms"], "synthetic_lcp_median_ms": main["lcp_median_ms"], "real_minus_synthetic_lcp_ms": round(row["lcp_median_ms"] - float(main["lcp_median_ms"]), 3), "real_transfer_median_bytes": row["transfer_median_bytes"], "synthetic_transfer_median_bytes": main["transfer_median_bytes"]})
    with (OUT / "comparison.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(comparisons[0]))
        writer.writeheader()
        writer.writerows(comparisons)
    audit = {"kind": "uci_retail_local_data_sensitivity", "expected_trials": len(expected), "found_trials": len(found), "cells": len(cells), "errors": errors, "config_sha256": config_hash, "fixture_sha256": config["fixture_sha256"], "git_commits": sorted(commits), "browser_versions": sorted(browsers), "file_hashes": hashes, "limitations": "Convenience 48-product historical snapshot, separate app build/code revision and three repetitions per cell. Descriptive comparison with original synthetic run is not a controlled causal dataset effect or external validation."}
    (OUT / "audit.json").write_text(json.dumps(audit, indent=2) + "\n")
    print(f"{len(found)} trials, {len(cells)} cells, {len(errors)} errors")
    assert not errors


if __name__ == "__main__":
    main()
