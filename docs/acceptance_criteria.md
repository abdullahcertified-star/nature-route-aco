# Acceptance Criteria

## PHASE_01: Setup, Requirements, Architecture & Theory Foundation
- **AC-01.1**: `.venv\` exists and `.venv\Scripts\python.exe` cleanly imports `numpy`, `matplotlib`, `pytest`, `docx`, and `pptx`.
- **AC-01.2**: `requirements.txt` and `.gitignore` exist at the repository root.
- **AC-01.3**: `WORKFLOW_STATE.md`, `WORKFLOW_LOG.md`, `PHASE_REPORTS/`, and `scripts/verify_phase.py` exist.
- **AC-01.4**: `scripts/verify_phase.py` supports `--phase PHASE_01` through `--phase PHASE_09` and `--all`, and `scripts/verify_phase.py --phase PHASE_01` exits with code `0`.
- **AC-01.5**: `docs/requirements_traceability.md`, `docs/acceptance_criteria.md`, `docs/architecture.md`, `docs/theory_foundation.md`, and `docs/references.bib` exist and contain no fabricated results or citations.
- **AC-01.6**: `src/natureroute/__init__.py`, `src/natureroute/baselines/__init__.py`, and `tests/` exist and `pytest` passes.

## Subsequent Phases (PHASE_02 – PHASE_09)
Acceptance criteria for phases 02 through 09 will be refined and verified incrementally as each phase is executed via `scripts/verify_phase.py`.
