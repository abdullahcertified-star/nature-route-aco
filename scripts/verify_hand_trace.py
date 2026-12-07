"""Verify every arithmetic step of the 5-city ACO hand trace (docs/hand_trace_5city.md)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from natureroute.aco import solve_aco  # noqa: E402
from natureroute.graph import TSPGraph, build_euclidean_distance_matrix  # noqa: E402

CITIES = ["A", "B", "C", "D", "E"]
COORDS = np.array(
    [
        [0.0, 0.0],  # A (0)
        [3.0, 0.0],  # B (1)
        [3.0, 4.0],  # C (2)
        [0.0, 4.0],  # D (3)
        [6.0, 4.0],  # E (4)
    ],
    dtype=np.float64,
)

ALPHA = 1.0
BETA = 2.0
RHO = 0.5
Q = 100.0
TAU_0 = 1.0
NUM_ANTS = 3
SEED = 4014


def build_5city_graph() -> TSPGraph:
    """Construct the 5-city (A, B, C, D, E) Euclidean TSPGraph."""
    dist = build_euclidean_distance_matrix(COORDS)
    return TSPGraph(
        name="hand_trace_5city",
        coordinates=COORDS,
        distance_matrix=dist,
        blocked_edges=frozenset(),
    )


def verify_hand_trace(*, verbose: bool = True) -> None:
    """Independently step through 1 iteration of Ant System and match solve_aco."""
    graph = build_5city_graph()
    n = graph.num_cities
    dist = graph.distance_matrix

    # 1. Verify distance matrix and heuristic matrix eta = 1 / d
    eta = np.zeros((n, n), dtype=np.float64)
    for i in range(n):
        for j in range(n):
            if i != j:
                expected_d = math.hypot(
                    COORDS[i, 0] - COORDS[j, 0], COORDS[i, 1] - COORDS[j, 1]
                )
                assert math.isclose(dist[i, j], expected_d, rel_tol=1e-12, abs_tol=1e-12)
                eta[i, j] = 1.0 / dist[i, j]

    # 2. Initialize pheromone matrix tau = TAU_0 on off-diagonal edges
    tau = np.full((n, n), TAU_0, dtype=np.float64)
    np.fill_diagonal(tau, 0.0)

    if verbose:
        print("=== 5-City Distance Matrix ===")
        for i in range(n):
            row = " ".join(f"{dist[i, j]:9.6f}" for j in range(n))
            print(f"{CITIES[i]}: {row}")
        print("\n=== Heuristic Matrix eta = 1 / d ===")
        for i in range(n):
            row = " ".join(f"{eta[i, j]:9.6f}" for j in range(n))
            print(f"{CITIES[i]}: {row}")

    # 3. Step-by-step ant construction using the exact same PCG64 RNG stream as solve_aco
    rng = np.random.default_rng(SEED)
    ant_tours: list[tuple[list[int], float]] = []

    for ant_idx in range(1, NUM_ANTS + 1):
        origin = int(rng.integers(0, n))
        visited = [False] * n
        visited[origin] = True
        tour = [origin]
        current = origin

        if verbose:
            print(f"\n--- Ant {ant_idx}: Start at {CITIES[origin]} (index {origin}) ---")

        for step in range(1, n):
            candidates = [j for j in range(n) if not visited[j]]
            weights = [
                (tau[current, j] ** ALPHA) * (eta[current, j] ** BETA)
                for j in candidates
            ]
            total_w = sum(weights)
            probs = [w / total_w for w in weights]
            u = float(rng.random())
            threshold = u * total_w

            cumulative = 0.0
            chosen = candidates[-1]
            for c_city, w in zip(candidates, weights):
                cumulative += w
                if cumulative >= threshold:
                    chosen = c_city
                    break

            if verbose:
                cand_str = ", ".join(
                    f"{CITIES[c]}(w={w:.6f}, p={p:.6f})"
                    for c, w, p in zip(candidates, weights, probs)
                )
                print(
                    f"  Step {step} at {CITIES[current]}: [{cand_str}] | "
                    f"sum_w={total_w:.6f}, u={u:.6f}, thresh={threshold:.6f} -> {CITIES[chosen]}"
                )

            visited[chosen] = True
            tour.append(chosen)
            current = chosen

        tour.append(origin)
        length = sum(float(dist[tour[k], tour[k + 1]]) for k in range(n))
        ant_tours.append((tour, length))
        if verbose:
            tour_names = " -> ".join(CITIES[c] for c in tour)
            print(f"  Completed Tour: {tour_names} | Length L_{ant_idx} = {length:.6f}")

    # 4. Pheromone evaporation: tau <- (1 - rho) * tau
    tau_evap = np.zeros_like(tau)
    for i in range(n):
        for j in range(n):
            if i != j:
                tau_evap[i, j] = (1.0 - RHO) * tau[i, j]
                assert math.isclose(tau_evap[i, j], 0.5, rel_tol=1e-12)

    # 5. Pheromone deposit: delta = Q / L_k
    tau_after = tau_evap.copy()
    deposits: list[float] = []
    for ant_idx, (tour, length) in enumerate(ant_tours, start=1):
        dep = Q / length
        deposits.append(dep)
        if verbose:
            print(
                f"\nAnt {ant_idx} deposit: Q / L_{ant_idx} = {Q:.1f} / {length:.6f} = {dep:.6f}"
            )
        for idx in range(n):
            u_city, v_city = tour[idx], tour[idx + 1]
            tau_after[u_city, v_city] += dep
            tau_after[v_city, u_city] += dep

    if verbose:
        print("\n=== Updated Pheromone Matrix tau(t=1) ===")
        for i in range(n):
            row = " ".join(f"{tau_after[i, j]:9.6f}" for j in range(n))
            print(f"{CITIES[i]}: {row}")

    # 6. Cross-check against actual solve_aco implementation
    res = solve_aco(
        graph,
        num_ants=NUM_ANTS,
        num_iterations=1,
        alpha=ALPHA,
        beta=BETA,
        rho=RHO,
        q=Q,
        tau_0=TAU_0,
        use_2opt=False,
        seed=SEED,
    )

    best_hand_tour, best_hand_len = min(ant_tours, key=lambda x: x[1])
    assert res.tour == best_hand_tour, f"Tour mismatch: {res.tour} != {best_hand_tour}"
    assert math.isclose(res.length, best_hand_len, rel_tol=1e-12, abs_tol=1e-12), (
        f"Length mismatch: {res.length} != {best_hand_len}"
    )
    assert res.iteration_feasible_counts == [NUM_ANTS]

    if verbose:
        best_names = " -> ".join(CITIES[c] for c in res.tour)
        print(f"\n[VERIFIED] solve_aco matches hand trace: {best_names} (L = {res.length:.6f})")


if __name__ == "__main__":
    verify_hand_trace(verbose=True)
