"""Tests for the PHASE_05 controlled experiment runner."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pytest

from natureroute.dataset import save_instance
from natureroute.experiments import (
    ExperimentConfig,
    aggregate_convergence,
    compare_two_opt,
    compute_summary_stats,
    run_all_experiments,
    run_baselines,
    run_repeated_aco,
    run_sensitivity_analysis,
    summarize_aco_runs,
)
from natureroute.graph import TSPGraph, build_euclidean_distance_matrix


def _make_graph(name: str, n: int, seed: int, blocked: list[tuple[int, int]] | None = None) -> TSPGraph:
    rng = np.random.default_rng(seed)
    coords = rng.uniform(0.0, 100.0, size=(n, 2))
    dist = build_euclidean_distance_matrix(coords)
    return TSPGraph(
        name=name,
        coordinates=coords,
        distance_matrix=dist,
        blocked_edges=frozenset(blocked or []),
    )


def test_compute_summary_stats() -> None:
    stats = compute_summary_stats([10.0, 20.0, 30.0])
    assert stats["count"] == 3.0
    assert stats["best"] == 10.0
    assert stats["mean"] == 20.0
    assert stats["worst"] == 30.0
    assert stats["median"] == 20.0
    assert math.isclose(stats["std"], 10.0, rel_tol=1e-9)

    with pytest.raises(ValueError):
        compute_summary_stats([])


def test_repeated_aco_summary_two_opt_and_convergence() -> None:
    graph = _make_graph("mini", 7, seed=123)
    cfg = ExperimentConfig(
        num_ants=5,
        num_iterations=4,
        repeated_seeds=[10, 11, 12],
        sensitivity_seeds=[20, 21],
    )
    runs_no = run_repeated_aco(graph, "mini", cfg.repeated_seeds, use_2opt=False, config=cfg)
    runs_yes = run_repeated_aco(graph, "mini", cfg.repeated_seeds, use_2opt=True, config=cfg)

    assert len(runs_no) == 3
    assert len(runs_yes) == 3

    summary = summarize_aco_runs(runs_yes, optimal_length=runs_yes[0]["length"])
    assert summary["num_runs"] == 3
    assert summary["best_length"] <= summary["mean_length"] <= summary["worst_length"]
    assert summary["best_gap_pct"] is not None

    comp = compare_two_opt(runs_no, runs_yes)
    assert comp["paired_runs"] == 3
    assert comp["aco_2opt_mean"] <= comp["aco_mean"] + 1e-9

    conv = aggregate_convergence(runs_yes)
    assert len(conv) == 4
    assert conv[0]["iteration"] == 1
    assert conv[-1]["best_so_far_mean"] <= conv[0]["best_so_far_mean"] + 1e-12


def test_run_baselines_and_sensitivity() -> None:
    g = _make_graph("small", 6, seed=42)
    baselines = run_baselines({"small": g})
    algos = {b["algorithm"] for b in baselines}
    assert {"brute_force", "held_karp", "nearest_neighbour", "nearest_neighbour_multistart"} == algos

    cfg = ExperimentConfig(num_ants=4, num_iterations=3)
    raw, summary = run_sensitivity_analysis(
        g,
        seeds=[1, 2],
        config=cfg,
        param_grid={"alpha": [0.5, 1.0], "rho": [0.2, 0.5]},
    )
    assert len(raw) == 8
    assert len(summary) == 4


def test_run_all_experiments_end_to_end(tmp_path: Path) -> None:
    data_dir = tmp_path / "data"
    results_dir = tmp_path / "results"
    data_dir.mkdir()

    for idx, name in enumerate(("instance_a", "instance_b", "instance_c", "instance_d")):
        blocked = [(1, 3)] if name == "instance_d" else []
        g = _make_graph(name, 6, seed=500 + idx, blocked=blocked)
        save_instance(g, data_dir / f"{name}.json")

    cfg = ExperimentConfig(
        num_ants=4,
        num_iterations=3,
        repeated_seeds=[100, 101],
        sensitivity_seeds=[200, 201],
    )
    out = run_all_experiments(data_dir, results_dir, config=cfg)

    expected_files = [
        "baselines_summary.csv",
        "baselines_summary.json",
        "aco_summary.csv",
        "aco_summary.json",
        "two_opt_comparison.csv",
        "two_opt_comparison.json",
        "convergence_histories.csv",
        "convergence_histories.json",
        "sensitivity_runs.csv",
        "sensitivity_summary.csv",
        "sensitivity_results.json",
        "instance_d_comparison.csv",
        "instance_d_comparison.json",
        "instance_a_runs.csv",
        "instance_a_runs.json",
        "instance_b_runs.csv",
        "instance_b_runs.json",
        "instance_c_runs.csv",
        "instance_c_runs.json",
        "instance_d_runs.csv",
        "instance_d_runs.json",
    ]
    for fname in expected_files:
        fpath = results_dir / fname
        assert fpath.is_file() and fpath.stat().st_size > 0, f"Missing {fname}"

    loaded = json.loads((results_dir / "aco_summary.json").read_text(encoding="utf-8"))
    assert len(loaded) == len(out["aco_summary"]) == 8
