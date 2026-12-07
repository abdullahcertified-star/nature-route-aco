"""CLI runner for PHASE_05 controlled experiments and sensitivity analysis."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from natureroute.experiments import ExperimentConfig, run_all_experiments  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run NatureRoute ACO controlled experiments and sensitivity analysis."
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=ROOT / "data",
        help="Directory containing instance_{a,b,c,d}.json.",
    )
    parser.add_argument(
        "--results-dir",
        type=Path,
        default=ROOT / "results",
        help="Directory where raw CSV/JSON results will be written.",
    )
    parser.add_argument(
        "--num-ants",
        type=int,
        default=20,
        help="Colony size m (default: 20).",
    )
    parser.add_argument(
        "--num-iterations",
        type=int,
        default=30,
        help="Iterations T per run (default: 30).",
    )
    args = parser.parse_args()

    cfg = ExperimentConfig(
        num_ants=args.num_ants,
        num_iterations=args.num_iterations,
    )
    t0 = time.perf_counter()
    summary = run_all_experiments(args.data_dir, args.results_dir, config=cfg)
    elapsed = time.perf_counter() - t0

    print(f"Completed all experiments in {elapsed:.2f}s -> {args.results_dir}")
    for row in summary["aco_summary"]:
        mode = "ACO+2opt" if row["use_2opt"] else "ACO"
        gap = (
            f", gap={row['mean_gap_pct']:.4f}%"
            if row["mean_gap_pct"] is not None
            else ""
        )
        print(
            f"  {row['instance']} [{mode}]: best={row['best_length']:.6f}, "
            f"mean={row['mean_length']:.6f}, worst={row['worst_length']:.6f}, "
            f"std={row['std_length']:.6f}, mean_t={row['mean_runtime_seconds']:.4f}s{gap}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
