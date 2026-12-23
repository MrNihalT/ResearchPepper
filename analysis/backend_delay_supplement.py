"""Audit and summarize the Next.js 200 ms backend-delay path extension."""
import csv
import hashlib
import json
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/supplement/backend/raw"
OUT = ROOT / "data/supplement/backend/derived"
CONFIG = ROOT / "config/backend-delay-supplement.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    config = json.loads(CONFIG.read_text())
    config_hash = sha(CONFIG)
    expected = {f"{condition}-{mode}-{workload}-r{repeat}"
                for condition in config["origins"]
                for mode in config["modes"]
                for workload in config["workloads"]
                for repeat in range(1, config["repeats"] + 1)}
    found = {p.stem for p in RAW.glob("*.json")}
    assert found == expected, f"missing {expected-found}, extra {found-expected}"
    errors, groups, hashes, commits, browsers = [], defaultdict(list), {}, set(), set()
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
        if m["data_version"] != "1" or m["first_product_name"] != "Amber Lamp" or m["card_count"] != 12 or record["proxy_direct_ms"] < 180:
            errors.append(f"{id}:content-or-proxy")
        if record["mode"] == "isr" and (len(record["prewarm"]) != config["isr_prewarm_reads"] or any(p["status"] != 200 or p["version"] != "1" for p in record["prewarm"])):
            errors.append(f"{id}:prewarm")
        if record["mode"] == "csr":
            target = config["source_api"] if record["condition"] == "baseline" else config["delayed_api_proxy"]
            if not record["api_requests"] or any(not r["url"].startswith(target) or r["status"] != 200 for r in record["api_requests"]):
                errors.append(f"{id}:api-path")
        groups[(record["condition"], record["mode"], record["workload"])].append(record)
    OUT.mkdir(parents=True, exist_ok=True)
    cells = []
    for (condition, mode, workload), records in sorted(groups.items()):
        cells.append({"condition": condition, "mode": mode, "workload": workload, "n": len(records), "lcp_median_ms": round(statistics.median(r["metrics"]["lcp_ms"] for r in records), 3), "ttfb_median_ms": round(statistics.median(r["metrics"]["document_ttfb_ms"] for r in records), 3), "lcp_min_ms": round(min(r["metrics"]["lcp_ms"] for r in records), 3), "lcp_max_ms": round(max(r["metrics"]["lcp_ms"] for r in records), 3)})
    with (OUT / "cells.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(cells[0])); writer.writeheader(); writer.writerows(cells)
    by_key = {(r["condition"], r["mode"], r["workload"]): r for r in cells}
    deltas = []
    for mode in config["modes"]:
        for workload in config["workloads"]:
            base, delayed = by_key[("baseline", mode, workload)], by_key[("delay200", mode, workload)]
            deltas.append({"mode": mode, "workload": workload, "baseline_lcp_median_ms": base["lcp_median_ms"], "delayed_lcp_median_ms": delayed["lcp_median_ms"], "added_lcp_ms": round(delayed["lcp_median_ms"]-base["lcp_median_ms"], 3), "baseline_ttfb_median_ms": base["ttfb_median_ms"], "delayed_ttfb_median_ms": delayed["ttfb_median_ms"], "added_ttfb_ms": round(delayed["ttfb_median_ms"]-base["ttfb_median_ms"], 3)})
    with (OUT / "deltas.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(deltas[0])); writer.writeheader(); writer.writerows(deltas)
    audit = {"kind": "next_backend_200ms_proxy_browser_supplement", "expected_trials": len(expected), "found_trials": len(found), "cells": len(cells), "errors": errors, "config_sha256": config_hash, "git_commits": sorted(commits), "browser_versions": sorted(browsers), "file_hashes": hashes, "limitations": "Next.js only; two separately built local instances, fast CDP profile, five repeats/cell, loopback delay proxy and warmed ISR cache. TTFB/LCP deltas are observed response effects, not exactly equal to configured proxy delay."}
    (OUT / "audit.json").write_text(json.dumps(audit, indent=2) + "\n")
    print(f"{len(found)} trials, {len(cells)} cells, {len(errors)} errors")
    assert not errors


if __name__ == "__main__":
    main()
