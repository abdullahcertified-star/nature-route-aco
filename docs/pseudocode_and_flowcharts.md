# Pseudocode & Flowcharts (`PHASE_07`)

This document provides structured pseudocode and Mermaid flowcharts for all solvers implemented in `src/natureroute/`, matching the exact control flow, guards, and blocked-edge handling of the Python codebase.

---

## 1. Ant Colony Optimization — Ant System (`solve_aco`)

**Source**: `src/natureroute/aco.py` (`solve_aco`, `_build_heuristic_matrix`, `_construct_ant_tour`, `_roulette_select`).

### Pseudocode

```text
ALGORITHM SolveACO(G, m, T, alpha, beta, rho, Q, tau_0, use_2opt, seed, start_city)
  INPUT:  TSPGraph G with n cities, distance_matrix D, blocked_edges B
  OUTPUT: ACOResult(best_tour, best_length, histories)

  1.  Validate hyperparameters: m >= 1, T >= 1, alpha >= 0, beta >= 0,
      0 < rho <= 1, Q > 0, tau_0 > 0 (if provided), 0 <= start_city < n
  2.  Initialize RNG <- default_rng(seed)
  3.  Build heuristic matrix eta[i, j] = 1 / D[i, j] (or 1e12 if D[i, j] == 0)
      and boolean mask unblocked_mask[i, j] = True iff i != j and (i, j) not in B
  4.  If tau_0 is None:
        tau_0 <- 1 / (n * mean(D[unblocked_mask]))   // fallback 1.0 if n <= 1
  5.  If n == 1:
        Return ACOResult([origin, origin], 0.0)
  6.  Initialize pheromone matrix tau[i, j] <- tau_0 where unblocked_mask[i, j] else 0.0
  7.  best_tour <- None, best_length <- +inf
  8.  For iter = 1 to T:
        ant_solutions <- []
        iter_best <- +inf
        For ant = 1 to m:
          origin <- start_city if provided else RNG.integers(0, n)
          tour <- ConstructAntTour(G, tau, eta, alpha, beta, origin, RNG)
          If tour is None:
            Continue
          If use_2opt:
            (tour, length) <- TwoOpt(tour, G)
          Else:
            length <- TourLength(tour, G)
          Append (tour, length) to ant_solutions
          If length < iter_best: iter_best <- length
          If length < best_length:
            best_length <- length
            best_tour <- copy(tour)
        // Global pheromone evaporation
        For all (i, j) where unblocked_mask[i, j]:
          tau[i, j] <- (1 - rho) * tau[i, j]
        // Global pheromone deposit from all feasible ants
        For each (tour, length) in ant_solutions:
          deposit <- Q / max(length, 1e-12)
          For idx = 0 to n - 1:
            u <- tour[idx]; v <- tour[idx + 1]
            tau[u, v] <- tau[u, v] + deposit
            tau[v, u] <- tau[v, u] + deposit
        // Pheromone underflow floor
        For all (i, j) where unblocked_mask[i, j]:
          tau[i, j] <- max(tau[i, j], 1e-15)
        Record len(ant_solutions), iter_best, best_length
  9.  If best_tour is None: Raise NoValidTourError
  10. ValidateTour(best_tour, G)
  11. Return ACOResult(best_tour, TourLength(best_tour, G), histories)
```

```text
ALGORITHM ConstructAntTour(G, tau, eta, alpha, beta, start_city, RNG)
  1. visited[0..n-1] <- False; visited[start_city] <- True
  2. tour <- [start_city]; current <- start_city
  3. For step = 1 to n - 1:
       candidates <- [j in 0..n-1 | not visited[j] and (current, j) not in B]
       If candidates is empty: Return None
       weights <- [ (tau[current, j]^alpha) * (eta[current, j]^beta) for j in candidates ]
       next_city <- RouletteSelect(candidates, weights, RNG)
       visited[next_city] <- True
       Append next_city to tour
       current <- next_city
  4. If (current, start_city) in B: Return None
  5. Append start_city to tour
  6. Return tour
```

### Flowchart

```mermaid
flowchart TD
    A["Start SolveACO(G, m, T, alpha, beta, rho, Q)"] --> B["Validate Parameters & Seed RNG"]
    B --> C["Build eta = 1/d and unblocked_mask"]
    C --> D["Initialize tau = tau_0 on unblocked edges"]
    D --> E{"iter <= T?"}
    E -- No --> Z{"best_tour is None?"}
    Z -- Yes --> ERR["Raise NoValidTourError"]
    Z -- No --> RET["Validate & Return ACOResult"]
    E -- Yes --> F["ant = 1, ant_solutions = []"]
    F --> G{"ant <= m?"}
    G -- Yes --> H["ConstructAntTour (roulette over unblocked unvisited)"]
    H --> I{"tour is None?"}
    I -- Yes --> G_NEXT["ant = ant + 1"]
    I -- No --> J{"use_2opt?"}
    J -- Yes --> K["Run TwoOpt(tour, G)"]
    J -- No --> L["Compute TourLength(tour, G)"]
    K --> M["Update iter_best & best_tour; append to ant_solutions"]
    L --> M
    M --> G_NEXT
    G_NEXT --> G
    G -- No --> N["Evaporate: tau *= (1 - rho) on unblocked edges"]
    N --> O["Deposit Q / L_k along each tour in ant_solutions"]
    O --> P["Clamp tau >= 1e-15 on unblocked edges"]
    P --> Q["Record iteration histories; iter = iter + 1"]
    Q --> E
```

---

## 2. 2-Opt Local Search (`two_opt`)

**Source**: `src/natureroute/local_search.py` (`two_opt`).

### Pseudocode

```text
ALGORITHM TwoOpt(tour, G, max_passes, tol=1e-12)
  1. ValidateTour(tour, G)
  2. current <- list(tour); n <- G.num_cities
  3. If n <= 3: Return TwoOptResult(current, TourLength(current, G), swaps=0, passes=0)
  4. swaps <- 0; passes <- 0
  5. While max_passes is None or passes < max_passes:
       passes <- passes + 1
       improved <- False
       For i = 1 to n - 2:
         a <- current[i - 1]; b <- current[i]; d_ab <- D[a, b]
         j_end <- (n - 1) if i == 1 else n
         For j = i + 1 to j_end - 1:
           c <- current[j]; d <- current[j + 1]
           If (a, c) in B or (b, d) in B:
             Continue
           delta <- (D[a, c] + D[b, d]) - (d_ab + D[c, d])
           If delta < -tol:
             Reverse current[i .. j] in-place
             swaps <- swaps + 1
             improved <- True
             b <- current[i]; d_ab <- D[a, b]
       If not improved: Break
  6. ValidateTour(current, G)
  7. Return TwoOptResult(current, TourLength(current, G), swaps, passes)
```

### Flowchart

```mermaid
flowchart TD
    A["Start TwoOpt(tour, G, max_passes, tol)"] --> B["Validate tour & check n <= 3"]
    B --> C{"passes < max_passes?"}
    C -- No --> DONE["Validate & Return TwoOptResult"]
    C -- Yes --> D["passes += 1; improved = False"]
    D --> E["For i in 1..n-2, j in i+1..j_end-1"]
    E --> F{"Is (a,c) or (b,d) blocked?"}
    F -- Yes --> E_NEXT["Next (i, j)"]
    F -- No --> G["delta = (D[a,c] + D[b,d]) - (D[a,b] + D[c,d])"]
    G --> H{"delta < -tol?"}
    H -- No --> E_NEXT
    H -- Yes --> I["Reverse current[i..j]; swaps += 1; improved = True"]
    I --> E_NEXT
    E_NEXT --> E
    E -- Loop Done --> J{"improved?"}
    J -- Yes --> C
    J -- No --> DONE
```

---

## 3. Exact & Heuristic Baselines

### 3.1 Brute Force (`solve_brute_force`)
**Source**: `src/natureroute/baselines/brute_force.py`.

```text
ALGORITHM SolveBruteForce(G)
  1. If n > 12: Raise ValueError
  2. If n == 1: Return [0, 0] with length 0.0
  3. Build eff[i][j] = D[i, j] (or +inf if (i, j) in B)
  4. best_length <- +inf; best_perm <- None
  5. For each perm in permutations(1..n-1):
       If n >= 3 and perm[0] > perm[-1]: Continue   // symmetry pruning
       total <- eff[0][perm[0]] + sum(eff[perm[k]][perm[k+1]]) + eff[perm[-1]][0]
       If total finite and total < best_length:
         best_length <- total; best_perm <- perm
  6. If best_perm is None: Raise NoValidTourError
  7. Return [0, *best_perm, 0]
```

### 3.2 Held-Karp Bitmask DP (`solve_held_karp`)
**Source**: `src/natureroute/baselines/held_karp.py`.

```text
ALGORITHM SolveHeldKarp(G)
  1. If n > 20: Raise ValueError
  2. If n == 1: Return [0, 0] with length 0.0
  3. size <- n - 1; num_masks <- 2^size
  4. Allocate dp[num_masks, size] <- +inf; parent[num_masks, size] <- -1
  5. For j = 0 to size - 1: dp[1 << j, j] <- eff[0][j + 1]
  6. For mask = 1 to num_masks - 1:
       If popcount(mask) <= 1: Continue
       active_bits <- [b in 0..size-1 | bit b set in mask]
       For j in active_bits:
         prev_mask <- mask XOR (1 << j)
         dp[mask, j] <- min_{i in active_bits, i != j} (dp[prev_mask, i] + eff[i + 1][j + 1])
         parent[mask, j] <- argmin i
  7. full_mask <- num_masks - 1
  8. best_total <- min_{j in 0..size-1} (dp[full_mask, j] + eff[j + 1][0])
  9. Reconstruct tour via parent pointers; Return [0, *path, 0]
```

### 3.3 Nearest Neighbour (`solve_nearest_neighbour` & Multi-Start)
**Source**: `src/natureroute/baselines/nearest_neighbour.py`.

```text
ALGORITHM SolveNearestNeighbour(G, start_city=0)
  1. visited[0..n-1] <- False; visited[start_city] <- True
  2. tour <- [start_city]; current <- start_city
  3. For step = 1 to n - 1:
       best_next <- argmin_{j: not visited[j] and (current, j) not in B} D[current, j]
       If no such j exists: Raise NoValidTourError
       visited[best_next] <- True; Append best_next to tour; current <- best_next
  4. If (current, start_city) in B: Raise NoValidTourError
  5. Append start_city to tour; Return tour
```

### Baseline Comparison Flowchart

```mermaid
flowchart LR
    IN["TSPGraph G (n cities, B blocked edges)"] --> BF{"n <= 12?"}
    BF -- Yes --> BF_RUN["Brute Force: (n-1)!/2 perms, O(n!)"]
    BF -- No --> HK{"n <= 20?"}
    HK -- Yes --> HK_RUN["Held-Karp DP: 2^(n-1) masks, O(n^2 2^n)"]
    HK -- No --> HEUR["Polynomial Heuristics"]
    BF_RUN --> HK
    HK_RUN --> HEUR
    HEUR --> NN["Nearest Neighbour: 1-start O(n^2) / Multi O(n^3)"]
    HEUR --> ACO["ACO / ACO+2-opt: O(T m n^2) / O(T m P n^2)"]
```
