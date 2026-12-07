"""Generate all 8 publication-quality Matplotlib figures for NatureRoute ACO.

Reads exclusively from ``data/`` and ``results/`` and writes 300-DPI PNG and
vector PDF figures to ``figures/``.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
RESULTS_DIR = ROOT / "results"
DEFAULT_FIGURES_DIR = ROOT / "figures"

# Colorblind-safe Okabe-Ito inspired palette
PALETTE = {
    "blue": "#0072B2",
    "orange": "#D55E00",
    "green": "#009E73",
    "purple": "#CC79A7",
    "amber": "#E69F00",
    "sky": "#56B4E9",
    "grey": "#666666",
    "dark": "#222222",
    "red": "#C0392B",
}

INSTANCE_TITLES = {
    "instance_a": "Instance A (n = 9)",
    "instance_b": "Instance B (n = 28)",
    "instance_c": "Instance C (n = 75)",
    "instance_d": "Instance D (n = 28, 3 Blocked)",
}


def configure_style() -> None:
    """Apply consistent publication-quality Matplotlib styling."""
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.titlesize": 11,
            "axes.titleweight": "bold",
            "axes.labelsize": 10,
            "axes.labelweight": "normal",
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "legend.fontsize": 8.5,
            "figure.titlesize": 13,
            "figure.titleweight": "bold",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.alpha": 0.28,
            "grid.linestyle": "--",
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.15,
        }
    )


def load_json(path: Path) -> Any:
    """Load UTF-8 JSON file."""
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def load_csv(path: Path) -> list[dict[str, str]]:
    """Load UTF-8 CSV file as a list of row dicts."""
    with path.open("r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def save_figure(fig: plt.Figure, out_dir: Path, stem: str) -> list[Path]:
    """Save a figure as both 300-DPI PNG and vector PDF, then close it."""
    out_dir.mkdir(parents=True, exist_ok=True)
    png_path = out_dir / f"{stem}.png"
    pdf_path = out_dir / f"{stem}.pdf"
    fig.savefig(png_path, dpi=300)
    fig.savefig(pdf_path)
    plt.close(fig)
    return [png_path, pdf_path]


def _plot_tour_edges(
    ax: plt.Axes,
    coords: np.ndarray,
    tour: list[int],
    color: str,
    linewidth: float = 1.8,
    alpha: float = 0.9,
    label: str | None = None,
) -> None:
    """Plot a closed Hamiltonian tour on a 2D axes."""
    closed = tour + [tour[0]]
    xs = coords[closed, 0]
    ys = coords[closed, 1]
    ax.plot(
        xs,
        ys,
        color=color,
        linewidth=linewidth,
        alpha=alpha,
        zorder=3,
        label=label,
    )


def plot_01_campus_graph(out_dir: Path) -> list[Path]:
    """Figure 1: Campus graph topology for Instances A, B, and C."""
    instances = ["instance_a", "instance_b", "instance_c"]
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 5.2), constrained_layout=True)

    for ax, inst in zip(axes, instances):
        data = load_json(DATA_DIR / f"{inst}.json")
        coords = np.asarray(data["coordinates"], dtype=float)
        n = len(coords)

        # Draw complete graph edges faintly (thin alpha on large n=75 graph)
        edge_alpha = 0.22 if n <= 10 else (0.08 if n <= 30 else 0.025)
        edge_lw = 0.9 if n <= 10 else (0.55 if n <= 30 else 0.35)
        for i in range(n):
            for j in range(i + 1, n):
                ax.plot(
                    [coords[i, 0], coords[j, 0]],
                    [coords[i, 1], coords[j, 1]],
                    color=PALETTE["grey"],
                    alpha=edge_alpha,
                    linewidth=edge_lw,
                    zorder=1,
                )

        # Waypoints and Depot (Node 0)
        ax.scatter(
            coords[1:, 0],
            coords[1:, 1],
            s=52 if n <= 30 else 28,
            color=PALETTE["blue"],
            edgecolors="white",
            linewidth=0.7,
            zorder=4,
            label="Campus Waypoint (Nodes 1..n-1)",
        )
        ax.scatter(
            [coords[0, 0]],
            [coords[0, 1]],
            s=140 if n <= 30 else 110,
            marker="*",
            color=PALETTE["orange"],
            edgecolors=PALETTE["dark"],
            linewidth=0.7,
            zorder=5,
            label="Depot / Main Gate (Node 0)",
        )

        if n <= 30:
            for idx, (x, y) in enumerate(coords):
                ax.annotate(
                    str(idx),
                    (x, y),
                    textcoords="offset points",
                    xytext=(4, 4),
                    fontsize=7.5 if n <= 10 else 6.5,
                    color=PALETTE["dark"],
                    zorder=6,
                )

        edge_count = n * (n - 1) // 2
        ax.set_title(f"{INSTANCE_TITLES[inst]}\n({n} nodes, {edge_count} undirected edges)")
        ax.set_xlabel("X Coordinate (distance units)")
        ax.set_ylabel("Y Coordinate (distance units)")
        ax.set_xlim(-5, 105)
        ax.set_ylim(-5, 105)
        ax.set_aspect("equal", adjustable="box")

    handles, labels = axes[0].get_legend_handles_labels()
    handles.append(
        Line2D([0], [0], color=PALETTE["grey"], lw=1.0, alpha=0.5, label="Available Road Edge")
    )
    labels.append("Available Road Edge")
    fig.legend(
        handles,
        labels,
        loc="lower center",
        ncol=3,
        frameon=True,
        bbox_to_anchor=(0.5, -0.05),
    )
    fig.suptitle(
        "Campus Routing Graph Topology Across Benchmark Instances\n"
        "Plot Type: 2D Spatial Node-Edge Graph Overlay (Euclidean [0, 100]² Grid)"
    )
    return save_figure(fig, out_dir, "01_campus_graph")


def plot_02_best_routes(out_dir: Path) -> list[Path]:
    """Figure 2: Best tours found across Instances A, B, and C."""
    baselines = load_json(RESULTS_DIR / "baselines_summary.json")
    instances = ["instance_a", "instance_b", "instance_c"]

    fig, axes = plt.subplots(3, 3, figsize=(15.0, 14.5), constrained_layout=True)

    for row_idx, inst in enumerate(instances):
        data = load_json(DATA_DIR / f"{inst}.json")
        coords = np.asarray(data["coordinates"], dtype=float)
        runs = load_json(RESULTS_DIR / f"{inst}_runs.json")

        nn_ms = next(
            r
            for r in baselines
            if r["instance"] == inst and r["algorithm"] == "nearest_neighbour_multistart"
        )
        best_aco = min([r for r in runs if not r["use_2opt"]], key=lambda r: r["length"])
        best_2opt = min([r for r in runs if r["use_2opt"]], key=lambda r: r["length"])

        panels = [
            ("NN Multi-start", nn_ms["tour"], nn_ms["length"], PALETTE["grey"]),
            ("Best Pure ACO", best_aco["tour"], best_aco["length"], PALETTE["blue"]),
            ("Best ACO + 2-opt", best_2opt["tour"], best_2opt["length"], PALETTE["green"]),
        ]

        for col_idx, (solver_name, tour, length, color) in enumerate(panels):
            ax = axes[row_idx, col_idx]
            _plot_tour_edges(ax, coords, tour, color=color, linewidth=1.8, label=f"{solver_name} Tour")
            ax.scatter(
                coords[1:, 0],
                coords[1:, 1],
                s=34 if len(coords) <= 30 else 18,
                color=PALETTE["dark"],
                zorder=4,
                label="Waypoint",
            )
            ax.scatter(
                [coords[0, 0]],
                [coords[0, 1]],
                s=115,
                marker="*",
                color=PALETTE["orange"],
                edgecolors=PALETTE["dark"],
                linewidth=0.6,
                zorder=5,
                label="Depot (Node 0)",
            )
            ax.set_title(f"{INSTANCE_TITLES[inst]} — {solver_name}\nLength = {length:.2f} units")
            ax.set_xlabel("X Coordinate (units)")
            ax.set_ylabel("Y Coordinate (units)")
            ax.set_xlim(-5, 105)
            ax.set_ylim(-5, 105)
            ax.set_aspect("equal", adjustable="box")
            ax.legend(loc="upper right", fontsize=7.5, frameon=True)

    fig.suptitle(
        "Best Hamiltonian Tours Across Instances A, B, and C\n"
        "Plot Type: 2D Closed-Tour Spatial Path Comparison (NN Multi-start vs. ACO vs. ACO+2-opt)"
    )
    return save_figure(fig, out_dir, "02_best_routes")


def plot_03_aco_convergence(out_dir: Path) -> list[Path]:
    """Figure 3: ACO vs ACO+2-opt convergence curves across Instances A-D."""
    conv_rows = load_csv(RESULTS_DIR / "convergence_histories.csv")
    baselines = load_json(RESULTS_DIR / "baselines_summary.json")
    instances = ["instance_a", "instance_b", "instance_c", "instance_d"]

    fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.5), constrained_layout=True)

    for ax, inst in zip(axes.flat, instances):
        for use_2opt, label, color, marker in [
            ("False", "ACO (Mean ± 1 SD)", PALETTE["blue"], "o"),
            ("True", "ACO + 2-opt (Mean ± 1 SD)", PALETTE["green"], "s"),
        ]:
            rows = [
                r
                for r in conv_rows
                if r["instance"] == inst and r["use_2opt"] == use_2opt
            ]
            rows.sort(key=lambda r: int(r["iteration"]))
            iters = np.array([int(r["iteration"]) for r in rows])
            means = np.array([float(r["best_so_far_mean"]) for r in rows])
            stds = np.array([float(r["best_so_far_std"]) for r in rows])

            ax.plot(
                iters,
                means,
                color=color,
                linewidth=2.0,
                marker=marker,
                markersize=3.5,
                markevery=3,
                label=label,
            )
            ax.fill_between(
                iters,
                means - stds,
                means + stds,
                color=color,
                alpha=0.18,
            )

        nn_ms = next(
            r
            for r in baselines
            if r["instance"] == inst and r["algorithm"] == "nearest_neighbour_multistart"
        )
        ax.axhline(
            nn_ms["length"],
            color=PALETTE["orange"],
            linestyle="--",
            linewidth=1.4,
            label=f"NN Multi-start ({nn_ms['length']:.2f})",
        )

        if inst == "instance_a":
            hk = next(
                r for r in baselines if r["instance"] == inst and r["algorithm"] == "held_karp"
            )
            ax.axhline(
                hk["length"],
                color=PALETTE["dark"],
                linestyle=":",
                linewidth=1.6,
                label=f"Held-Karp Optimum ({hk['length']:.2f})",
            )

        ax.set_title(INSTANCE_TITLES[inst])
        ax.set_xlabel("Iteration (1–30, 20 ants/iteration)")
        ax.set_ylabel("Best-so-Far Tour Length (units)")
        ax.set_xlim(1, 30)
        ax.legend(loc="upper right", frameon=True)

    fig.suptitle(
        "ACO vs. ACO+2-opt Convergence Behaviour Across 20 Independent Runs\n"
        "Curve Type: Mean Best-so-Far Line Curves with ±1 Standard Deviation Shaded Bands"
    )
    return save_figure(fig, out_dir, "03_aco_convergence")


def plot_04_runtime_comparison(out_dir: Path) -> list[Path]:
    """Figure 4: Runtime comparison across solvers and instances (log scale)."""
    baselines = load_csv(RESULTS_DIR / "baselines_summary.csv")
    aco_summary = load_csv(RESULTS_DIR / "aco_summary.csv")

    instances = ["instance_a", "instance_b", "instance_c", "instance_d"]
    solvers = [
        ("brute_force", "Brute Force", PALETTE["red"]),
        ("held_karp", "Held-Karp", PALETTE["purple"]),
        ("nearest_neighbour", "Nearest Neighbour (start=0)", PALETTE["sky"]),
        ("nearest_neighbour_multistart", "Nearest Neighbour Multi-start", PALETTE["amber"]),
        ("aco", "ACO (20-run mean)", PALETTE["blue"]),
        ("aco_2opt", "ACO+2-opt (20-run mean)", PALETTE["green"]),
    ]

    lookup: dict[tuple[str, str], float] = {}
    for row in baselines:
        lookup[(row["instance"], row["algorithm"])] = float(row["runtime_seconds"])
    for row in aco_summary:
        key = "aco_2opt" if row["use_2opt"] == "True" else "aco"
        lookup[(row["instance"], key)] = float(row["mean_runtime_seconds"])

    fig, ax = plt.subplots(figsize=(13.5, 6.2), constrained_layout=True)
    x = np.arange(len(instances))
    width = 0.13

    for idx, (solver_key, solver_label, color) in enumerate(solvers):
        offsets = x + (idx - (len(solvers) - 1) / 2) * width
        vals = [lookup.get((inst, solver_key), np.nan) for inst in instances]
        for xi, val in zip(offsets, vals):
            if np.isnan(val):
                continue
            bar = ax.bar(
                xi,
                val,
                width=width * 0.92,
                color=color,
                edgecolor="white",
                linewidth=0.6,
            )
            ax.text(
                bar[0].get_x() + bar[0].get_width() / 2,
                val * 1.18,
                f"{val:.4f}s" if val < 0.01 else f"{val:.2f}s",
                ha="center",
                va="bottom",
                fontsize=7,
                rotation=90,
                color=PALETTE["dark"],
            )

    # Ensure legend contains all solvers cleanly
    handles = [
        plt.Rectangle((0, 0), 1, 1, color=color, label=solver_label)
        for _, solver_label, color in solvers
    ]
    ax.legend(handles=handles, loc="upper left", ncol=2, frameon=True)
    ax.set_yscale("log")
    ax.set_ylim(1e-5, 45.0)
    ax.set_xticks(x)
    ax.set_xticklabels([INSTANCE_TITLES[i] for i in instances])
    ax.set_xlabel("Benchmark Instance")
    ax.set_ylabel("Mean Execution Runtime (seconds, log10 scale)")
    ax.set_title(
        "Solver Runtime Scaling Across Instances A–D\n"
        "Chart Type: Grouped Bar Chart on Logarithmic Y-Axis (Exact Baselines Shown for n = 9 Only)"
    )
    return save_figure(fig, out_dir, "04_runtime_comparison")


def plot_05_tour_length_comparison(out_dir: Path) -> list[Path]:
    """Figure 5: Tour-length comparison across solvers for each instance."""
    baselines = load_csv(RESULTS_DIR / "baselines_summary.csv")
    aco_summary = load_csv(RESULTS_DIR / "aco_summary.csv")
    instances = ["instance_a", "instance_b", "instance_c", "instance_d"]

    fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.2), constrained_layout=True)

    for ax, inst in zip(axes.flat, instances):
        nn0 = next(
            float(r["length"])
            for r in baselines
            if r["instance"] == inst and r["algorithm"] == "nearest_neighbour"
        )
        nn_ms = next(
            float(r["length"])
            for r in baselines
            if r["instance"] == inst and r["algorithm"] == "nearest_neighbour_multistart"
        )
        aco_row = next(
            r for r in aco_summary if r["instance"] == inst and r["use_2opt"] == "False"
        )
        aco2_row = next(
            r for r in aco_summary if r["instance"] == inst and r["use_2opt"] == "True"
        )

        labels = ["NN\n(start=0)", "NN\nMulti-start", "ACO\n(Mean ± SD)", "ACO+2-opt\n(Mean ± SD)"]
        means = [
            nn0,
            nn_ms,
            float(aco_row["mean_length"]),
            float(aco2_row["mean_length"]),
        ]
        stds = [
            0.0,
            0.0,
            float(aco_row["std_length"]),
            float(aco2_row["std_length"]),
        ]
        colors = [PALETTE["sky"], PALETTE["amber"], PALETTE["blue"], PALETTE["green"]]

        if inst == "instance_a":
            hk = next(
                float(r["length"])
                for r in baselines
                if r["instance"] == inst and r["algorithm"] == "held_karp"
            )
            labels.insert(0, "Held-Karp\n(Exact)")
            means.insert(0, hk)
            stds.insert(0, 0.0)
            colors.insert(0, PALETTE["purple"])

        x = np.arange(len(labels))
        bars = ax.bar(
            x,
            means,
            yerr=stds,
            capsize=4,
            color=colors,
            edgecolor="white",
            linewidth=0.8,
            error_kw={"ecolor": PALETTE["dark"], "elinewidth": 1.2},
        )

        y_min = min(means) * 0.90
        y_max = max(m + s for m, s in zip(means, stds)) * 1.07
        ax.set_ylim(y_min, y_max)

        for bar, mean_val, std_val in zip(bars, means, stds):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                mean_val + std_val + (y_max - y_min) * 0.015,
                f"{mean_val:.2f}",
                ha="center",
                va="bottom",
                fontsize=8.5,
                fontweight="bold",
                color=PALETTE["dark"],
            )

        ax.set_title(INSTANCE_TITLES[inst])
        ax.set_xticks(x)
        ax.set_xticklabels(labels)
        ax.set_xlabel("Solver / Heuristic")
        ax.set_ylabel("Tour Length (distance units)")

    fig.suptitle(
        "Tour-Length Comparison Across Baselines, ACO, and ACO+2-opt\n"
        "Chart Type: Grouped Bar Chart with ±1 Standard Deviation Error Bars (20 Runs for ACO Variants)"
    )
    return save_figure(fig, out_dir, "05_tour_length_comparison")


def plot_06_repeated_run_boxplots(out_dir: Path) -> list[Path]:
    """Figure 6: Repeated-run boxplots (20 independent runs per mode)."""
    baselines = load_csv(RESULTS_DIR / "baselines_summary.csv")
    instances = ["instance_a", "instance_b", "instance_c", "instance_d"]

    fig, axes = plt.subplots(2, 2, figsize=(13.0, 9.2), constrained_layout=True)
    rng = np.random.default_rng(4014)

    for ax, inst in zip(axes.flat, instances):
        runs = load_csv(RESULTS_DIR / f"{inst}_runs.csv")
        aco_lens = [float(r["length"]) for r in runs if r["use_2opt"] == "False"]
        aco2_lens = [float(r["length"]) for r in runs if r["use_2opt"] == "True"]

        bp = ax.boxplot(
            [aco_lens, aco2_lens],
            tick_labels=["ACO\n(use_2opt=False)", "ACO+2-opt\n(use_2opt=True)"],
            patch_artist=True,
            widths=0.45,
            medianprops={"color": PALETTE["dark"], "linewidth": 2.0},
            whiskerprops={"color": PALETTE["dark"], "linewidth": 1.2},
            capprops={"color": PALETTE["dark"], "linewidth": 1.2},
        )
        for patch, color in zip(bp["boxes"], [PALETTE["blue"], PALETTE["green"]]):
            patch.set_facecolor(color)
            patch.set_alpha(0.45)

        for pos, vals, color in [
            (1, aco_lens, PALETTE["blue"]),
            (2, aco2_lens, PALETTE["green"]),
        ]:
            jitter = rng.normal(0.0, 0.04, size=len(vals))
            ax.scatter(
                np.full(len(vals), pos) + jitter,
                vals,
                color=color,
                s=22,
                alpha=0.85,
                edgecolors="white",
                linewidth=0.4,
                zorder=4,
            )

        nn_ms = next(
            float(r["length"])
            for r in baselines
            if r["instance"] == inst and r["algorithm"] == "nearest_neighbour_multistart"
        )
        ax.axhline(
            nn_ms,
            color=PALETTE["orange"],
            linestyle="--",
            linewidth=1.4,
            label=f"NN Multi-start ({nn_ms:.2f})",
        )

        if inst == "instance_a":
            hk = next(
                float(r["length"])
                for r in baselines
                if r["instance"] == inst and r["algorithm"] == "held_karp"
            )
            ax.axhline(
                hk,
                color=PALETTE["purple"],
                linestyle=":",
                linewidth=1.6,
                label=f"Held-Karp Optimum ({hk:.2f})",
            )

        ax.set_title(f"{INSTANCE_TITLES[inst]} (R = 20 runs)")
        ax.set_xlabel("Solver Configuration")
        ax.set_ylabel("Final Tour Length (distance units)")
        ax.legend(loc="upper right", frameon=True)

    fig.suptitle(
        "Repeated-Run Tour-Length Distributions (Seeds 4014–4033)\n"
        "Plot Type: Box-and-Whisker Plots (IQR, Median, Min/Max) with Overlaid Individual Run Points"
    )
    return save_figure(fig, out_dir, "06_repeated_run_boxplots")


def plot_07_parameter_sensitivity(out_dir: Path) -> list[Path]:
    """Figure 7: One-factor-at-a-time parameter sensitivity on Instance B."""
    rows = load_csv(RESULTS_DIR / "sensitivity_summary.csv")
    params = [
        ("alpha", "Pheromone Weight (alpha)", 1.0),
        ("beta", "Heuristic Visibility Weight (beta)", 2.0),
        ("rho", "Evaporation Rate (rho)", 0.5),
        ("num_ants", "Colony Size (num_ants, ants)", 20.0),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(13.2, 9.0), constrained_layout=True)

    for ax, (param, xlabel, default_val) in zip(axes.flat, params):
        sub = [r for r in rows if r["parameter"] == param]
        sub.sort(key=lambda r: float(r["value"]))
        xs = np.array([float(r["value"]) for r in sub])
        means = np.array([float(r["mean_length"]) for r in sub])
        stds = np.array([float(r["std_length"]) for r in sub])
        bests = np.array([float(r["best_length"]) for r in sub])

        ax.errorbar(
            xs,
            means,
            yerr=stds,
            color=PALETTE["blue"],
            marker="o",
            linewidth=2.0,
            capsize=4,
            label="Mean ± 1 SD (10 runs)",
        )
        ax.plot(
            xs,
            bests,
            color=PALETTE["green"],
            linestyle="--",
            marker="D",
            markersize=5,
            linewidth=1.5,
            label="Best of 10 runs",
        )
        ax.axvline(
            default_val,
            color=PALETTE["orange"],
            linestyle=":",
            linewidth=1.6,
            label=f"Baseline Default ({default_val:g})",
        )

        ax.set_title(f"Sensitivity to {param}")
        ax.set_xlabel(xlabel)
        ax.set_ylabel("Tour Length (distance units)")
        ax.set_xticks(xs)
        ax.legend(loc="upper right", frameon=True)

    fig.suptitle(
        "ACO Parameter Sensitivity Analysis on Instance B (n = 28, use_2opt=False, 10 Runs/Level)\n"
        "Curve Type: One-Factor-at-a-Time (OFAT) Line Plots with ±1 SD Error Bars & Best-Run Curve"
    )
    return save_figure(fig, out_dir, "07_parameter_sensitivity")


def plot_08_instance_d_blocked_roads(out_dir: Path) -> list[Path]:
    """Figure 8: Instance D blocked-road adaptation vs unblocked Instance B."""
    data_b = load_json(DATA_DIR / "instance_b.json")
    data_d = load_json(DATA_DIR / "instance_d.json")
    runs_b = load_json(RESULTS_DIR / "instance_b_runs.json")
    runs_d = load_json(RESULTS_DIR / "instance_d_runs.json")

    coords = np.asarray(data_b["coordinates"], dtype=float)
    blocked = [tuple(edge) for edge in data_d["blocked_edges"]]
    best_b = min([r for r in runs_b if r["use_2opt"]], key=lambda r: r["length"])
    best_d = min([r for r in runs_d if r["use_2opt"]], key=lambda r: r["length"])

    fig, axes = plt.subplots(1, 2, figsize=(14.5, 6.4), constrained_layout=True)

    # Panel 1: Unblocked Instance B
    ax0 = axes[0]
    _plot_tour_edges(
        ax0,
        coords,
        best_b["tour"],
        color=PALETTE["blue"],
        linewidth=1.8,
        label=f"Instance B Best Tour ({best_b['length']:.2f})",
    )
    for idx, (u, v) in enumerate(blocked):
        ax0.plot(
            [coords[u, 0], coords[v, 0]],
            [coords[u, 1], coords[v, 1]],
            color=PALETTE["amber"],
            linewidth=3.2,
            alpha=0.75,
            zorder=4,
            label="Edges Later Blocked in D" if idx == 0 else None,
        )

    # Panel 2: Blocked Instance D
    ax1 = axes[1]
    _plot_tour_edges(
        ax1,
        coords,
        best_d["tour"],
        color=PALETTE["green"],
        linewidth=1.8,
        label=f"Instance D Adapted Tour ({best_d['length']:.2f})",
    )
    for idx, (u, v) in enumerate(blocked):
        mx = 0.5 * (coords[u, 0] + coords[v, 0])
        my = 0.5 * (coords[u, 1] + coords[v, 1])
        ax1.plot(
            [coords[u, 0], coords[v, 0]],
            [coords[u, 1], coords[v, 1]],
            color=PALETTE["red"],
            linestyle="--",
            linewidth=2.4,
            zorder=5,
            label="Blocked Road Edge (3 edges)" if idx == 0 else None,
        )
        ax1.scatter(
            [mx],
            [my],
            marker="x",
            s=95,
            color=PALETTE["red"],
            linewidth=2.2,
            zorder=6,
        )
        ax1.annotate(
            f"({u},{v})",
            (mx, my),
            textcoords="offset points",
            xytext=(5, 5),
            fontsize=8,
            color=PALETTE["red"],
            fontweight="bold",
        )

    for ax, title_str in [
        (
            ax0,
            f"Instance B (Unblocked): Best ACO+2-opt = {best_b['length']:.2f} units\n"
            "Uses all 3 shortcut edges (1,24), (10,22), (17,24)",
        ),
        (
            ax1,
            f"Instance D (3 Blocked Edges): Best ACO+2-opt = {best_d['length']:.2f} units\n"
            f"Detour Penalty = +{(best_d['length'] - best_b['length']) / best_b['length'] * 100:.2f}% "
            "(100% Valid Tours)",
        ),
    ]:
        ax.scatter(
            coords[1:, 0],
            coords[1:, 1],
            s=40,
            color=PALETTE["dark"],
            zorder=6,
            label="Campus Waypoint",
        )
        ax.scatter(
            [coords[0, 0]],
            [coords[0, 1]],
            s=130,
            marker="*",
            color=PALETTE["orange"],
            edgecolors=PALETTE["dark"],
            linewidth=0.7,
            zorder=7,
            label="Depot (Node 0)",
        )
        for node_id in {u for edge in blocked for u in edge}:
            ax.annotate(
                str(node_id),
                (coords[node_id, 0], coords[node_id, 1]),
                textcoords="offset points",
                xytext=(4, -9),
                fontsize=8,
                color=PALETTE["dark"],
                fontweight="bold",
            )
        ax.set_title(title_str)
        ax.set_xlabel("X Coordinate (distance units)")
        ax.set_ylabel("Y Coordinate (distance units)")
        ax.set_xlim(-5, 105)
        ax.set_ylim(-5, 105)
        ax.set_aspect("equal", adjustable="box")
        ax.legend(loc="upper right", frameon=True, fontsize=8)

    fig.suptitle(
        "Blocked-Road Constraint Adaptation: Instance B vs. Instance D (n = 28)\n"
        "Plot Type: 2D Spatial Route Comparison with Blocked-Edge & Detour Highlighting"
    )
    return save_figure(fig, out_dir, "08_instance_d_blocked_roads")


def generate_all_plots(out_dir: Path) -> list[Path]:
    """Generate all 8 required figures in PNG (300 DPI) and PDF formats."""
    configure_style()
    outputs: list[Path] = []
    outputs.extend(plot_01_campus_graph(out_dir))
    outputs.extend(plot_02_best_routes(out_dir))
    outputs.extend(plot_03_aco_convergence(out_dir))
    outputs.extend(plot_04_runtime_comparison(out_dir))
    outputs.extend(plot_05_tour_length_comparison(out_dir))
    outputs.extend(plot_06_repeated_run_boxplots(out_dir))
    outputs.extend(plot_07_parameter_sensitivity(out_dir))
    outputs.extend(plot_08_instance_d_blocked_roads(out_dir))
    return outputs


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate all 8 NatureRoute ACO publication figures."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_FIGURES_DIR,
        help="Destination directory for PNG and PDF figures (default: figures/).",
    )
    args = parser.parse_args()
    generated = generate_all_plots(args.output_dir)
    print(f"Generated {len(generated)} figure files in {args.output_dir}:")
    for path in generated:
        print(f"  - {path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
