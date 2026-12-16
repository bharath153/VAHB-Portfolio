#!/usr/bin/env python3
"""Replot the report-derived summary values. No Simulink execution is performed."""

import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
FIGURES = ROOT / "figures"
NAVY, TEAL, ORANGE, PURPLE = "#14283f", "#087f83", "#c05e24", "#6556a3"
COLORS = (TEAL, ORANGE, PURPLE)
MARKERS = ("o", "s", "^")


def read_table(filename, columns, rows):
    with (DATA / filename).open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != columns:
            raise ValueError(f"{filename}: unexpected columns")
        table = [{key: float(value) for key, value in row.items()} for row in reader]
    if len(table) != rows or not all(math.isfinite(v) for row in table for v in row.values()):
        raise ValueError(f"{filename}: invalid values or row count")
    return table


def setup_axes(ax, xlabel, ylabel):
    ax.set_xlabel(xlabel, color=NAVY, labelpad=8)
    ax.set_ylabel(ylabel, color=NAVY, labelpad=8)
    ax.tick_params(colors=NAVY, length=3)
    ax.grid(True, color="#dce4e9", linewidth=0.8, zorder=0)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#aab8c3")


def save_figure(fig, name, plt):
    for extension in ("png", "svg"):
        fig.savefig(FIGURES / f"{name}.{extension}", dpi=190, bbox_inches="tight",
                    facecolor="white", metadata={"Date": None} if extension == "svg" else None)
    plt.close(fig)


def line_chart(plt, rows, xkey, series, xlabel, ylabel, name, log=False):
    fig, ax = plt.subplots(figsize=(8.0, 3.65))
    for index, (key, label) in enumerate(series):
        ax.plot([row[xkey] for row in rows], [row[key] for row in rows],
                label=label, color=COLORS[index], marker=MARKERS[index],
                linewidth=2.1, markersize=6.5, markeredgecolor="white",
                markeredgewidth=0.7, zorder=3)
    setup_axes(ax, xlabel, ylabel)
    if log:
        ax.set_yscale("log")
    ax.set_xticks([row[xkey] for row in rows])
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=len(series),
              frameon=False, fontsize=9, labelcolor=NAVY)
    fig.subplots_adjust(left=0.13, right=0.96, top=0.96, bottom=0.30)
    save_figure(fig, name, plt)


def architecture(plt):
    from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

    fig, ax = plt.subplots(figsize=(9.0, 3.15))
    ax.set_xlim(0, 9)
    ax.set_ylim(0, 3.15)
    ax.axis("off")

    def box(x, y, w, h, title, detail, fill):
        ax.add_patch(FancyBboxPatch((x, y), w, h,
                     boxstyle="round,pad=0.035,rounding_size=0.12",
                     linewidth=1.3, edgecolor="#a6b8c5", facecolor=fill))
        ax.text(x + w / 2, y + h * 0.63, title, ha="center", va="center",
                color=NAVY, fontsize=10, fontweight="bold")
        ax.text(x + w / 2, y + h * 0.27, detail, ha="center", va="center",
                color=NAVY, fontsize=8)

    def arrow(a, b, color=TEAL):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=12,
                                    linewidth=1.5, color=color, shrinkA=0, shrinkB=0))

    y, width, height = 1.94, 1.84, 0.91
    xs = (0.18, 2.45, 4.72, 6.99)
    box(xs[0], y, width, height, "ACC controller", "Simulated logic", "#e7f4f3")
    box(xs[1], y, width, height, "Command path", "Delay / conversion", "#eef2f6")
    box(xs[2], y, width, height, "Vehicle plant", "Longitudinal model", "#e7f4f3")
    box(xs[3], y, width, height, "Signal path", "Sampling / faults", "#eef2f6")
    for left, right in zip(xs, xs[1:]):
        arrow((left + width + 0.04, y + height / 2), (right - 0.06, y + height / 2))
    # Feedback path is explicitly separated from the passive monitoring branch.
    ax.plot([7.91, 7.91, 1.10], [1.90, 1.52, 1.52], color=TEAL, linewidth=1.5)
    arrow((1.10, 1.52), (1.10, 1.90))
    ax.text(4.40, 1.61, "Delivered observations", ha="center", va="bottom",
            fontsize=8, color=TEAL)
    box(6.99, 0.18, width, 0.83, "Passive monitor", "Alarm / age checks", "#fff1e5")
    arrow((7.91, 1.48), (7.91, 1.06), ORANGE)
    ax.text(6.65, 0.61, "No control feedback", ha="right", va="center",
            fontsize=8, color=ORANGE)
    fig.subplots_adjust(left=0.01, right=0.99, bottom=0.01, top=0.99)
    save_figure(fig, "architecture", plt)


def main():
    import matplotlib
    matplotlib.use("Agg")
    matplotlib.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 10, "svg.fonttype": "none",
        "svg.hashsalt": "vahb-portfolio", "axes.labelsize": 10,
    })
    import matplotlib.pyplot as plt

    delay = read_table("e02_delay.csv", ["delay_ms", "input_only_rmse_m",
                       "output_only_rmse_m", "both_paths_rmse_m"], 5)
    quant = read_table("e05_quantization.csv", ["resolution_bits",
                       "input_only_max_gap_diff_m", "output_only_max_gap_diff_m",
                       "coupled_max_gap_diff_m"], 3)
    windows = read_table("e09_windows.csv", ["window_ms", "noise_1_occupancy_pct",
                         "noise_2_occupancy_pct", "input_8bit_occupancy_pct"], 4)
    if any(row[key] <= 0 for row in quant for key in list(row)[1:]):
        raise ValueError("Logarithmic plot requires positive values")
    if any(row[key] < 0 or row[key] > 100 for row in windows for key in list(row)[1:]):
        raise ValueError("Occupancy must be between 0 and 100 percent")
    if any(row["input_only_rmse_m"] != row["output_only_rmse_m"] for row in delay):
        raise ValueError("E02 combined input/output label requires matching values")
    read_table("e10_candidates.csv", ["window_ms", "threshold_mps",
               "healthy_occupancy_pct", "slow_ramp_occupancy_pct",
               "fast_ramp_occupancy_pct"], 4)
    FIGURES.mkdir(exist_ok=True)
    architecture(plt)
    line_chart(plt, delay, "delay_ms",
               [("input_only_rmse_m", "Input or output only"),
                ("both_paths_rmse_m", "Both paths")],
               "Delay on each enabled path (ms)", "Full-run gap RMSE (m)", "e02_delay")
    line_chart(plt, quant, "resolution_bits",
               [("input_only_max_gap_diff_m", "Input only"),
                ("output_only_max_gap_diff_m", "Output only"),
                ("coupled_max_gap_diff_m", "Coupled")],
               "Resolution (bits)", "Maximum gap difference (m, log scale)",
               "e05_quantization", log=True)
    line_chart(plt, windows, "window_ms",
               [("noise_1_occupancy_pct", "Noise level 1"),
                ("noise_2_occupancy_pct", "Noise level 2"),
                ("input_8bit_occupancy_pct", "8-bit input")],
               "Causal window (ms)", "Healthy alarm occupancy (%)", "e09_windows")


if __name__ == "__main__":
    main()
