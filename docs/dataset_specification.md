# Dataset Specification (Instances A–D)

## 1. Reproducibility & RNG Policy
- **Confirmed Seed**: `4014` (`DEFAULT_SEED = 4014` in `natureroute.dataset`).
- **PRNG**: `numpy.random.default_rng(4014)` (`PCG64` bit generator).
- **Spatial Domain**: Continuous 2D Euclidean grid $[0.0, 100.0) \times [0.0, 100.0)$, sampled via `rng.uniform(0.0, 100.0, size=(n, 2))`.

## 2. Floating-Point & Distance Matrix Policy
- **Coordinate Precision**: IEEE-754 `float64`.
- **Distance Metric**: Euclidean 2D distance:
  $$d(i, j) = \sqrt{(x_i - x_j)^2 + (y_i - y_j)^2}$$
  computed via `numpy.hypot` in `float64`.
- **Symmetry & Zero Diagonal**: `distance_matrix` is explicitly symmetrized via `0.5 * (dist + dist.T)` with `0.0` on the main diagonal.
- **No Premature Rounding**: Full `float64` precision is preserved in both memory and JSON serialization; downstream equality checks use `math.isclose(..., rel_tol=1e-9, abs_tol=1e-12)`.

## 3. Benchmark Instances

| Instance | File | Cities ($n$) | Blocked Edges | Purpose |
| :--- | :--- | :---: | :---: | :--- |
| **Instance A** | `data/instance_a.json` | 9 | 0 | Exact ground-truth optimality verification (Held-Karp) |
| **Instance B** | `data/instance_b.json` | 28 | 0 | Medium-scale heuristic & ACO comparison |
| **Instance C** | `data/instance_c.json` | 75 | 0 | Large-scale scalability & convergence benchmark |
| **Instance D** | `data/instance_d.json` | 28 | 3 | Constrained routing variant of Instance B |

### Instance D Blocked Edge Selection
- Instance D reuses the exact coordinates and distance matrix of Instance B (`n = 28`).
- To guarantee that valid Hamiltonian tours still exist, the canonical cycle `[0, 1, ..., 27, 0]` is excluded from blocking candidates.
- Among all remaining undirected edges `(u, v)` (`u < v`), the **3 shortest edges** (tie-broken lexicographically by `(u, v)`) are marked as blocked: `(1, 24)`, `(10, 22)`, and `(17, 24)`.
- Blocking short non-cycle edges ensures the constraint is non-trivial for greedy/ACO solvers while preserving feasibility.

## 4. JSON Schema
Each `data/instance_*.json` file stores:
- `name`: Instance identifier (`"instance_a"`, `"instance_b"`, `"instance_c"`, `"instance_d"`).
- `num_cities`: Integer city count $n$.
- `coordinates`: $n \times 2$ list of `[x, y]` `float64` coordinates.
- `distance_matrix`: $n \times n$ symmetric list of `float64` distances.
- `blocked_edges`: Sorted list of `[u, v]` (`u < v`) integer pairs.
- `metadata`: Dictionary recording `seed`, `rng`, `grid_bounds`, `distance_metric`, `floating_point_policy`, and `blocked_edge_count`.
