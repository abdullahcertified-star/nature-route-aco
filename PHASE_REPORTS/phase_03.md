# Phase 03 Report: Exact & Heuristic Baselines

- **Phase**: `PHASE_03`
- **Status**: Completed
- **Timestamp**: `2026-12-08T00:17:00+05:00`

## Summary of Deliverables
1. **Baseline Solver Modules**:
   - [src/natureroute/baselines/\_\_init\_\_.py](file:///D:/CCP%20aLGO/nature-route-aco/src/natureroute/baselines/__init__.py): Shared `BaselineResult` dataclass, `NoValidTourError`, and public baseline exports.
   - [src/natureroute/baselines/brute_force.py](file:///D:/CCP%20aLGO/nature-route-aco/src/natureroute/baselines/brute_force.py): `solve_brute_force` with fixed origin `0`, reverse-duplicate symmetry pruning (`perm[0] <= perm[-1]`), blocked-edge handling, and `n <= 12` guard (`MAX_BRUTE_FORCE_CITIES = 12`).
   - [src/natureroute/baselines/held_karp.py](file:///D:/CCP%20aLGO/nature-route-aco/src/natureroute/baselines/held_karp.py): `solve_held_karp` bitmask DP ($O(n^2 2^n)$ time, $O(n 2^n)$ space) with `int32` parent reconstruction, blocked-edge handling, and `n <= 20` guard (`MAX_HELD_KARP_CITIES = 20`).
   - [src/natureroute/baselines/nearest_neighbour.py](file:///D:/CCP%20aLGO/nature-route-aco/src/natureroute/baselines/nearest_neighbour.py): `solve_nearest_neighbour` and `solve_nearest_neighbour_multistart` respecting blocked edges and checking return-edge feasibility.
2. **Documentation**:
   - [docs/brute_force.md](file:///D:/CCP%20aLGO/nature-route-aco/docs/brute_force.md)
   - [docs/held_karp.md](file:///D:/CCP%20aLGO/nature-route-aco/docs/held_karp.md)
   - [docs/nearest_neighbour.md](file:///D:/CCP%20aLGO/nature-route-aco/docs/nearest_neighbour.md)
3. **Tests & Phase Gate**:
   - [tests/test_baselines.py](file:///D:/CCP%20aLGO/nature-route-aco/tests/test_baselines.py)
   - Updated [scripts/verify_phase.py](file:///D:/CCP%20aLGO/nature-route-aco/scripts/verify_phase.py) with `verify_phase_03`.

## Observed Baseline Metrics (Benchmark Instances)
- **Instance A (`n = 9`)**:
  - Brute Force: length `292.613601` (`20,160` permutations evaluated, tour `[0, 3, 6, 7, 2, 5, 1, 4, 8, 0]`)
  - Held-Karp: length `292.613601` (`2,048` DP states, tour `[0, 8, 4, 1, 5, 2, 7, 6, 3, 0]`, exact reverse)
  - Nearest Neighbour (`start_city=0`): length `337.823150`; Multi-start NN: length `308.577020` (`best_start_city=2`)
- **Instance B (`n = 28`)**: NN(`0`) = `477.295405`, Multi-start NN = `443.796299` (`best_start_city=11`)
- **Instance C (`n = 75`)**: NN(`0`) = `761.673886`, Multi-start NN = `747.144257` (`best_start_city=34`)
- **Instance D (`n = 28`, 3 blocked edges)**: NN(`0`) = `488.190689`, Multi-start NN = `458.516674` (`best_start_city=21`)

## Verification Results
- `.venv\Scripts\pytest.exe -v tests`: **26 passed in 0.60s** (13 new tests in `tests/test_baselines.py` + 13 existing tests).
- `.venv\Scripts\python.exe scripts\verify_phase.py --phase PHASE_03`: **`[PASS] PHASE_03`**.
