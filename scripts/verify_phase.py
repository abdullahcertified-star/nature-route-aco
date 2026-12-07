"""Phase gate verification script for NatureRoute ACO."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VENV_PYTHON = ROOT / ".venv" / "Scripts" / "python.exe"
VENV_PYTEST = ROOT / ".venv" / "Scripts" / "pytest.exe"

PHASES = [f"PHASE_{i:02d}" for i in range(1, 10)]


def _check_paths(paths: list[tuple[str, bool]]) -> list[str]:
    """Return error messages for any missing file or directory."""
    errors: list[str] = []
    for rel_path, is_dir in paths:
        target = ROOT / rel_path
        if is_dir:
            if not target.is_dir():
                errors.append(f"Missing directory: {rel_path}")
        else:
            if not target.is_file() or target.stat().st_size == 0:
                errors.append(f"Missing or empty file: {rel_path}")
    return errors


def verify_phase_01() -> tuple[bool, list[str]]:
    """Verify PHASE_01 deliverables and acceptance criteria."""
    errors: list[str] = []

    required_paths = [
        (".venv", True),
        (".venv/Scripts/python.exe", False),
        ("requirements.txt", False),
        (".gitignore", False),
        ("WORKFLOW_STATE.md", False),
        ("WORKFLOW_LOG.md", False),
        ("PHASE_REPORTS", True),
        ("scripts/verify_phase.py", False),
        ("docs/requirements_traceability.md", False),
        ("docs/acceptance_criteria.md", False),
        ("docs/architecture.md", False),
        ("docs/theory_foundation.md", False),
        ("docs/references.bib", False),
        ("src/natureroute/__init__.py", False),
        ("src/natureroute/baselines/__init__.py", False),
        ("tests", True),
    ]
    errors.extend(_check_paths(required_paths))

    if VENV_PYTHON.is_file():
        import_cmd = [
            str(VENV_PYTHON),
            "-c",
            "import numpy, matplotlib, pytest, docx, pptx; print('IMPORTS_OK')",
        ]
        res = subprocess.run(import_cmd, capture_output=True, text=True, cwd=ROOT)
        if res.returncode != 0 or "IMPORTS_OK" not in res.stdout:
            errors.append(
                f"Virtualenv import check failed: {res.stderr.strip() or res.stdout.strip()}"
            )
    else:
        errors.append("Cannot run import check: .venv/Scripts/python.exe not found.")

    if VENV_PYTEST.is_file():
        env = os.environ.copy()
        env["PYTHONPATH"] = str(ROOT / "src")
        res = subprocess.run(
            [str(VENV_PYTEST), "-q"],
            capture_output=True,
            text=True,
            cwd=ROOT,
            env=env,
        )
        if res.returncode != 0:
            errors.append(
                f"Pytest failed:\n{res.stdout.strip()}\n{res.stderr.strip()}"
            )
    else:
        errors.append("Cannot run pytest: .venv/Scripts/pytest.exe not found.")

    return len(errors) == 0, errors


def verify_phase_02() -> tuple[bool, list[str]]:
    """Verify PHASE_02 deliverables and acceptance criteria."""
    errors: list[str] = []

    required_paths = [
        ("src/natureroute/dataset.py", False),
        ("src/natureroute/graph.py", False),
        ("src/natureroute/tour.py", False),
        ("data/instance_a.json", False),
        ("data/instance_b.json", False),
        ("data/instance_c.json", False),
        ("data/instance_d.json", False),
        ("docs/dataset_specification.md", False),
        ("docs/tour_validation.md", False),
        ("tests/test_dataset.py", False),
        ("tests/test_tour.py", False),
    ]
    errors.extend(_check_paths(required_paths))

    if VENV_PYTEST.is_file():
        env = os.environ.copy()
        env["PYTHONPATH"] = str(ROOT / "src")
        res = subprocess.run(
            [
                str(VENV_PYTEST),
                "-q",
                "tests/test_dataset.py",
                "tests/test_tour.py",
            ],
            capture_output=True,
            text=True,
            cwd=ROOT,
            env=env,
        )
        if res.returncode != 0:
            errors.append(
                f"PHASE_02 pytest failed:\n{res.stdout.strip()}\n{res.stderr.strip()}"
            )
    else:
        errors.append("Cannot run pytest: .venv/Scripts/pytest.exe not found.")

    return len(errors) == 0, errors


def verify_phase_03() -> tuple[bool, list[str]]:
    """Verify PHASE_03 deliverables and acceptance criteria."""
    errors: list[str] = []

    required_paths = [
        ("src/natureroute/baselines/brute_force.py", False),
        ("src/natureroute/baselines/held_karp.py", False),
        ("src/natureroute/baselines/nearest_neighbour.py", False),
        ("docs/brute_force.md", False),
        ("docs/held_karp.md", False),
        ("docs/nearest_neighbour.md", False),
        ("tests/test_baselines.py", False),
    ]
    errors.extend(_check_paths(required_paths))

    if VENV_PYTEST.is_file():
        env = os.environ.copy()
        env["PYTHONPATH"] = str(ROOT / "src")
        res = subprocess.run(
            [str(VENV_PYTEST), "-q", "tests/test_baselines.py"],
            capture_output=True,
            text=True,
            cwd=ROOT,
            env=env,
        )
        if res.returncode != 0:
            errors.append(
                f"PHASE_03 pytest failed:\n{res.stdout.strip()}\n{res.stderr.strip()}"
            )
    else:
        errors.append("Cannot run pytest: .venv/Scripts/pytest.exe not found.")

    return len(errors) == 0, errors


def verify_phase_04() -> tuple[bool, list[str]]:
    """Verify PHASE_04 deliverables and acceptance criteria."""
    errors: list[str] = []

    required_paths = [
        ("src/natureroute/aco.py", False),
        ("src/natureroute/local_search.py", False),
        ("docs/aco_methodology.md", False),
        ("docs/individual_extension.md", False),
        ("tests/test_aco.py", False),
    ]
    errors.extend(_check_paths(required_paths))

    if VENV_PYTEST.is_file():
        env = os.environ.copy()
        env["PYTHONPATH"] = str(ROOT / "src")
        res = subprocess.run(
            [str(VENV_PYTEST), "-q", "tests/test_aco.py"],
            capture_output=True,
            text=True,
            cwd=ROOT,
            env=env,
        )
        if res.returncode != 0:
            errors.append(
                f"PHASE_04 pytest failed:\n{res.stdout.strip()}\n{res.stderr.strip()}"
            )
    else:
        errors.append("Cannot run pytest: .venv/Scripts/pytest.exe not found.")

    return len(errors) == 0, errors


def verify_phase_05() -> tuple[bool, list[str]]:
    """Verify PHASE_05 deliverables and acceptance criteria."""
    import csv
    import json

    errors: list[str] = []

    required_paths = [
        ("src/natureroute/experiments.py", False),
        ("scripts/run_experiments.py", False),
        ("docs/experiment_plan.md", False),
        ("docs/experimental_results.md", False),
        ("tests/test_experiments.py", False),
        ("results", True),
        ("results/baselines_summary.csv", False),
        ("results/baselines_summary.json", False),
        ("results/aco_summary.csv", False),
        ("results/aco_summary.json", False),
        ("results/two_opt_comparison.csv", False),
        ("results/two_opt_comparison.json", False),
        ("results/convergence_histories.csv", False),
        ("results/convergence_histories.json", False),
        ("results/sensitivity_runs.csv", False),
        ("results/sensitivity_summary.csv", False),
        ("results/sensitivity_results.json", False),
        ("results/instance_d_comparison.csv", False),
        ("results/instance_d_comparison.json", False),
        ("results/instance_a_runs.csv", False),
        ("results/instance_a_runs.json", False),
        ("results/instance_b_runs.csv", False),
        ("results/instance_b_runs.json", False),
        ("results/instance_c_runs.csv", False),
        ("results/instance_c_runs.json", False),
        ("results/instance_d_runs.csv", False),
        ("results/instance_d_runs.json", False),
    ]
    errors.extend(_check_paths(required_paths))

    aco_summary_path = ROOT / "results/aco_summary.json"
    if aco_summary_path.is_file():
        aco_summary = json.loads(aco_summary_path.read_text(encoding="utf-8"))
        for inst in ("instance_b", "instance_c"):
            matches = [r for r in aco_summary if r.get("instance") == inst]
            if not matches or any(r.get("num_runs", 0) < 20 for r in matches):
                errors.append(f"{inst} must have >= 20 independent ACO runs.")

    sens_path = ROOT / "results/sensitivity_summary.csv"
    if sens_path.is_file():
        with sens_path.open("r", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        by_param: dict[str, set[str]] = {}
        for row in rows:
            by_param.setdefault(row["parameter"], set()).add(row["value"])
        if len(by_param) < 2 or any(len(vals) < 3 for vals in by_param.values()):
            errors.append(
                "Sensitivity analysis must test >= 2 parameters with >= 3 values each."
            )

    if VENV_PYTEST.is_file():
        env = os.environ.copy()
        env["PYTHONPATH"] = str(ROOT / "src")
        res = subprocess.run(
            [str(VENV_PYTEST), "-q", "tests/test_experiments.py"],
            capture_output=True,
            text=True,
            cwd=ROOT,
            env=env,
        )
        if res.returncode != 0:
            errors.append(
                f"PHASE_05 pytest failed:\n{res.stdout.strip()}\n{res.stderr.strip()}"
            )
    else:
        errors.append("Cannot run pytest: .venv/Scripts/pytest.exe not found.")

    return len(errors) == 0, errors


def verify_phase_06() -> tuple[bool, list[str]]:
    """Verify PHASE_06 deliverables and acceptance criteria."""
    errors: list[str] = []

    stems = [
        "01_campus_graph",
        "02_best_routes",
        "03_aco_convergence",
        "04_runtime_comparison",
        "05_tour_length_comparison",
        "06_repeated_run_boxplots",
        "07_parameter_sensitivity",
        "08_instance_d_blocked_roads",
    ]
    required_paths: list[tuple[str, bool]] = [
        ("scripts/generate_plots.py", False),
        ("docs/visualization_notes.md", False),
        ("figures", True),
    ]
    for stem in stems:
        required_paths.append((f"figures/{stem}.png", False))
        required_paths.append((f"figures/{stem}.pdf", False))

    errors.extend(_check_paths(required_paths))

    gen_script = ROOT / "scripts/generate_plots.py"
    if gen_script.is_file():
        src_text = gen_script.read_text(encoding="utf-8")
        if "natureroute" in src_text:
            errors.append(
                "scripts/generate_plots.py must read only from data/ and results/, not import natureroute."
            )

    return len(errors) == 0, errors


def verify_phase_07() -> tuple[bool, list[str]]:
    """Verify PHASE_07 deliverables and acceptance criteria."""
    errors: list[str] = []

    required_paths = [
        ("docs/complexity_analysis.md", False),
        ("docs/analysis_questions.md", False),
        ("docs/pseudocode_and_flowcharts.md", False),
        ("docs/hand_trace_5city.md", False),
        ("scripts/verify_hand_trace.py", False),
    ]
    errors.extend(_check_paths(required_paths))

    if VENV_PYTHON.is_file():
        env = os.environ.copy()
        env["PYTHONPATH"] = str(ROOT / "src")
        res = subprocess.run(
            [str(VENV_PYTHON), "scripts/verify_hand_trace.py"],
            capture_output=True,
            text=True,
            cwd=ROOT,
            env=env,
        )
        if res.returncode != 0 or "[VERIFIED]" not in res.stdout:
            errors.append(
                f"Hand trace verification failed:\n{res.stdout.strip()}\n{res.stderr.strip()}"
            )
    else:
        errors.append("Cannot run hand trace verifier: .venv/Scripts/python.exe not found.")

    return len(errors) == 0, errors


def verify_phase_08() -> tuple[bool, list[str]]:
    """Verify PHASE_08 deliverables and acceptance criteria."""
    errors: list[str] = []

    required_paths = [
        ("scripts/build_report.py", False),
        ("scripts/build_presentation.py", False),
        ("deliverables/NatureRoute_Academic_Report.docx", False),
        ("deliverables/NatureRoute_Presentation.pptx", False),
        ("docs/report_qa_checklist.md", False),
    ]
    errors.extend(_check_paths(required_paths))

    if VENV_PYTHON.is_file():
        check_cmd = [
            str(VENV_PYTHON),
            "-c",
            (
                "import docx, pptx; "
                "d = docx.Document('deliverables/NatureRoute_Academic_Report.docx'); "
                "p = pptx.Presentation('deliverables/NatureRoute_Presentation.pptx'); "
                "assert len(d.paragraphs) > 20 and len(d.tables) >= 5; "
                "assert 8 <= len(p.slides) <= 10; "
                "print(f'OFFICE_OK paragraphs={len(d.paragraphs)} tables={len(d.tables)} slides={len(p.slides)}')"
            ),
        ]
        res = subprocess.run(check_cmd, capture_output=True, text=True, cwd=ROOT)
        if res.returncode != 0 or "OFFICE_OK" not in res.stdout:
            errors.append(
                f"Office deliverable structural check failed:\n{res.stdout.strip()}\n{res.stderr.strip()}"
            )
    else:
        errors.append("Cannot verify deliverables: .venv/Scripts/python.exe not found.")

    return len(errors) == 0, errors


def verify_phase_09() -> tuple[bool, list[str]]:
    """Verify PHASE_09 deliverables and repository readiness."""
    errors: list[str] = []

    required_paths = [
        ("README.md", False),
        ("LICENSE", False),
        ("PHASE_REPORTS/final_qa_audit.md", False),
        ("PHASE_REPORTS/phase_09.md", False),
        ("WORKFLOW_STATE.md", False),
        ("WORKFLOW_LOG.md", False),
    ]
    errors.extend(_check_paths(required_paths))

    git_res = subprocess.run(
        ["git", "status", "--porcelain"],
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    if git_res.returncode != 0:
        errors.append(f"git status failed: {git_res.stderr.strip()}")
    else:
        forbidden_fragments = (".venv/", "__pycache__/", ".pytest_cache/", ".pyc")
        for line in git_res.stdout.splitlines():
            if any(frag in line for frag in forbidden_fragments):
                errors.append(f"Unwanted artifact visible in git status: {line}")

    return len(errors) == 0, errors


VERIFIERS = {
    "PHASE_01": verify_phase_01,
    "PHASE_02": verify_phase_02,
    "PHASE_03": verify_phase_03,
    "PHASE_04": verify_phase_04,
    "PHASE_05": verify_phase_05,
    "PHASE_06": verify_phase_06,
    "PHASE_07": verify_phase_07,
    "PHASE_08": verify_phase_08,
    "PHASE_09": verify_phase_09,
}


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify deliverables for NatureRoute ACO phases."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--phase", choices=PHASES, help="Specific phase to verify.")
    group.add_argument("--all", action="store_true", help="Verify all phases.")
    args = parser.parse_args()

    targets = PHASES if args.all else [args.phase]
    all_ok = True

    for phase in targets:
        ok, messages = VERIFIERS[phase]()
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {phase}")
        for msg in messages:
            print(f"  - {msg}")
        if not ok:
            all_ok = False

    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
