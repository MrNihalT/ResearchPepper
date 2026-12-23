"""Derive measured-window k6 HTTP and resource summaries from preserved raw events."""
import csv
import hashlib
import json
import math
import statistics
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/supplement/load/raw"
OUT = ROOT / "data/supplement/load/derived"
CONFIG = ROOT / "config/load-supplement.json"


def percentile(values, pct):
    ordered = sorted(values)
    index = (len(ordered) - 1) * pct / 100
    low, high = math.floor(index), math.ceil(index)
    return ordered[low] + (ordered[high] - ordered[low]) * (index - low)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    config = json.loads(CONFIG.read_text())
    config_hash = sha(CONFIG)
    expected = {f"{framework}-{mode}-{vus}vu-r{repeat}"
                for repeat in range(1, config["repeats"] + 1)
                for framework in config["frameworks"]
                for mode in config["modes"]
                for vus in config["virtual_users"]}
    found = {p.name.removesuffix(".meta.json") for p in RAW.glob("*.meta.json")}
    assert found == expected, f"missing {expected-found}, extra {found-expected}"
    rows, failures, hashes = [], [], {}
    for id in sorted(found):
        meta_file = RAW / f"{id}.meta.json"
        events_file = RAW / f"{id}.k6.json"
        meta = json.loads(meta_file.read_text())
        hashes[id] = {"meta_sha256": sha(meta_file), "events_sha256": sha(events_file)}
        if meta["exit_code"] != 0 or meta["config_sha256"] != config_hash or len(meta["samples"]) != 35:
            failures.append(f"{id}:metadata")
        if meta["mode"] == "isr" and any(p["status"] != 200 or p["version"] != "1" for p in meta["prewarm"]):
            failures.append(f"{id}:cache-prewarm")
        start = datetime.fromisoformat(meta["started_at"].replace("Z", "+00:00")) + timedelta(seconds=config["warmup_seconds"])
        end = start + timedelta(seconds=config["measurement_seconds"])
        durations, failed, request_count = [], 0, 0
        statuses, workload_counts = Counter(), Counter()
        with events_file.open() as handle:
            for line in handle:
                event = json.loads(line)
                if event.get("type") != "Point" or event.get("metric") not in {"http_req_duration", "http_req_failed", "http_reqs"}:
                    continue
                data = event["data"]
                timestamp = datetime.fromisoformat(data["time"])
                if not start <= timestamp < end:
                    continue
                metric = event["metric"]
                if metric == "http_req_duration":
                    durations.append(float(data["value"]))
                elif metric == "http_req_failed":
                    failed += int(data["value"])
                else:
                    request_count += 1
                    statuses[data.get("tags", {}).get("status", "unknown")] += 1
                    workload_counts[data.get("tags", {}).get("workload", "unknown")] += 1
        if len(durations) != request_count or request_count == 0:
            failures.append(f"{id}:event-count")
        if failed or any(status != "200" for status in statuses):
            failures.append(f"{id}:http-failure")
        resource = [s for s in meta["samples"] if start <= datetime.fromisoformat(s["at"].replace("Z", "+00:00")) < end]
        server_cpu, generator_cpu, server_rss_mib, generator_rss_mib = [], [], [], []
        for sample in resource:
            by_pid = {p["pid"]: p for p in sample.get("processes", [])}
            if meta["server_pid"] in by_pid:
                p = by_pid[meta["server_pid"]]
                server_cpu.append(p["cpu_percent"])
                server_rss_mib.append(p["rss_kib"] / 1024)
            if meta["generator_pid"] in by_pid:
                p = by_pid[meta["generator_pid"]]
                generator_cpu.append(p["cpu_percent"])
                generator_rss_mib.append(p["rss_kib"] / 1024)
        if len(server_cpu) < 25 or len(generator_cpu) < 25:
            failures.append(f"{id}:resource-samples")
        rows.append({
            "framework": meta["framework"], "mode": meta["mode"], "vus": meta["vus"], "repeat": meta["repeat"],
            "requests": request_count, "requests_per_second": round(request_count / config["measurement_seconds"], 3),
            "http_failures": failed, "non_200": request_count-statuses["200"],
            "http_duration_p50_ms": round(percentile(durations, 50), 3),
            "http_duration_p95_ms": round(percentile(durations, 95), 3),
            "http_duration_p99_ms": round(percentile(durations, 99), 3),
            "server_cpu_sample_median_percent": round(statistics.median(server_cpu), 3),
            "server_cpu_sample_max_percent": round(max(server_cpu), 3),
            "server_rss_sample_median_mib": round(statistics.median(server_rss_mib), 3),
            "generator_cpu_sample_median_percent": round(statistics.median(generator_cpu), 3),
            "generator_cpu_sample_max_percent": round(max(generator_cpu), 3),
            "generator_rss_sample_median_mib": round(statistics.median(generator_rss_mib), 3),
            "resource_samples": len(resource), "workload_counts": json.dumps(dict(sorted(workload_counts.items())), sort_keys=True),
            "statuses": json.dumps(dict(sorted(statuses.items())), sort_keys=True)
        })
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "cells.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    audit = {"kind": "supplementary_k6_http_load", "expected_runs": len(expected), "found_runs": len(found), "failures": failures, "config_sha256": config_hash, "file_hashes": hashes, "limitations": "One 30-second measured window per cell; k6 and servers on one host. ps CPU percent is a sampled process statistic, not CPU time per request. k6 v2.4.0 warned that gracefulStop is unknown; the fixed 35-second run and window filter still applied."}
    (OUT / "audit.json").write_text(json.dumps(audit, indent=2) + "\n")
    print(f"{len(rows)} cells, {sum(r['requests'] for r in rows)} measured-window requests, {len(failures)} audit failures")
    assert not failures


if __name__ == "__main__":
    main()
