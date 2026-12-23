#!/usr/bin/env python3
"""Rebuild the pilot LCP figure from the audited derived CSV."""

import csv
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / "tmp" / "matplotlib"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rows = list(csv.DictReader((ROOT / "data" / "derived" / "navigation-summary.csv").open()))
index = {(r["framework"], r["mode"], r["workload"], r["network"], int(r["cpu_target"])): r for r in rows}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.5, "axes.titlesize": 8.5, "axes.labelsize": 7.5, "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7})
fig, axes = plt.subplots(2, 3, figsize=(5.7, 4.6))
colors = {"next": "#1c4b70", "nuxt": "#c05a27"}
labels = {("next", 1): "Next, CPU 1×", ("next", 6): "Next, CPU 6× target", ("nuxt", 1): "Nuxt, CPU 1×", ("nuxt", 6): "Nuxt, CPU 6× target"}
modes = ["csr", "ssr", "ssg"]
for row_index, network in enumerate(["fast", "slow"]):
    for column_index, workload in enumerate(["content", "catalogue", "interactive"]):
        ax = axes[row_index, column_index]
        for framework in ["next", "nuxt"]:
            for cpu in [1, 6]:
                cells = [index[(framework, mode, workload, network, cpu)] for mode in modes]
                medians = [float(cell["lcp_median_ms"]) for cell in cells]
                lower = [median - float(cell["lcp_min_ms"]) for median, cell in zip(medians, cells)]
                upper = [float(cell["lcp_max_ms"]) - median for median, cell in zip(medians, cells)]
                offset = (-0.09 if framework == "next" else 0.09) + (-0.025 if cpu == 1 else 0.025)
                ax.errorbar([i + offset for i in range(3)], medians, yerr=[lower, upper], color=colors[framework], marker="o" if cpu == 1 else "s", linestyle="-" if cpu == 1 else "--", markersize=3.2, linewidth=1.0, capsize=1.5, label=labels[(framework, cpu)])
        ax.set_title(f"{workload.title()} · {network} network")
        ax.set_xticks(range(3), [mode.upper() for mode in modes])
        ax.set_xlim(-0.35, 2.35)
        ax.set_ylim(0, 550 if network == "fast" else 2300)
        ax.grid(axis="y", color="#d8dfe4", linewidth=0.45)
        if column_index == 0:
            ax.set_ylabel("LCP (ms)")
handles, legend_labels = axes[0, 0].get_legend_handles_labels()
fig.subplots_adjust(left=0.10, right=0.99, top=0.87, bottom=0.20, hspace=0.60, wspace=0.32)
fig.legend(handles, legend_labels, loc="lower center", bbox_to_anchor=(0.5, 0.01), ncol=2, frameon=False)
fig.suptitle("Exploratory pilot: median LCP and observed range (n = 3 per point)", y=0.98, fontsize=9.5)
output = ROOT / "figures"
output.mkdir(exist_ok=True)
fig.savefig(output / "lcp-pilot.png", dpi=300, bbox_inches="tight")
fig.savefig(output / "lcp-pilot.pdf", bbox_inches="tight")
print(output / "lcp-pilot.png")
