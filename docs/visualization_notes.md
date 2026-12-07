# Visualization Notes & Figure Index (`PHASE_06`)

All 8 publication-quality figures are generated programmatically by [scripts/generate_plots.py](../scripts/generate_plots.py) reading exclusively from `data/` and `results/`. Each figure is exported in both **300-DPI PNG** (for reports and presentations) and **vector PDF** (for lossless print/LaTeX inclusion) under `figures/`.

---

## Figure Index

| # | Filename Stem | Title & Subject | Plot / Curve Type | Source Files |
| :-: | :--- | :--- | :--- | :--- |
| 1 | `01_campus_graph` | Campus Routing Graph Topology (`instance_a`, `instance_b`, `instance_c`) | 2D Spatial Node-Edge Graph Overlay (`[0, 100]²` grid, depot highlighted) | `data/instance_{a,b,c}.json` |
| 2 | `02_best_routes` | Best Hamiltonian Tours Across Instances A–C (NN Multi-start vs. ACO vs. ACO+2-opt) | 2D Closed-Tour Spatial Path Comparison | `data/instance_{a,b,c}.json`, `results/baselines_summary.json`, `results/instance_{a,b,c}_runs.json` |
| 3 | `03_aco_convergence` | ACO vs. ACO+2-opt Convergence Behaviour (20 Independent Runs) | Mean Best-so-Far Line Curves with `±1 SD` Shaded Bands + Baseline Reference Lines | `results/convergence_histories.csv`, `results/baselines_summary.json` |
| 4 | `04_runtime_comparison` | Solver Runtime Scaling Across Instances A–D | Grouped Bar Chart (`log10` Y-axis, seconds) | `results/baselines_summary.csv`, `results/aco_summary.csv` |
| 5 | `05_tour_length_comparison` | Tour-Length Comparison Across Baselines, ACO, and ACO+2-opt | Grouped Bar Chart with `±1 SD` Error Bars | `results/baselines_summary.csv`, `results/aco_summary.csv` |
| 6 | `06_repeated_run_boxplots` | Repeated-Run Tour-Length Distributions (Seeds `4014–4033`, `R=20`) | Box-and-Whisker Plots (IQR, Median, Min/Max) with Overlaid Run Scatter Points | `results/instance_{a,b,c,d}_runs.csv`, `results/baselines_summary.csv` |
| 7 | `07_parameter_sensitivity` | ACO Parameter Sensitivity Analysis (`alpha`, `beta`, `rho`, `num_ants` on Instance B) | One-Factor-at-a-Time (OFAT) Line Plots (`Mean ± 1 SD` + Best-Run Curve) | `results/sensitivity_summary.csv` |
| 8 | `08_instance_d_blocked_roads` | Blocked-Road Constraint Adaptation: Instance B vs. Instance D (`n=28`, 3 Blocked Edges) | 2D Spatial Route Comparison with Blocked-Edge & Detour Highlighting | `data/instance_{b,d}.json`, `results/instance_{b,d}_runs.json` |

---

## Styling & Readability Standards
- **Resolution & Formats**: Every figure is saved at `300 dpi` in `.png` and as vector `.pdf`.
- **Colorblind-Safe Palette**: Okabe-Ito inspired palette (`#0072B2` blue, `#009E73` green, `#D55E00` orange, `#E69F00` amber, `#56B4E9` sky, `#CC79A7` purple, `#C0392B` red).
- **Required Elements**: Every plot includes a descriptive title, explicit curve/chart type subtitle, labelled axes with units, and a legend.
- **Data Integrity**: `scripts/generate_plots.py` performs no solver execution or synthetic interpolation; all plotted values are loaded directly from `data/` and `results/`.
