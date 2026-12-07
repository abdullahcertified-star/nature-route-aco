# Phase 04 Report: Core ACO & Individual Extension (2-opt)

- **Phase**: `PHASE_04`
- **Status**: Completed
- **Timestamp**: `2026-12-08T00:20:00+05:00`

## Summary of Deliverables
1. **Core ACO & Local Search Modules**:
   - [src/natureroute/aco.py](file:///D:/CCP%20aLGO/nature-route-aco/src/natureroute/aco.py): Discrete Ant System (`solve_aco`, `ACOResult`) implemented from scratch with pheromone matrix $\tau$, visibility $\eta = 1/d$, hyperparameters $\alpha, \beta, \rho, Q, \tau_0$, roulette-wheel selection, zero-distance & zero/overflow probability-total guards, blocked-edge handling, explicit `numpy.random.default_rng(seed)`, iteration-by-iteration `best_so_far_history` and `iteration_best_history`, and `use_2opt=True` integration.
   - [src/natureroute/local_search.py](file:///D:/CCP%20aLGO/nature-route-aco/src/natureroute/local_search.py): Blocked-edge-aware first-improvement 2-opt local search (`two_opt`, `TwoOptResult`) preserving tour validity.
   - [src/natureroute/\_\_init\_\_.py](file:///D:/CCP%20aLGO/nature-route-aco/src/natureroute/__init__.py): Exported `ACOResult`, `solve_aco`, `TwoOptResult`, and `two_opt`.
2. **Documentation**:
   - [docs/aco_methodology.md](file:///D:/CCP%20aLGO/nature-route-aco/docs/aco_methodology.md)
   - [docs/individual_extension.md](file:///D:/CCP%20aLGO/nature-route-aco/docs/individual_extension.md)
3. **Tests & Phase Gate**:
   - [tests/test_aco.py](file:///D:/CCP%20aLGO/nature-route-aco/tests/test_aco.py)
   - Updated [scripts/verify_phase.py](file:///D:/CCP%20aLGO/nature-route-aco/scripts/verify_phase.py) with `verify_phase_04`.

## Observed ACO Smoke Benchmarks (`seed=4014`, `num_ants=min(n, 20)`)
- **Instance A (`n = 9`, 30 iterations)**:
  - `use_2opt=False`: length `292.613601` in `0.0380s` (matches Held-Karp optimum `292.613601`)
  - `use_2opt=True`: length `292.613601` in `0.0305s`
- **Instance B (`n = 28`, 30 iterations)**:
  - `use_2opt=False`: length `393.129315` in `0.2618s`
  - `use_2opt=True`: length `392.137619` in `0.8029s`
- **Instance C (`n = 75`, 15 iterations)**:
  - `use_2opt=False`: length `821.430786` in `0.8505s`
  - `use_2opt=True`: length `665.289713` in `3.8908s`
- **Instance D (`n = 28`, 3 blocked edges, 30 iterations)**:
  - `use_2opt=False`: length `435.113263` in `0.2675s`
  - `use_2opt=True`: length `422.555699` in `0.9634s`

## Verification Results
- `.venv\Scripts\pytest.exe -v tests`: **39 passed in 1.83s** (13 new tests in `tests/test_aco.py` + 26 existing tests).
- `.venv\Scripts\python.exe scripts\verify_phase.py --phase PHASE_04`: **`[PASS] PHASE_04`**.
