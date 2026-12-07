# Theoretical Foundation: NatureRoute ACO

## 1. Problem Formulation: The Traveling Salesperson Problem (TSP)

Given a complete weighted graph $G = (V, E)$ with $|V| = n$ vertices (cities) and edge weights $d_{ij} > 0$ representing the travel cost (distance) between city $i$ and city $j$, the **Symmetric Traveling Salesperson Problem (STSP)** seeks a Hamiltonian cycle (tour) $\pi = (\pi_1, \pi_2, \dots, \pi_n)$ visiting each city exactly once and returning to $\pi_1$ that minimizes the total tour length:

$$L(\pi) = d_{\pi_n, \pi_1} + \sum_{k=1}^{n-1} d_{\pi_k, \pi_{k+1}}$$

### Computational Complexity
- **NP-Completeness / NP-Hardness**: Karp (1972) proved that the Hamiltonian Cycle problem is NP-complete, and consequently the decision version of TSP is NP-complete while the optimization version is NP-hard (`karp1972reducibility`; see also `cormen2009introduction`).
- **Brute-Force Search**: Enumerating all $(n - 1)! / 2$ distinct undirected Hamiltonian cycles requires $\Theta(n!)$ time, which becomes intractable even for $n \approx 15$.
- **Exact Dynamic Programming (Held-Karp)**: Held and Karp (1962) formulated an exact dynamic programming algorithm over subsets $S \subseteq V$ with $O(n^2 2^n)$ time and $O(n 2^n)$ space complexity (`held1962dynamic`). While exponentially faster than $O(n!)$, it remains intractable beyond $n \approx 20\text{--}25$ due to memory and time growth.

Because exact algorithms do not scale to large $n$ in polynomial time (assuming $\text{P} \neq \text{NP}$), metaheuristics such as Ant Colony Optimization (ACO) are used to find high-quality tours in polynomial time per iteration.

---

## 2. Ant Colony Optimization (ACO) / Ant System

Ant System (AS), introduced by Dorigo (1992) and formalized by Dorigo, Maniezzo, and Colorni (1996), models the foraging behavior of real ants depositing chemical pheromones on paths between nest and food (`dorigo1992optimization`, `dorigo1996ant`).

### 2.1 State Transition Rule (Random Proportional Rule)
At step $t$, an ant $k$ currently at city $i$ chooses the next unvisited city $j \in \mathcal{N}_i^k$ (the feasible neighborhood of cities not yet visited by ant $k$) with probability:

$$p_{ij}^k = \frac{[\tau_{ij}]^\alpha [\eta_{ij}]^\beta}{\sum_{l \in \mathcal{N}_i^k} [\tau_{il}]^\alpha [\eta_{il}]^\beta}, \quad \text{if } j \in \mathcal{N}_i^k$$

and $p_{ij}^k = 0$ otherwise, where:
- $\tau_{ij} > 0$ is the pheromone trail intensity on edge $(i, j)$.
- $\eta_{ij} = 1 / d_{ij}$ is the heuristic desirability (visibility), inversely proportional to distance.
- $\alpha \ge 0$ controls the relative weight of pheromone trail intensity.
- $\beta \ge 0$ controls the relative weight of heuristic visibility.

### 2.2 Pheromone Update Rule
After all $m$ ants complete their tours in an iteration, pheromone trails evaporate and receive deposits:

$$\tau_{ij} \leftarrow (1 - \rho)\,\tau_{ij} + \sum_{k=1}^{m} \Delta \tau_{ij}^k$$

where $\rho \in (0, 1)$ is the pheromone evaporation rate, and the deposit by ant $k$ is:

$$\Delta \tau_{ij}^k = \begin{cases} \dfrac{Q}{L_k} & \text{if edge } (i, j) \text{ is used in ant } k\text{'s tour} \\ 0 & \text{otherwise} \end{cases}$$

Here $Q > 0$ is a constant and $L_k$ is the total length of ant $k$'s tour.

### 2.3 Complexity of ACO per Iteration
For $m$ ants constructing tours over $n$ cities:
- Each ant performs $n$ city selections, each scanning at most $n$ candidates: $O(n^2)$ per ant.
- Across $m$ ants and $T$ iterations, total time complexity is $O(T \cdot m \cdot n^2)$ and space complexity for the distance and pheromone matrices is $O(n^2)$.

---

## 3. Baseline Algorithms for Empirical Comparison

To evaluate ACO rigorously against both exact and classical heuristic methods (`cormen2009introduction`, `held1962dynamic`):
1. **Held-Karp Exact DP**: Guarantees global optimality ($O(n^2 2^n)$) on small instances ($n \le 15$) to measure ACO's optimality gap.
2. **Nearest Neighbor (NN) Greedy Heuristic**: Constructs a tour in $O(n^2)$ time by repeatedly moving to the closest unvisited city. Fast baseline, often trapped in suboptimal long closing edges.
3. **2-Opt Local Search**: Iteratively removes two edges and reconnects the tour if doing so strictly reduces tour length ($O(n^2)$ per pass), serving as a strong local-search baseline and optional post-processing benchmark.

---

## References
See [references.bib](file:///D:/CCP%20aLGO/nature-route-aco/docs/references.bib) for full BibTeX entries (`dorigo1992optimization`, `dorigo1996ant`, `held1962dynamic`, `karp1972reducibility`, `cormen2009introduction`).
