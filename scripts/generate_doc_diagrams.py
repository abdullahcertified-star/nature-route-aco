"""Generate high-resolution academic diagrams for NatureRoute PDF documentation."""

from pathlib import Path
import math
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "docs" / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "#17375E"
STEEL = "#376092"
GREEN = "#1E6B52"
LIGHT_BG = "#F8FAFC"
BOX_BLUE = "#EBF2FA"
BOX_GREEN = "#E6F4EF"
BORDER = "#94A3B8"
TEXT = "#1F2937"

plt.rcParams["font.family"] = "Times New Roman"
plt.rcParams["mathtext.fontset"] = "stix"


def _draw_box(ax, x, y, w, h, text, fc=BOX_BLUE, ec=NAVY, fontsize=9.5, bold=False):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.02",
        facecolor=fc, edgecolor=ec, linewidth=1.5,
    )
    ax.add_patch(box)
    ax.text(
        x + w / 2, y + h / 2, text,
        ha="center", va="center", fontsize=fontsize,
        fontweight="bold" if bold else "normal", color=TEXT,
    )


def _draw_arrow(ax, x1, y1, x2, y2, label="", color=NAVY):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="-|>,head_length=6,head_width=3.5",
        color=color, linewidth=1.4,
    )
    ax.add_patch(arr)
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(mx + 0.015, my, label, fontsize=8.5, color=GREEN, fontweight="bold", va="center")


def make_architecture_diagram():
    fig, ax = plt.subplots(figsize=(10, 5.6), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(0.5, 0.95, "NatureRoute Modular Software Architecture", ha="center", va="center",
            fontsize=14, fontweight="bold", color=NAVY)
    ax.text(0.5, 0.905, "Data → Graph & Validation → Exact/Heuristic/ACO Solvers → Experiments → Plots & Deliverables",
            ha="center", va="center", fontsize=9.5, color=STEEL)

    # Layer 1: Data & Graph
    _draw_box(ax, 0.04, 0.70, 0.27, 0.14, "dataset.py\nSeed 4014 (PCG64)\nInstances A, B, C, D", fc=BOX_GREEN, ec=GREEN, bold=True)
    _draw_box(ax, 0.365, 0.70, 0.27, 0.14, "graph.py\nDistance Matrix (float64)\nBlocked Edges ($\\infty$)", fc=BOX_BLUE, ec=NAVY, bold=True)
    _draw_box(ax, 0.69, 0.70, 0.27, 0.14, "tour.py\nCycle Validation\nTour Length & Feasibility", fc=BOX_BLUE, ec=NAVY, bold=True)
    _draw_arrow(ax, 0.31, 0.77, 0.365, 0.77)
    _draw_arrow(ax, 0.635, 0.77, 0.69, 0.77)

    # Layer 2: Solvers
    _draw_box(ax, 0.04, 0.42, 0.20, 0.16, "brute_force.py\nExact ($n \\leq 12$)\n$O((n-1)!)$", fc=BOX_BLUE, ec=STEEL)
    _draw_box(ax, 0.27, 0.42, 0.20, 0.16, "held_karp.py\nBitmask DP ($n \\leq 20$)\n$O(n^2 2^n)$", fc=BOX_BLUE, ec=STEEL)
    _draw_box(ax, 0.50, 0.42, 0.21, 0.16, "nearest_neighbour.py\nGreedy Single & Multi\n$O(n^2)$ / $O(n^3)$", fc=BOX_BLUE, ec=STEEL)
    _draw_box(ax, 0.74, 0.42, 0.22, 0.16, "aco.py + local_search.py\nAnt System + 2-opt\nPheromone & Heuristic", fc=BOX_GREEN, ec=GREEN, bold=True)

    for cx in [0.14, 0.37, 0.605, 0.85]:
        _draw_arrow(ax, 0.50, 0.70, cx, 0.58)

    # Layer 3: Experiments & Outputs
    _draw_box(ax, 0.08, 0.14, 0.26, 0.16, "experiments.py\n20 Runs/Instance + OFAT\nRaw CSV & JSON Results", fc=BOX_BLUE, ec=NAVY, bold=True)
    _draw_box(ax, 0.38, 0.14, 0.24, 0.16, "generate_plots.py\n8 Matplotlib Figures\n300-DPI PNG & PDF", fc=BOX_BLUE, ec=NAVY, bold=True)
    _draw_box(ax, 0.66, 0.14, 0.26, 0.16, "build_pdfs.py & Report\nDOCX, PPTX, 19 Docs PDFs\nVerified Deliverables", fc=BOX_GREEN, ec=GREEN, bold=True)

    for cx in [0.14, 0.37, 0.605, 0.85]:
        _draw_arrow(ax, cx, 0.42, 0.21, 0.30)
    _draw_arrow(ax, 0.34, 0.22, 0.38, 0.22)
    _draw_arrow(ax, 0.62, 0.22, 0.66, 0.22)

    fig.tight_layout()
    fig.savefig(OUT_DIR / "aco_architecture_diagram.png", dpi=300)
    plt.close(fig)


def make_aco_flowchart():
    fig, ax = plt.subplots(figsize=(8.5, 6.8), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(0.5, 0.96, "Ant Colony Optimization (ACO) Execution Flowchart", ha="center", va="center",
            fontsize=13.5, fontweight="bold", color=NAVY)

    _draw_box(ax, 0.19, 0.85, 0.62, 0.07, "Initialize $\\tau_0$, $\\eta = 1/d$, RNG(seed), best_tour = None", fc=BOX_GREEN, ec=GREEN, bold=True)
    _draw_box(ax, 0.28, 0.73, 0.44, 0.07, "Start Iteration $t = 1 \\dots$ num_iterations", fc=BOX_BLUE, ec=NAVY, bold=True)
    _draw_box(ax, 0.24, 0.60, 0.52, 0.08, "Each Ant $k = 1 \\dots m$ constructs tour via\n$p_{ij} \\sim (\\tau_{ij}^\\alpha)(\\eta_{ij}^\\beta)$ + roulette wheel", fc=BOX_BLUE, ec=NAVY)
    _draw_box(ax, 0.26, 0.47, 0.48, 0.08, "Optional 2-opt Local Search (if use_2opt=True)\nRespects blocked edges; validates tour length", fc=BOX_GREEN, ec=GREEN)
    _draw_box(ax, 0.26, 0.35, 0.48, 0.07, "Update global best_tour & convergence_history[t]", fc=BOX_BLUE, ec=NAVY)
    _draw_box(ax, 0.22, 0.22, 0.56, 0.08, "Pheromone Update:\n$\\tau \\leftarrow (1 - \\rho)\\tau + \\sum (Q / L_k)$, clamped $\\geq 10^{-12}$", fc=BOX_BLUE, ec=NAVY)
    _draw_box(ax, 0.19, 0.08, 0.62, 0.07, "$t < T$ ? Loop back to Iteration | Else Return Best Tour", fc=BOX_GREEN, ec=GREEN, bold=True)

    _draw_arrow(ax, 0.5, 0.85, 0.5, 0.80)
    _draw_arrow(ax, 0.5, 0.73, 0.5, 0.68)
    _draw_arrow(ax, 0.5, 0.60, 0.5, 0.55)
    _draw_arrow(ax, 0.5, 0.47, 0.5, 0.42)
    _draw_arrow(ax, 0.5, 0.35, 0.5, 0.30)
    _draw_arrow(ax, 0.5, 0.22, 0.5, 0.15)
    # Loop-back arrow
    ax.plot([0.72, 0.86, 0.86, 0.72], [0.115, 0.115, 0.765, 0.765], color=GREEN, lw=1.5, ls="--")
    _draw_arrow(ax, 0.74, 0.765, 0.72, 0.765, color=GREEN)
    ax.text(0.875, 0.44, "Next Iteration\n($t \\leq T$)", fontsize=8.5, color=GREEN, fontweight="bold", rotation=90, va="center")

    fig.tight_layout()
    fig.savefig(OUT_DIR / "aco_iteration_flowchart.png", dpi=300)
    plt.close(fig)


def make_pheromone_diagram():
    fig, ax = plt.subplots(figsize=(9.5, 4.2), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(0.5, 0.92, "Global Pheromone Evaporation & Deposition Cycle", ha="center", va="center",
            fontsize=13, fontweight="bold", color=NAVY)

    _draw_box(ax, 0.04, 0.35, 0.25, 0.38, "1. Evaporation\n\n$\\tau_{ij} \\leftarrow (1 - \\rho)\\tau_{ij}$\n\nPrevents premature\nstagnation ($\\rho = 0.5$)", fc=BOX_BLUE, ec=NAVY)
    _draw_box(ax, 0.37, 0.35, 0.26, 0.38, "2. Ant Deposition\n\n$\\Delta\\tau^k = Q / L_k$\n\nShorter tours deposit\nmore pheromone", fc=BOX_GREEN, ec=GREEN, bold=True)
    _draw_box(ax, 0.71, 0.35, 0.25, 0.38, "3. Symmetric Clamp\n\n$\\tau_{ij} = \\tau_{ji}$\n$\\tau_{ij} \\geq 10^{-12}$\n\nPreserves numerical stability", fc=BOX_BLUE, ec=NAVY)

    _draw_arrow(ax, 0.29, 0.54, 0.37, 0.54)
    _draw_arrow(ax, 0.63, 0.54, 0.71, 0.54)

    fig.tight_layout()
    fig.savefig(OUT_DIR / "pheromone_update_diagram.png", dpi=300)
    plt.close(fig)


def make_complexity_diagram():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.2), dpi=300)
    fig.patch.set_facecolor("white")

    ns = np.arange(4, 21)
    bf_ops = [math.factorial(int(n) - 1) / 2 for n in ns]
    hk_ops = [(int(n) ** 2) * (2 ** int(n)) for n in ns]
    nn_ops = [int(n) ** 2 for n in ns]
    aco_ops = [30 * 20 * (int(n) ** 2) for n in ns]

    ax1.semilogy(ns, bf_ops, label="Brute Force: $(n-1)!/2$", color="#B91C1C", lw=2)
    ax1.semilogy(ns, hk_ops, label="Held-Karp DP: $n^2 \\cdot 2^n$", color=STEEL, lw=2)
    ax1.semilogy(ns, aco_ops, label="ACO ($T=30, m=20$): $T \\cdot m \\cdot n^2$", color=GREEN, lw=2)
    ax1.semilogy(ns, nn_ops, label="Nearest Neighbour: $n^2$", color="#D97706", lw=2)
    ax1.set_title("Theoretical Operation Growth (Log Scale)", fontsize=11, fontweight="bold", color=NAVY)
    ax1.set_xlabel("Number of Locations (n)")
    ax1.set_ylabel("Asymptotic Operations ($\\log_{10}$)")
    ax1.grid(True, linestyle="--", alpha=0.4)
    ax1.legend(fontsize=8)

    # Empirical ACO scaling from results/aco_summary.csv
    ns_emp = [9, 28, 75]
    aco_rt, aco2_rt = [], []
    with open(ROOT / "results" / "aco_summary.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for inst in ["instance_a", "instance_b", "instance_c"]:
        for r in rows:
            if r["instance"] == inst and r["use_2opt"] == "False":
                aco_rt.append(float(r["mean_runtime_seconds"]))
            elif r["instance"] == inst and r["use_2opt"] == "True":
                aco2_rt.append(float(r["mean_runtime_seconds"]))

    ax2.plot(ns_emp, aco_rt, "o-", color=STEEL, lw=2, label="Pure ACO (measured mean)")
    ax2.plot(ns_emp, aco2_rt, "s-", color=GREEN, lw=2, label="ACO+2-opt (measured mean)")
    for x, y in zip(ns_emp, aco_rt):
        ax2.annotate(f"{y:.2f}s", (x, y), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=8)
    for x, y in zip(ns_emp, aco2_rt):
        ax2.annotate(f"{y:.2f}s", (x, y), textcoords="offset points", xytext=(0, -13), ha="center", fontsize=8)
    ax2.set_title("Measured Mean Runtime Scaling (Instances A, B, C)", fontsize=11, fontweight="bold", color=NAVY)
    ax2.set_xlabel("Number of Locations (n)")
    ax2.set_ylabel("Mean Runtime (seconds)")
    ax2.grid(True, linestyle="--", alpha=0.4)
    ax2.legend(fontsize=8)

    fig.tight_layout()
    fig.savefig(OUT_DIR / "complexity_scaling_diagram.png", dpi=300)
    plt.close(fig)


def make_hand_trace_graph():
    coords = {"A": (0, 0), "B": (0, 3), "C": (4, 3), "D": (4, 0), "E": (2, 6)}
    tour = ["B", "A", "D", "C", "E", "B"]

    fig, ax = plt.subplots(figsize=(6.5, 4.8), dpi=300)
    fig.patch.set_facecolor("white")

    names = list(coords.keys())
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            p1, p2 = coords[names[i]], coords[names[j]]
            ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color="#CBD5E1", lw=1, zorder=1)

    for k in range(len(tour) - 1):
        p1, p2 = coords[tour[k]], coords[tour[k + 1]]
        ax.annotate(
            "", xy=p2, xytext=p1,
            arrowprops=dict(arrowstyle="-|>,head_length=0.5,head_width=0.3", color=GREEN, lw=2.2),
            zorder=2,
        )

    for name, (x, y) in coords.items():
        ax.scatter(x, y, s=260, color=NAVY, zorder=3)
        ax.text(x, y, name, color="white", ha="center", va="center", fontweight="bold", fontsize=10, zorder=4)

    ax.set_title("5-City Illustrative Hand Trace: Best Tour B → A → D → C → E → B (L = 18.00)",
                 fontsize=9.2, fontweight="bold", color=NAVY)
    ax.set_xlabel("X Coordinate")
    ax.set_ylabel("Y Coordinate")
    ax.set_xlim(-0.8, 4.8)
    ax.set_ylim(-0.8, 6.8)
    ax.grid(True, linestyle="--", alpha=0.35)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "hand_trace_5city_graph.png", dpi=300)
    plt.close(fig)


def make_tsp_methods_visual():
    """3-panel beginner-friendly visual explaining Brute Force, Held-Karp DP, and Nearest Neighbour."""
    fig, axes = plt.subplots(3, 1, figsize=(6.3, 5.7), dpi=300)
    fig.patch.set_facecolor("white")

    pts = {"A": (0.14, 0.72), "B": (0.48, 0.84), "C": (0.84, 0.66), "D": (0.76, 0.22), "E": (0.24, 0.22)}

    # --- Panel 1: Brute Force (Multiple possible routes) ---
    ax = axes[0]
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.01, 0.04), 0.98, 0.92, boxstyle="round,pad=0.02,rounding_size=0.04",
                                facecolor="#FDF6F5", edgecolor="#9E1B1E", linewidth=1.4))
    ax.text(0.04, 0.85, "1. Brute Force: Checks Every Possible Route", fontsize=10.5, fontweight="bold", color="#9E1B1E")
    routes = [
        (["A", "B", "C", "D", "E", "A"], "#94A3B8", "--", 1.1),
        (["A", "C", "E", "B", "D", "A"], "#CBD5E1", ":", 1.1),
        (["A", "E", "D", "C", "B", "A"], "#1B365D", "-", 2.0),
    ]
    for route, col, ls, lw in routes:
        xs = [pts[k][0] * 0.52 + 0.03 for k in route]
        ys = [pts[k][1] * 0.68 + 0.08 for k in route]
        ax.plot(xs, ys, color=col, linestyle=ls, linewidth=lw, zorder=2)
    for k, (px, py) in pts.items():
        sx, sy = px * 0.52 + 0.03, py * 0.68 + 0.08
        ax.scatter(sx, sy, s=110, color="#1B365D", zorder=3)
        ax.text(sx, sy, k, color="white", fontsize=7.5, fontweight="bold", ha="center", va="center", zorder=4)
    ax.text(0.58, 0.58, "Tests all (n−1)!/2 loops\n• 9 stops: 0.03 s\n• 28 stops: Impractical\n  (explodes too fast!)",
            fontsize=8.5, color=TEXT, va="center")

    # --- Panel 2: Held-Karp Dynamic Programming (Subproblems + Saved Memory) ---
    ax = axes[1]
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.01, 0.04), 0.98, 0.92, boxstyle="round,pad=0.02,rounding_size=0.04",
                                facecolor="#EBF2FA", edgecolor="#1B365D", linewidth=1.4))
    ax.text(0.04, 0.85, "2. Held-Karp (DP): Splits & Saves Sub-Routes in RAM", fontsize=10.5, fontweight="bold", color="#1B365D")
    _draw_box(ax, 0.04, 0.36, 0.22, 0.34, "Small Sub-Path\n{A,B} → C\nSaved!", fc="white", ec="#376092", fontsize=7.8)
    _draw_box(ax, 0.32, 0.36, 0.23, 0.34, "DP Table (RAM)\nReuses saved\nanswers", fc="#DBEAFE", ec="#1B365D", fontsize=7.8, bold=True)
    _draw_arrow(ax, 0.26, 0.53, 0.32, 0.53, color="#1B365D")
    ax.text(0.58, 0.52, "Avoids re-checking paths\n• 9 stops: 0.003 s\n• 28 stops: ~43.5 GB RAM\n  (runs out of memory)",
            fontsize=8.5, color=TEXT, va="center")

    # --- Panel 3: Greedy Nearest Neighbour (Closest building trap) ---
    ax = axes[2]
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.01, 0.04), 0.98, 0.92, boxstyle="round,pad=0.02,rounding_size=0.04",
                                facecolor="#FFFBEB", edgecolor="#B45309", linewidth=1.4))
    ax.text(0.04, 0.85, "3. Greedy Nearest Neighbour: Closest Next Building Trap", fontsize=10.5, fontweight="bold", color="#B45309")
    gpts = {"Start": (0.08, 0.42), "B1": (0.20, 0.56), "B2": (0.33, 0.44), "B3": (0.48, 0.22)}
    g_order = ["Start", "B1", "B2", "B3"]
    for i in range(len(g_order) - 1):
        p1, p2 = gpts[g_order[i]], gpts[g_order[i + 1]]
        _draw_arrow(ax, p1[0], p1[1], p2[0], p2[1], color="#0072B2")
    # Long forced return jump in red dashed
    ax.plot([gpts["B3"][0], gpts["Start"][0]], [gpts["B3"][1], gpts["Start"][1]],
            color="#B91C1C", linestyle="--", linewidth=2.0, zorder=2)
    ax.text(0.27, 0.20, "Long return!", color="#B91C1C", fontsize=7.5, fontweight="bold")
    for k, (gx, gy) in gpts.items():
        ax.scatter(gx, gy, s=110, color="#B45309" if k == "Start" else "#0072B2", zorder=3)
        ax.text(gx, gy + 0.12, k, color=TEXT, fontsize=7.2, fontweight="bold", ha="center")
    ax.text(0.58, 0.48, "Always picks nearest stop\n• Speed: < 1 ms\n• Map A: 15.5% worse\n  (not guaranteed shortest)",
            fontsize=8.5, color=TEXT, va="center")

    fig.tight_layout(pad=0.5)
    fig.savefig(OUT_DIR / "tsp_methods_visual.png", dpi=300)
    plt.close(fig)


def make_aco_ants_visual():
    """Beginner-friendly educational diagram of ants, pheromone trails, and convergence on shorter routes."""
    fig, axes = plt.subplots(2, 1, figsize=(6.3, 5.6), dpi=300)
    fig.patch.set_facecolor("white")

    # --- Top Panel: Early Exploration (Multiple paths, light scent) ---
    ax = axes[0]
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.01, 0.04), 0.98, 0.92, boxstyle="round,pad=0.02,rounding_size=0.04",
                                facecolor="#EBF2FA", edgecolor="#1B365D", linewidth=1.4))
    ax.text(0.04, 0.86, "Round 1: Real-Ant Inspiration — Ants Explore Different Paths",
            fontsize=10.5, fontweight="bold", color="#1B365D")

    nodes = {"Gate": (0.10, 0.44), "A": (0.34, 0.72), "B": (0.36, 0.22), "C": (0.66, 0.68), "D": (0.64, 0.24), "End": (0.88, 0.44)}
    # Draw faint long path and medium path
    for path, col, lw, lbl, lx, ly in [
        (["Gate", "A", "D", "C", "End"], "#94A3B8", 1.8, "Longer path (weak scent)", 0.50, 0.76),
        (["Gate", "B", "D", "End"], "#376092", 2.5, "Shorter path (ants finish faster!)", 0.48, 0.13),
    ]:
        xs = [nodes[k][0] for k in path]
        ys = [nodes[k][1] for k in path]
        ax.plot(xs, ys, color=col, linewidth=lw, linestyle="-", zorder=2)
        ax.text(lx, ly, lbl, fontsize=8.2, color=col, fontweight="bold", ha="center")

    for k, (nx, ny) in nodes.items():
        ax.scatter(nx, ny, s=160, color="#9E1B1E" if k in ("Gate", "End") else "#1B365D", zorder=3)
        ax.text(nx, ny, k, color="white", fontsize=7.2, fontweight="bold", ha="center", va="center", zorder=4)

    # --- Bottom Panel: Repeated Rounds (Strong pheromone on shortest route) ---
    ax = axes[1]
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.01, 0.04), 0.98, 0.92, boxstyle="round,pad=0.02,rounding_size=0.04",
                                facecolor="#E6F4EF", edgecolor="#1E6B52", linewidth=1.4))
    ax.text(0.04, 0.86, "Later Rounds: Strong Pheromone Guides Ants to Shortest Loop",
            fontsize=10.5, fontweight="bold", color="#1E6B52")

    # Faded old paths
    for path in [["Gate", "A", "D", "C", "End"], ["Gate", "A", "C", "End"]]:
        xs = [nodes[k][0] for k in path]
        ys = [nodes[k][1] for k in path]
        ax.plot(xs, ys, color="#CBD5E1", linewidth=1.2, linestyle="--", zorder=1)
    ax.text(0.49, 0.72, "Old scent fades (evaporation)", fontsize=8.0, color="#64748B", ha="center")

    # Strong glowing pheromone trail on shortest route
    best_path = ["Gate", "B", "D", "End"]
    bxs = [nodes[k][0] for k in best_path]
    bys = [nodes[k][1] for k in best_path]
    ax.plot(bxs, bys, color="#86EFAC", linewidth=10.0, alpha=0.55, zorder=2)
    ax.plot(bxs, bys, color="#1E6B52", linewidth=3.2, zorder=3)
    ax.text(0.49, 0.13, "Strong pheromone trail → more ants follow shortest route!",
            fontsize=8.5, color="#1E6B52", fontweight="bold", ha="center")

    for k, (nx, ny) in nodes.items():
        ax.scatter(nx, ny, s=160, color="#9E1B1E" if k in ("Gate", "End") else "#1E6B52", zorder=4)
        ax.text(nx, ny, k, color="white", fontsize=7.2, fontweight="bold", ha="center", va="center", zorder=5)

    fig.tight_layout(pad=0.5)
    fig.savefig(OUT_DIR / "aco_ants_pheromone_visual.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    make_architecture_diagram()
    make_aco_flowchart()
    make_pheromone_diagram()
    make_complexity_diagram()
    make_hand_trace_graph()
    make_tsp_methods_visual()
    make_aco_ants_visual()
    print("Generated 7 documentation diagrams in", OUT_DIR)
