#!/usr/bin/env python3
"""Audit raw pilot visits and derive descriptive tables without changing raw data."""

import csv
import hashlib
import json
import random
import statistics
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
DERIVED = ROOT / "data" / "derived"
PLAN = json.loads((ROOT / "config" / "pilot-plan.json").read_text())
PLAN_ROWS = PLAN["rows"]
PLAN_HASH = PLAN["plan_sha256"]
assert hashlib.sha256(json.dumps(PLAN_ROWS, separators=(",", ":")).encode()).hexdigest() == PLAN_HASH
assert len(PLAN_ROWS) == 216

records = []
for path in RAW.glob("*.json"):
    record = json.loads(path.read_text())
    if record.get("plan_hash") == PLAN_HASH:
        records.append((path, record))
indices = [record["plan_index"] for _, record in records]
duplicate_indices = sorted(index for index, count in Counter(indices).items() if count > 1)
missing_indices = sorted(set(range(216)) - set(indices))
errors = []
if duplicate_indices:
    errors.append(f"duplicate plan indices: {duplicate_indices}")
if missing_indices:
    errors.append(f"missing plan indices: {missing_indices}")

commits = set()
browsers = set()
versions = set()
durations = []
for path, record in records:
    index = record["plan_index"]
    expected = PLAN_ROWS[index]
    for field, key in [("framework", "framework"), ("mode", "mode"), ("workload", "workload"), ("network_profile", "network"), ("cpu_slowdown", "cpu"), ("block_id", "block_id"), ("scenario_group", "scenario_group")]:
        if record[field] != expected[key]:
            errors.append(f"{path.name}: {field} mismatch")
    if record["config_sha256"] != PLAN["config_sha256"]:
        errors.append(f"{path.name}: config hash mismatch")
    if record["run_id"] != path.stem:
        errors.append(f"{path.name}: run ID mismatch")
    if record["git_dirty"]:
        errors.append(f"{path.name}: dirty Git state")
    if record["validity"] != "valid" or record["document_status"] != 200 or record["failure"]:
        errors.append(f"{path.name}: invalid trial")
    for metric in ["lcp_ms", "fcp_ms", "document_ttfb_ms"]:
        value = record["metrics"].get(metric)
        if not isinstance(value, (int, float)) or value <= 0:
            errors.append(f"{path.name}: missing/invalid {metric}")
    if record["encoded_transfer_bytes"] <= 0:
        errors.append(f"{path.name}: invalid transfer bytes")
    if record["metrics"].get("data_version") != "1":
        errors.append(f"{path.name}: unexpected data version")
    trace = ROOT / record["trace_path"]
    if not trace.is_file() or trace.stat().st_size == 0:
        errors.append(f"{path.name}: missing/empty trace")
    commits.add(record["git_commit"])
    browsers.add(record["browser_version"])
    versions.add(record["api_fixture_sha256"])
    durations.append((datetime.fromisoformat(record["finished_at"].replace("Z", "+00:00")) - datetime.fromisoformat(record["started_at"].replace("Z", "+00:00"))).total_seconds())
if len(commits) != 1:
    errors.append(f"multiple commits: {commits}")
if len(browsers) != 1:
    errors.append(f"multiple browsers: {browsers}")
if len(versions) != 1:
    errors.append(f"multiple fixture hashes: {versions}")

progress = [json.loads(line) for line in (RAW / "pilot-progress.jsonl").read_text().splitlines() if line]
if len(progress) != 216 or any(entry["exit_code"] != 0 for entry in progress):
    errors.append("progress log is incomplete or has failures")

quality = {
    "kind": "exploratory_pilot_data_quality",
    "plan_sha256": PLAN_HASH,
    "planned": len(PLAN_ROWS),
    "found_plan_rows": len(records),
    "valid": sum(record["validity"] == "valid" for _, record in records),
    "missing_indices": missing_indices,
    "duplicate_indices": duplicate_indices,
    "errors": errors,
    "git_commits": sorted(commits),
    "browser_versions": sorted(browsers),
    "api_fixture_sha256": sorted(versions),
    "total_trial_duration_seconds": round(sum(durations), 2),
    "median_trial_duration_seconds": round(statistics.median(durations), 2),
    "raw_observations_excluded": len(list(RAW.glob("*.json"))) - len(records),
    "exclusion_reason": "one pre-plan smoke observation and one focused freshness/interaction record; neither is part of the frozen 216-visit navigation plan",
}
DERIVED.mkdir(parents=True, exist_ok=True)
(DERIVED / "data-quality.json").write_text(json.dumps(quality, indent=2) + "\n")
print(json.dumps({key: quality[key] for key in ["planned", "found_plan_rows", "valid", "missing_indices", "duplicate_indices", "errors", "total_trial_duration_seconds", "median_trial_duration_seconds"]}))
if errors:
    raise SystemExit("Raw data failed preregistered audit")

groups = defaultdict(list)
blocks = defaultdict(dict)
for _, record in records:
    key = (record["framework"], record["mode"], record["workload"], record["network_profile"], record["cpu_slowdown"])
    groups[key].append(record)
    block_key = (record["framework"], record["workload"], record["network_profile"], record["cpu_slowdown"], record["block_id"])
    blocks[block_key][record["mode"]] = record

summary_path = DERIVED / "navigation-summary.csv"
with summary_path.open("w", newline="") as stream:
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["framework", "mode", "workload", "network", "cpu_target", "n", "lcp_median_ms", "lcp_min_ms", "lcp_max_ms", "fcp_median_ms", "ttfb_median_ms", "transfer_median_bytes", "cls_median"])
    for key, items in sorted(groups.items()):
        assert len(items) == 3, (key, len(items))
        get = lambda field: [record["metrics"][field] for record in items]
        lcp = get("lcp_ms")
        writer.writerow([*key, len(items), round(statistics.median(lcp), 2), round(min(lcp), 2), round(max(lcp), 2), round(statistics.median(get("fcp_ms")), 2), round(statistics.median(get("document_ttfb_ms")), 2), round(statistics.median(record["encoded_transfer_bytes"] for record in items), 2), round(statistics.median(get("cls")), 4)])

pair_path = DERIVED / "navigation-pairs.csv"
with pair_path.open("w", newline="") as stream:
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["framework", "workload", "network", "cpu_target", "block_id", "csr_lcp_ms", "ssr_lcp_ms", "ssg_lcp_ms", "ssr_minus_csr_ms", "ssg_minus_csr_ms"])
    for key, modes in sorted(blocks.items()):
        assert set(modes) == {"csr", "ssr", "ssg"}, key
        values = {mode: modes[mode]["metrics"]["lcp_ms"] for mode in modes}
        writer.writerow([*key, values["csr"], values["ssr"], values["ssg"], round(values["ssr"] - values["csr"], 2), round(values["ssg"] - values["csr"], 2)])
print(f"Wrote {summary_path.relative_to(ROOT)} ({len(groups)} cells) and {pair_path.relative_to(ROOT)} ({len(blocks)} blocks)")

# Descriptive percentile intervals for the median paired LCP difference.
# CPU targets are treated as fixed strata; three repetitions are resampled within each.
bootstrap_path = DERIVED / "paired-lcp-bootstrap.csv"
paired_groups = defaultdict(lambda: defaultdict(list))
for key, modes in blocks.items():
    framework, workload, network, cpu, _ = key
    for comparison in ["ssr", "ssg"]:
        difference = modes[comparison]["metrics"]["lcp_ms"] - modes["csr"]["metrics"]["lcp_ms"]
        paired_groups[(framework, workload, network, comparison)][cpu].append(difference)
rng = random.Random(20261223)
with bootstrap_path.open("w", newline="") as stream:
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["framework", "workload", "network", "comparison_minus_csr", "n_paired_blocks", "median_difference_ms", "bootstrap_2_5_ms", "bootstrap_97_5_ms", "resamples", "interpretation"])
    for key, cpu_strata in sorted(paired_groups.items()):
        assert set(cpu_strata) == {1, 6} and all(len(values) == 3 for values in cpu_strata.values())
        observed = cpu_strata[1] + cpu_strata[6]
        bootstraps = []
        for _ in range(5000):
            sampled = [rng.choice(cpu_strata[cpu]) for cpu in [1, 6] for _ in range(3)]
            bootstraps.append(statistics.median(sampled))
        bootstraps.sort()
        writer.writerow([*key, len(observed), round(statistics.median(observed), 2), round(bootstraps[124], 2), round(bootstraps[4874], 2), 5000, "exploratory_fixed_scenarios_not_population_CI"])
print(f"Wrote {bootstrap_path.relative_to(ROOT)} ({len(paired_groups)} exploratory intervals)")
