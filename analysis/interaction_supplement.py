"""Audit scripted interaction post-paint opportunity proxy trials."""
import csv
import hashlib
import json
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/supplement/interaction/v2/raw"
OUT = ROOT / "data/supplement/interaction/v2/derived"
CONFIG = ROOT / "config/interaction-supplement.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    config = json.loads(CONFIG.read_text())
    config_hash = sha(CONFIG)
    expected = {f"{framework}-{mode}-{network}-cpu{cpu}-r{repeat}"
                for framework in config["frameworks"]
                for mode in config["modes"]
                for network in config["networks"]
                for cpu in config["cpu_slowdown"]
                for repeat in range(1, config["repeats"] + 1)}
    found = {p.stem for p in RAW.glob("*.json")}
    assert found == expected, f"missing {expected-found}, extra {found-expected}"
    groups = defaultdict(list)
    errors = []
    hashes = {}
    commits = set()
    browsers = set()
    event_entry_trials = 0
    for id in sorted(found):
        file = RAW / f"{id}.json"
        trace = RAW / f"{id}.zip"
        row = json.loads(file.read_text())
        hashes[id] = {"record_sha256": sha(file), "trace_sha256": sha(trace)}
        commits.add(row["git_commit"])
        browsers.add(row["browser_version"])
        result = row.get("result")
        if row["config_sha256"] != config_hash or row["response_status"] != 200 or row["error"] or result is None or not trace.stat().st_size:
            errors.append(id)
            continue
        if result["visible_output"] != "Cart items 1":
            errors.append(f"{id}:output")
        if row["mode"] == "isr" and (len(row["prewarm"]) != config["isr_prewarm_reads"] or any(p["status"] != 200 or p["version"] != "1" for p in row["prewarm"])):
            errors.append(f"{id}:prewarm")
        if result["pointerdown_to_paint_opportunity_ms"] < result["pointerdown_to_update_ms"] or result["pointerdown_to_update_ms"] < 0:
            errors.append(f"{id}:timing")
        if result["event_entries"]:
            event_entry_trials += 1
        groups[(row["framework"], row["mode"], row["network"], row["cpu"])].append(result)
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "cells.csv").open("w", newline="") as handle:
        columns = ["framework", "mode", "network", "cpu_target", "n", "paint_proxy_median_ms", "paint_proxy_min_ms", "paint_proxy_max_ms", "dom_update_median_ms", "event_timing_trials"]
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for (framework, mode, network, cpu), records in sorted(groups.items()):
            paint = [r["pointerdown_to_paint_opportunity_ms"] for r in records]
            dom = [r["pointerdown_to_update_ms"] for r in records]
            writer.writerow({"framework": framework, "mode": mode, "network": network, "cpu_target": cpu, "n": len(records), "paint_proxy_median_ms": round(statistics.median(paint), 3), "paint_proxy_min_ms": round(min(paint), 3), "paint_proxy_max_ms": round(max(paint), 3), "dom_update_median_ms": round(statistics.median(dom), 3), "event_timing_trials": sum(bool(r["event_entries"]) for r in records)})
    audit = {"kind": "scripted_interaction_v2_post_paint_opportunity_proxy", "expected_trials": len(expected), "found_trials": len(found), "cells": len(groups), "errors": errors, "config_sha256": config_hash, "git_commits": sorted(commits), "browser_versions": sorted(browsers), "event_timing_trials": event_entry_trials, "file_hashes": hashes, "limitations": "Double requestAnimationFrame after DOM mutation is a post-paint opportunity proxy, not exact pixel presentation or field INP. One fixed click on a local synthetic interactive page."}
    (OUT / "audit.json").write_text(json.dumps(audit, indent=2) + "\n")
    print(f"{len(found)} trials, {len(groups)} cells, {len(errors)} errors, Event Timing entries in {event_entry_trials} trials")
    assert not errors


if __name__ == "__main__":
    main()
