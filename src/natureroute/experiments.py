"""Controlled benchmarking, repeated-run, and sensitivity experiment runner."""

from __future__ import annotations

import csv
import json
import math
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

from natureroute.aco import solve_aco
from natureroute.baselines import (
    solve_brute_force,
    solve_held_karp,
    solve_nearest_neighbour,
    solve_nearest_neighbour_multistart,
)
from natureroute.dataset import DEFAULT_SEED, load_instance
from natureroute.graph import TSPGraph

DEFAULT_REPEATED_SEEDS: list[int] = [DEFAULT_SEED + i for i in range(20)]
DEFAULT_SENSITIVITY_SEEDS: list[int] = [4100 + i for i in range(10)]
DEFAULT_SENSITIVITY_GRID: dict[str, list[Any]] = {
    "alpha": [0.5, 1.0, 2.0, 3.0],
    "beta": [1.0, 2.0, 3.0, 5.0],
    "rho": [0.1, 0.3, 0.5, 0.8],
    "num_ants": [5, 10, 20, 40],
}
INSTANCE_NAMES: tuple[str, ...] = (
    "instance_a",
    "instance_b",
    "instance_c",
    "instance_d",
)


@dataclass(frozen=True)
class ExperimentConfig:
    """Configuration for controlled ACO experiments and sensitivity analysis."""

    num_ants: int = 20
    num_iterations: int = 30
    alpha: float = 1.0
    beta: float = 2.0
    rho: float = 0.5
    q: float = 100.0
    repeated_seeds: list[int] = field(default_factory=lambda: list(DEFAULT_REPEATED_SEEDS))
    sensitivity_seeds: list[int] = field(
        default_factory=lambda: list(DEFAULT_SENSITIVITY_SEEDS)
    )


def compute_summary_stats(values: list[float]) -> dict[str, float]:
    """Compute best (min), mean, worst (max), median, and sample std dev."""
    if not values:
        raise ValueError("Cannot compute summary stats of an empty list.")
    arr = np.asarray(values, dtype=np.float64)
    std = float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0
    return {
        "count": float(len(arr)),
        "best": float(np.min(arr)),
        "mean": float(np.mean(arr)),
        "worst": float(np.max(arr)),
        "median": float(np.median(arr)),
        "std": std,
    }


def _write_csv(path: Path, rows: list[dict[str, Any]], fieldnames: list[str]) -> None:
    """Write a list of flat dictionaries to a CSV file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in fieldnames})


def _write_json(path: Path, payload: Any) -> None:
    """Write a JSON-serializable payload to disk with indentation."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)


def run_baselines(instances: dict[str, TSPGraph]) -> list[dict[str, Any]]:
    """Run exact (Instance A) and heuristic baselines across all instances."""
    records: list[dict[str, Any]] = []
    for inst_name, graph in instances.items():
        if graph.num_cities <= 10:
            for solver_fn in (solve_brute_force, solve_held_karp):
                res = solver_fn(graph)
                records.append(
                    {
                        "instance": inst_name,
                        "num_cities": graph.num_cities,
                        "blocked_edges": len(graph.blocked_edges),
                        "algorithm": res.algorithm,
                        "length": res.length,
                        "runtime_seconds": res.runtime_seconds,
                        "tour": res.tour,
                        "metadata": res.metadata,
                    }
                )

        nn0 = solve_nearest_neighbour(graph, start_city=0)
        nn_ms = solve_nearest_neighbour_multistart(graph)
        for res in (nn0, nn_ms):
            records.append(
                {
                    "instance": inst_name,
                    "num_cities": graph.num_cities,
                    "blocked_edges": len(graph.blocked_edges),
                    "algorithm": res.algorithm,
                    "length": res.length,
                    "runtime_seconds": res.runtime_seconds,
                    "tour": res.tour,
                    "metadata": res.metadata,
                }
            )
    return records


def run_repeated_aco(
    graph: TSPGraph,
    instance_name: str,
    seeds: list[int],
    use_2opt: bool,
    config: ExperimentConfig,
) -> list[dict[str, Any]]:
    """Execute independent seeded ACO runs on a single instance."""
    runs: list[dict[str, Any]] = []
    for run_idx, seed in enumerate(seeds):
        res = solve_aco(
            graph,
            num_ants=config.num_ants,
            num_iterations=config.num_iterations,
            alpha=config.alpha,
            beta=config.beta,
            rho=config.rho,
            q=config.q,
            use_2opt=use_2opt,
            seed=seed,
        )
        runs.append(
            {
                "instance": instance_name,
                "num_cities": graph.num_cities,
                "blocked_edges": len(graph.blocked_edges),
                "run_index": run_idx,
                "seed": seed,
                "use_2opt": use_2opt,
                "num_ants": config.num_ants,
                "num_iterations": config.num_iterations,
                "alpha": config.alpha,
                "beta": config.beta,
                "rho": config.rho,
                "q": config.q,
                "length": res.length,
                "runtime_seconds": res.runtime_seconds,
                "tour": res.tour,
                "best_so_far_history": res.best_so_far_history,
                "iteration_best_history": res.iteration_best_history,
                "iteration_feasible_counts": res.iteration_feasible_counts,
            }
        )
    return runs


def summarize_aco_runs(
    runs: list[dict[str, Any]],
    optimal_length: float | None = None,
) -> dict[str, Any]:
    """Compute aggregate length, runtime, and optimality gap metrics from runs."""
    lengths = [float(r["length"]) for r in runs]
    runtimes = [float(r["runtime_seconds"]) for r in runs]
    l_stats = compute_summary_stats(lengths)
    t_stats = compute_summary_stats(runtimes)

    summary: dict[str, Any] = {
        "instance": runs[0]["instance"],
        "num_cities": runs[0]["num_cities"],
        "blocked_edges": runs[0]["blocked_edges"],
        "use_2opt": runs[0]["use_2opt"],
        "num_runs": len(runs),
        "num_ants": runs[0]["num_ants"],
        "num_iterations": runs[0]["num_iterations"],
        "best_length": l_stats["best"],
        "mean_length": l_stats["mean"],
        "worst_length": l_stats["worst"],
        "median_length": l_stats["median"],
        "std_length": l_stats["std"],
        "min_runtime_seconds": t_stats["best"],
        "mean_runtime_seconds": t_stats["mean"],
        "max_runtime_seconds": t_stats["worst"],
        "std_runtime_seconds": t_stats["std"],
        "optimal_length": optimal_length,
        "best_gap_pct": (
            ((l_stats["best"] - optimal_length) / optimal_length) * 100.0
            if optimal_length is not None
            else None
        ),
        "mean_gap_pct": (
            ((l_stats["mean"] - optimal_length) / optimal_length) * 100.0
            if optimal_length is not None
            else None
        ),
        "worst_gap_pct": (
            ((l_stats["worst"] - optimal_length) / optimal_length) * 100.0
            if optimal_length is not None
            else None
        ),
    }
    return summary


def compare_two_opt(
    runs_no_2opt: list[dict[str, Any]],
    runs_2opt: list[dict[str, Any]],
) -> dict[str, Any]:
    """Compute paired seed-matched comparison between ACO and ACO+2-opt."""
    by_seed_no = {r["seed"]: r for r in runs_no_2opt}
    by_seed_yes = {r["seed"]: r for r in runs_2opt}
    shared_seeds = sorted(set(by_seed_no) & set(by_seed_yes))
    if not shared_seeds:
        raise ValueError("No matching seeds found between no-2opt and 2opt runs.")

    improvements_pct: list[float] = []
    wins_2opt = 0
    ties = 0
    for seed in shared_seeds:
        l_no = float(by_seed_no[seed]["length"])
        l_yes = float(by_seed_yes[seed]["length"])
        imp = ((l_no - l_yes) / l_no) * 100.0
        improvements_pct.append(imp)
        if l_yes < l_no - 1e-12:
            wins_2opt += 1
        elif math.isclose(l_yes, l_no, rel_tol=1e-9, abs_tol=1e-12):
            ties += 1

    imp_stats = compute_summary_stats(improvements_pct)
    s_no = summarize_aco_runs(runs_no_2opt)
    s_yes = summarize_aco_runs(runs_2opt)

    return {
        "instance": runs_no_2opt[0]["instance"],
        "num_cities": runs_no_2opt[0]["num_cities"],
        "paired_runs": len(shared_seeds),
        "aco_best": s_no["best_length"],
        "aco_mean": s_no["mean_length"],
        "aco_2opt_best": s_yes["best_length"],
        "aco_2opt_mean": s_yes["mean_length"],
        "mean_improvement_pct": imp_stats["mean"],
        "max_improvement_pct": imp_stats["worst"],
        "min_improvement_pct": imp_stats["best"],
        "std_improvement_pct": imp_stats["std"],
        "wins_2opt": wins_2opt,
        "ties": ties,
        "aco_mean_runtime_seconds": s_no["mean_runtime_seconds"],
        "aco_2opt_mean_runtime_seconds": s_yes["mean_runtime_seconds"],
        "runtime_overhead_factor": (
            s_yes["mean_runtime_seconds"] / s_no["mean_runtime_seconds"]
            if s_no["mean_runtime_seconds"] > 0.0
            else None
        ),
    }


def aggregate_convergence(runs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Aggregate per-iteration best-so-far and iteration-best curves across runs."""
    best_mat = np.asarray([r["best_so_far_history"] for r in runs], dtype=np.float64)
    iter_mat = np.asarray([r["iteration_best_history"] for r in runs], dtype=np.float64)
    num_runs, num_iters = best_mat.shape

    rows: list[dict[str, Any]] = []
    for it in range(num_iters):
        b_col = best_mat[:, it]
        i_col = iter_mat[:, it]
        rows.append(
            {
                "instance": runs[0]["instance"],
                "use_2opt": runs[0]["use_2opt"],
                "iteration": it + 1,
                "best_so_far_mean": float(np.mean(b_col)),
                "best_so_far_std": float(np.std(b_col, ddof=1)) if num_runs > 1 else 0.0,
                "best_so_far_min": float(np.min(b_col)),
                "best_so_far_max": float(np.max(b_col)),
                "iteration_best_mean": float(np.mean(i_col)),
            }
        )
    return rows


def run_sensitivity_analysis(
    graph: TSPGraph,
    seeds: list[int],
    config: ExperimentConfig,
    param_grid: dict[str, list[Any]] | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Run one-factor-at-a-time parameter sensitivity on ``graph`` (pure ACO)."""
    grid = DEFAULT_SENSITIVITY_GRID if param_grid is None else param_grid
    raw_runs: list[dict[str, Any]] = []
    summary_rows: list[dict[str, Any]] = []

    for param_name, values in grid.items():
        for val in values:
            kw: dict[str, Any] = {
                "num_ants": config.num_ants,
                "num_iterations": config.num_iterations,
                "alpha": config.alpha,
                "beta": config.beta,
                "rho": config.rho,
                "q": config.q,
                "use_2opt": False,
            }
            kw[param_name] = val

            lengths: list[float] = []
            runtimes: list[float] = []
            for seed in seeds:
                res = solve_aco(graph, seed=seed, **kw)
                lengths.append(res.length)
                runtimes.append(res.runtime_seconds)
                raw_runs.append(
                    {
                        "instance": graph.name,
                        "parameter": param_name,
                        "value": val,
                        "seed": seed,
                        "num_ants": kw["num_ants"],
                        "num_iterations": kw["num_iterations"],
                        "alpha": kw["alpha"],
                        "beta": kw["beta"],
                        "rho": kw["rho"],
                        "length": res.length,
                        "runtime_seconds": res.runtime_seconds,
                    }
                )

            l_stats = compute_summary_stats(lengths)
            t_stats = compute_summary_stats(runtimes)
            summary_rows.append(
                {
                    "instance": graph.name,
                    "parameter": param_name,
                    "value": val,
                    "num_runs": len(seeds),
                    "best_length": l_stats["best"],
                    "mean_length": l_stats["mean"],
                    "worst_length": l_stats["worst"],
                    "std_length": l_stats["std"],
                    "mean_runtime_seconds": t_stats["mean"],
                }
            )

    return raw_runs, summary_rows


def _flatten_run_for_csv(run: dict[str, Any]) -> dict[str, Any]:
    """Extract scalar fields from a run record for CSV export."""
    return {
        "instance": run["instance"],
        "num_cities": run["num_cities"],
        "blocked_edges": run["blocked_edges"],
        "run_index": run["run_index"],
        "seed": run["seed"],
        "use_2opt": run["use_2opt"],
        "num_ants": run["num_ants"],
        "num_iterations": run["num_iterations"],
        "alpha": run["alpha"],
        "beta": run["beta"],
        "rho": run["rho"],
        "q": run["q"],
        "length": run["length"],
        "runtime_seconds": run["runtime_seconds"],
    }


def run_all_experiments(
    data_dir: Path,
    results_dir: Path,
    config: ExperimentConfig | None = None,
) -> dict[str, Any]:
    """Execute all PHASE_05 experiments and persist raw CSV/JSON artifacts."""
    cfg = ExperimentConfig() if config is None else config
    results_dir.mkdir(parents=True, exist_ok=True)

    instances: dict[str, TSPGraph] = {
        name: load_instance(data_dir / f"{name}.json") for name in INSTANCE_NAMES
    }

    # 1. Exact & heuristic baselines
    baseline_records = run_baselines(instances)
    _write_json(results_dir / "baselines_summary.json", baseline_records)
    _write_csv(
        results_dir / "baselines_summary.csv",
        [
            {
                "instance": r["instance"],
                "num_cities": r["num_cities"],
                "blocked_edges": r["blocked_edges"],
                "algorithm": r["algorithm"],
                "length": r["length"],
                "runtime_seconds": r["runtime_seconds"],
            }
            for r in baseline_records
        ],
        [
            "instance",
            "num_cities",
            "blocked_edges",
            "algorithm",
            "length",
            "runtime_seconds",
        ],
    )

    optimal_a = next(
        r["length"]
        for r in baseline_records
        if r["instance"] == "instance_a" and r["algorithm"] == "held_karp"
    )

    # 2. Repeated ACO runs (use_2opt=False and use_2opt=True) on A, B, C, D
    aco_summaries: list[dict[str, Any]] = []
    two_opt_comparisons: list[dict[str, Any]] = []
    convergence_rows: list[dict[str, Any]] = []
    convergence_by_key: dict[str, list[dict[str, Any]]] = {}
    all_runs_by_inst: dict[str, list[dict[str, Any]]] = {}

    run_csv_fields = [
        "instance",
        "num_cities",
        "blocked_edges",
        "run_index",
        "seed",
        "use_2opt",
        "num_ants",
        "num_iterations",
        "alpha",
        "beta",
        "rho",
        "q",
        "length",
        "runtime_seconds",
    ]

    for inst_name, graph in instances.items():
        runs_no = run_repeated_aco(
            graph, inst_name, cfg.repeated_seeds, use_2opt=False, config=cfg
        )
        runs_yes = run_repeated_aco(
            graph, inst_name, cfg.repeated_seeds, use_2opt=True, config=cfg
        )
        combined = runs_no + runs_yes
        all_runs_by_inst[inst_name] = combined

        _write_json(results_dir / f"{inst_name}_runs.json", combined)
        _write_csv(
            results_dir / f"{inst_name}_runs.csv",
            [_flatten_run_for_csv(r) for r in combined],
            run_csv_fields,
        )

        opt = optimal_a if inst_name == "instance_a" else None
        aco_summaries.append(summarize_aco_runs(runs_no, optimal_length=opt))
        aco_summaries.append(summarize_aco_runs(runs_yes, optimal_length=opt))
        two_opt_comparisons.append(compare_two_opt(runs_no, runs_yes))

        conv_no = aggregate_convergence(runs_no)
        conv_yes = aggregate_convergence(runs_yes)
        convergence_rows.extend(conv_no)
        convergence_rows.extend(conv_yes)
        convergence_by_key[f"{inst_name}_aco"] = conv_no
        convergence_by_key[f"{inst_name}_aco_2opt"] = conv_yes

    _write_json(results_dir / "aco_summary.json", aco_summaries)
    _write_csv(
        results_dir / "aco_summary.csv",
        aco_summaries,
        list(aco_summaries[0].keys()),
    )

    _write_json(results_dir / "two_opt_comparison.json", two_opt_comparisons)
    _write_csv(
        results_dir / "two_opt_comparison.csv",
        two_opt_comparisons,
        list(two_opt_comparisons[0].keys()),
    )

    _write_json(results_dir / "convergence_histories.json", convergence_by_key)
    _write_csv(
        results_dir / "convergence_histories.csv",
        convergence_rows,
        list(convergence_rows[0].keys()),
    )

    # 3. Parameter sensitivity on Instance B
    sens_runs, sens_summary = run_sensitivity_analysis(
        instances["instance_b"], cfg.sensitivity_seeds, cfg
    )
    _write_json(
        results_dir / "sensitivity_results.json",
        {"summary": sens_summary, "runs": sens_runs},
    )
    _write_csv(
        results_dir / "sensitivity_runs.csv",
        sens_runs,
        list(sens_runs[0].keys()),
    )
    _write_csv(
        results_dir / "sensitivity_summary.csv",
        sens_summary,
        list(sens_summary[0].keys()),
    )

    # 4. Instance D blocked-road adaptation vs Instance B & Instance D NN baselines
    b_aco = next(
        s for s in aco_summaries if s["instance"] == "instance_b" and not s["use_2opt"]
    )
    b_2opt = next(
        s for s in aco_summaries if s["instance"] == "instance_b" and s["use_2opt"]
    )
    d_aco = next(
        s for s in aco_summaries if s["instance"] == "instance_d" and not s["use_2opt"]
    )
    d_2opt = next(
        s for s in aco_summaries if s["instance"] == "instance_d" and s["use_2opt"]
    )
    d_nn0 = next(
        b
        for b in baseline_records
        if b["instance"] == "instance_d" and b["algorithm"] == "nearest_neighbour"
    )
    d_nnms = next(
        b
        for b in baseline_records
        if b["instance"] == "instance_d"
        and b["algorithm"] == "nearest_neighbour_multistart"
    )

    instance_d_comparison = [
        {
            "solver": "nearest_neighbour_start0",
            "instance": "instance_d",
            "best_length": d_nn0["length"],
            "mean_length": d_nn0["length"],
            "penalty_vs_instance_b_mean_pct": None,
            "improvement_vs_nn0_pct": 0.0,
        },
        {
            "solver": "nearest_neighbour_multistart",
            "instance": "instance_d",
            "best_length": d_nnms["length"],
            "mean_length": d_nnms["length"],
            "penalty_vs_instance_b_mean_pct": None,
            "improvement_vs_nn0_pct": (
                ((d_nn0["length"] - d_nnms["length"]) / d_nn0["length"]) * 100.0
            ),
        },
        {
            "solver": "aco",
            "instance": "instance_d",
            "best_length": d_aco["best_length"],
            "mean_length": d_aco["mean_length"],
            "penalty_vs_instance_b_mean_pct": (
                ((d_aco["mean_length"] - b_aco["mean_length"]) / b_aco["mean_length"])
                * 100.0
            ),
            "improvement_vs_nn0_pct": (
                ((d_nn0["length"] - d_aco["mean_length"]) / d_nn0["length"]) * 100.0
            ),
        },
        {
            "solver": "aco_2opt",
            "instance": "instance_d",
            "best_length": d_2opt["best_length"],
            "mean_length": d_2opt["mean_length"],
            "penalty_vs_instance_b_mean_pct": (
                ((d_2opt["mean_length"] - b_2opt["mean_length"]) / b_2opt["mean_length"])
                * 100.0
            ),
            "improvement_vs_nn0_pct": (
                ((d_nn0["length"] - d_2opt["mean_length"]) / d_nn0["length"]) * 100.0
            ),
        },
    ]
    _write_json(results_dir / "instance_d_comparison.json", instance_d_comparison)
    _write_csv(
        results_dir / "instance_d_comparison.csv",
        instance_d_comparison,
        list(instance_d_comparison[0].keys()),
    )

    return {
        "config": asdict(cfg),
        "baselines": baseline_records,
        "aco_summary": aco_summaries,
        "two_opt_comparison": two_opt_comparisons,
        "sensitivity_summary": sens_summary,
        "instance_d_comparison": instance_d_comparison,
    }
