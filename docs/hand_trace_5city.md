# 5-City Ant Colony Optimization Hand Trace (`PHASE_07`)

This document presents a complete, arithmetic-verified 1-iteration hand trace of the **Ant System** algorithm (`solve_aco` in `src/natureroute/aco.py`) on a 5-city Euclidean TSP instance (`A, B, C, D, E`). Every calculation below is independently verified by [verify_hand_trace.py](../scripts/verify_hand_trace.py) and cross-checked against `solve_aco(..., seed=4014)`.

---

## 1. Problem Instance & Hyperparameters

### City Coordinates
| City | Index | $(x, y)$ |
| :---: | :---: | :---: |
| **A** | `0` | `(0.0, 0.0)` |
| **B** | `1` | `(3.0, 0.0)` |
| **C** | `2` | `(3.0, 4.0)` |
| **D** | `3` | `(0.0, 4.0)` |
| **E** | `4` | `(6.0, 4.0)` |

### ACO Hyperparameters
- Colony size: $m = 3$ ants (`num_ants = 3`)
- Iterations: $T = 1$ (`num_iterations = 1`)
- Pheromone exponent: $\alpha = 1.0$
- Heuristic exponent: $\beta = 2.0$
- Evaporation rate: $\rho = 0.5$ (so retention factor $1 - \rho = 0.5$)
- Deposit constant: $Q = 100.0$
- Initial pheromone: $\tau_0 = 1.0$ on all off-diagonal unblocked edges
- Local search: `use_2opt = False`
- RNG seed: `seed = 4014` (`numpy.random.default_rng(4014)`)

---

## 2. Distance Matrix $D$ and Heuristic Matrix $\eta = 1/D$

### Euclidean Distance Matrix $d_{ij}$
$$d_{AE} = \sqrt{(6-0)^2 + (4-0)^2} = \sqrt{52} \approx 7.211103$$

| | **A** | **B** | **C** | **D** | **E** |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **A** | `0.000000` | `3.000000` | `5.000000` | `4.000000` | `7.211103` |
| **B** | `3.000000` | `0.000000` | `4.000000` | `5.000000` | `5.000000` |
| **C** | `5.000000` | `4.000000` | `0.000000` | `3.000000` | `3.000000` |
| **D** | `4.000000` | `5.000000` | `3.000000` | `0.000000` | `6.000000` |
| **E** | `7.211103` | `5.000000` | `3.000000` | `6.000000` | `0.000000` |

### Heuristic Visibility $\eta_{ij} = 1 / d_{ij}$
| | **A** | **B** | **C** | **D** | **E** |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **A** | `0.000000` | `0.333333` | `0.200000` | `0.250000` | `0.138675` |
| **B** | `0.333333` | `0.000000` | `0.250000` | `0.200000` | `0.200000` |
| **C** | `0.200000` | `0.250000` | `0.000000` | `0.333333` | `0.333333` |
| **D** | `0.250000` | `0.200000` | `0.333333` | `0.000000` | `0.166667` |
| **E** | `0.138675` | `0.200000` | `0.333333` | `0.166667` | `0.000000` |

At $t = 0$, $\tau_{ij}(0) = 1.0$ for all $i \neq j$, so the unnormalized transition weight is:
$$w_{ij} = \tau_{ij}^\alpha \cdot \eta_{ij}^\beta = 1.0^1 \cdot \left(\frac{1}{d_{ij}}\right)^2 = \frac{1}{d_{ij}^2}$$

---

## 3. Iteration 1: Tour Construction ($m = 3$ Ants)

For each step, `threshold = u * sum_w` where $u \in [0, 1)$ is drawn from `rng.random()`, and the first candidate whose cumulative weight reaches `threshold` is selected.

### Ant 1 (Starts at `A`, index `0`)
1. **At `A`**, candidates `{B, C, D, E}`:
   - $w_{AB} = 1/9 = 0.111111$ ($p = 0.477196$)
   - $w_{AC} = 1/25 = 0.040000$ ($p = 0.171790$)
   - $w_{AD} = 1/16 = 0.062500$ ($p = 0.268423$)
   - $w_{AE} = 1/52 = 0.019231$ ($p = 0.082592$)
   - $\sum w = 0.232842$, $u = 0.815619$, $\text{threshold} = 0.189910$.
   - Cumulative: $B \to 0.111111$, $C \to 0.151111$, $D \to 0.213611 \ge 0.189910 \implies$ **Select `D`**.
2. **At `D`**, candidates `{B, C, E}`:
   - $w_{DB} = 0.040000$ ($p = 0.223602$), $w_{DC} = 0.111111$ ($p = 0.621118$), $w_{DE} = 0.027778$ ($p = 0.155280$).
   - $\sum w = 0.178889$, $u = 0.997425$, $\text{threshold} = 0.178428 \implies$ **Select `E`**.
3. **At `E`**, candidates `{B, C}`:
   - $w_{EB} = 0.040000$ ($p = 0.264706$), $w_{EC} = 0.111111$ ($p = 0.735294$).
   - $\sum w = 0.151111$, $u = 0.578203$, $\text{threshold} = 0.087373 \implies$ **Select `C`**.
4. **At `C`**, only `{B}` remains ($p = 1.000000$) $\implies$ **Select `B`**, then return to `A`.

- **Tour 1**: `A -> D -> E -> C -> B -> A`
- **Length**: $L_1 = 4.0 + 6.0 + 3.0 + 4.0 + 3.0 = \mathbf{20.000000}$

### Ant 2 (Starts at `B`, index `1`)
1. **At `B`**, candidates `{A, C, D, E}`:
   - $w_{BA} = 0.111111$ ($p = 0.438116$), $w_{BC} = 0.062500$ ($p = 0.246440$), $w_{BD} = 0.040000$ ($p = 0.157722$), $w_{BE} = 0.040000$ ($p = 0.157722$).
   - $\sum w = 0.253611$, $u = 0.270709$, $\text{threshold} = 0.068655 \implies$ **Select `A`**.
2. **At `A`**, candidates `{C, D, E}`:
   - $w_{AC} = 0.040000$ ($p = 0.328594$), $w_{AD} = 0.062500$ ($p = 0.513428$), $w_{AE} = 0.019231$ ($p = 0.157978$).
   - $\sum w = 0.121731$, $u = 0.446463$, $\text{threshold} = 0.054348 \implies$ **Select `D`**.
3. **At `D`**, candidates `{C, E}`:
   - $w_{DC} = 0.111111$ ($p = 0.800000$), $w_{DE} = 0.027778$ ($p = 0.200000$).
   - $\sum w = 0.138889$, $u = 0.523198$, $\text{threshold} = 0.072666 \implies$ **Select `C`**.
4. **At `C`**, only `{E}` remains ($p = 1.000000$) $\implies$ **Select `E`**, then return to `B`.

- **Tour 2**: `B -> A -> D -> C -> E -> B`
- **Length**: $L_2 = 3.0 + 4.0 + 3.0 + 3.0 + 5.0 = \mathbf{18.000000}$ (Iteration Best & Global Best)

### Ant 3 (Starts at `B`, index `1`)
1. **At `B`**, candidates `{A, C, D, E}`:
   - $\sum w = 0.253611$, $u = 0.865911$, $\text{threshold} = 0.219605 \implies$ **Select `E`**.
2. **At `E`**, candidates `{A, C, D}`:
   - $w_{EA} = 0.019231$ ($p = 0.121622$), $w_{EC} = 0.111111$ ($p = 0.702703$), $w_{ED} = 0.027778$ ($p = 0.175676$).
   - $\sum w = 0.158120$, $u = 0.070757$, $\text{threshold} = 0.011188 \implies$ **Select `A`**.
3. **At `A`**, candidates `{C, D}`:
   - $w_{AC} = 0.040000$ ($p = 0.390244$), $w_{AD} = 0.062500$ ($p = 0.609756$).
   - $\sum w = 0.102500$, $u = 0.452294$, $\text{threshold} = 0.046360 \implies$ **Select `D`**.
4. **At `D`**, only `{C}` remains ($p = 1.000000$) $\implies$ **Select `C`**, then return to `B`.

- **Tour 3**: `B -> E -> A -> D -> C -> B`
- **Length**: $L_3 = 5.0 + 7.211103 + 4.0 + 3.0 + 4.0 = \mathbf{23.211103}$

---

## 4. Pheromone Evaporation & Global Deposit

### Step 4.1: Evaporation
Every unblocked off-diagonal edge evaporates by $(1 - \rho) = 0.5$:
$$\tau^{\text{evap}}_{ij} = (1 - 0.5) \cdot \tau_{ij}(0) = 0.5 \cdot 1.0 = 0.500000$$

### Step 4.2: Ant Deposits ($\Delta \tau^k = Q / L_k$)
- **Ant 1**: $\Delta \tau^1 = 100.0 / 20.000000 = \mathbf{5.000000}$ on edges `(A,D), (D,E), (C,E), (B,C), (A,B)`
- **Ant 2**: $\Delta \tau^2 = 100.0 / 18.000000 = \mathbf{5.555556}$ on edges `(A,B), (A,D), (C,D), (C,E), (B,E)`
- **Ant 3**: $\Delta \tau^3 = 100.0 / 23.211103 = \mathbf{4.308283}$ on edges `(B,E), (A,E), (A,D), (C,D), (B,C)`

### Step 4.3: Updated Pheromone Matrix $\tau(1)$
Summing $\tau^{\text{evap}}_{ij} + \sum_{k=1}^{3} \Delta\tau_{ij}^k$ symmetrically for each undirected edge:
- `(A, D)` (used by all 3 ants): $0.5 + 5.000000 + 5.555556 + 4.308283 = \mathbf{15.363839}$
- `(A, B)` (Ants 1, 2): $0.5 + 5.000000 + 5.555556 = \mathbf{11.055556}$
- `(C, E)` (Ants 1, 2): $0.5 + 5.000000 + 5.555556 = \mathbf{11.055556}$
- `(B, E)` (Ants 2, 3): $0.5 + 5.555556 + 4.308283 = \mathbf{10.363839}$
- `(C, D)` (Ants 2, 3): $0.5 + 5.555556 + 4.308283 = \mathbf{10.363839}$
- `(B, C)` (Ants 1, 3): $0.5 + 5.000000 + 4.308283 = \mathbf{9.808283}$
- `(D, E)` (Ant 1): $0.5 + 5.000000 = \mathbf{5.500000}$
- `(A, E)` (Ant 3): $0.5 + 4.308283 = \mathbf{4.808283}$
- `(A, C)` and `(B, D)` (unused): $\mathbf{0.500000}$

| | **A** | **B** | **C** | **D** | **E** |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **A** | `0.000000` | `11.055556` | `0.500000` | `15.363839` | `4.808283` |
| **B** | `11.055556` | `0.000000` | `9.808283` | `0.500000` | `10.363839` |
| **C** | `0.500000` | `9.808283` | `0.000000` | `10.363839` | `11.055556` |
| **D** | `15.363839` | `0.500000` | `10.363839` | `0.000000` | `5.500000` |
| **E** | `4.808283` | `10.363839` | `11.055556` | `5.500000` | `0.000000` |

---

## 5. Verification Command

Run the following command to verify every arithmetic step and assert exact agreement with `solve_aco`:

```powershell
.venv\Scripts\python.exe scripts\verify_hand_trace.py
```

Expected final output:
```text
[VERIFIED] solve_aco matches hand trace: B -> A -> D -> C -> E -> B (L = 18.000000)
```
