#!/usr/bin/env python3
"""Build narrow figures that remain legible in the poster's two-column layout."""

import csv
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / "tmp" / "matplotlib"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rows = list(csv.DictReader((ROOT / "data" / "derived" / "navigation-summary.csv").open()))
lookup = {(r["framework"], r["mode"], r["workload"], r["network"], int(r["cpu_target"])): r for r in rows}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7, "axes.titlesize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 6.8})
output = ROOT / "figures"
output.mkdir(exist_ok=True)
for network, ceiling in [("fast", 550), ("slow", 2300)]:
    fig, axes = plt.subplots(3, 1, figsize=(2.65, 4.55), sharex=True)
    for ax, workload in zip(axes, ["content", "catalogue", "interactive"]):
        for framework, color, offset in [("next", "#1c4b70", -0.06), ("nuxt", "#c05a27", 0.06)]:
            for cpu, marker, line in [(1, "o", "-"), (6, "s", "--")]:
                cells = [lookup[(framework, mode, workload, network, cpu)] for mode in ["csr", "ssr", "ssg"]]
                values = [float(cell["lcp_median_ms"]) for cell in cells]
                lower = [value - float(cell["lcp_min_ms"]) for value, cell in zip(values, cells)]
                upper = [float(cell["lcp_max_ms"]) - value for value, cell in zip(values, cells)]
                ax.errorbar([i + offset for i in range(3)], values, yerr=[lower, upper], color=color, marker=marker, linestyle=line, linewidth=0.9, markersize=2.7, capsize=1.1, label=f"{framework.title()} {cpu}× target")
        ax.set_title(workload.title(), loc="left", pad=2)
        ax.set_xlim(-0.25, 2.25)
        ax.set_ylim(0, ceiling)
        ax.grid(axis="y", color="#d8dfe4", linewidth=0.4)
    axes[-1].set_xticks(range(3), ["CSR", "SSR", "SSG"])
    fig.supylabel("LCP (ms)", x=0.01, fontsize=7)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.subplots_adjust(left=0.19, right=0.99, top=0.90, bottom=0.20, hspace=0.32)
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(0.5, 0.015), ncol=2, frameon=False)
    fig.suptitle(f"{network.title()} network · n=3 per point", y=0.99, fontsize=8.5)
    fig.savefig(output / f"lcp-{network}-column.png", dpi=350)
    plt.close(fig)
    print(output / f"lcp-{network}-column.png")
