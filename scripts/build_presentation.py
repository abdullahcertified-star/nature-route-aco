"""Build the 10-slide NatureRoute ACO presentation (PPTX) with speaker notes and embedded plots."""

from __future__ import annotations

import csv
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results"
FIGURES_DIR = ROOT / "figures"
DELIVERABLES_DIR = ROOT / "deliverables"
OUTPUT_PPTX = DELIVERABLES_DIR / "NatureRoute_Presentation.pptx"

NAVY = RGBColor(0x1B, 0x36, 0x5D)
TEAL = RGBColor(0x00, 0x72, 0xB2)
GREEN = RGBColor(0x00, 0x9E, 0x73)
SLATE = RGBColor(0x33, 0x4E, 0x68)
DARK_TEXT = RGBColor(0x1F, 0x29, 0x33)
MUTED = RGBColor(0x52, 0x60, 0x6D)
LIGHT_BG = RGBColor(0xF4, 0xF7, 0xFA)
CARD_BG = RGBColor(0xFF, 0xFF, 0xFF)
BORDER_GRAY = RGBColor(0xCB, 0xD5, 0xE1)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _set_slide_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def _add_header(slide, title: str, subtitle: str, slide_num: int) -> None:
    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.22), Inches(11.5), Inches(0.85))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    r1 = p1.add_run()
    r1.text = title
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(24)
    r1.font.bold = True
    r1.font.color.rgb = NAVY

    p2 = tf.add_paragraph()
    p2.space_before = Pt(2)
    r2 = p2.add_run()
    r2.text = subtitle
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(12.5)
    r2.font.color.rgb = SLATE

    # Footer
    ft = slide.shapes.add_textbox(Inches(0.6), Inches(7.1), Inches(12.133), Inches(0.28))
    ftf = ft.text_frame
    fp = ftf.paragraphs[0]
    fp.alignment = PP_ALIGN.RIGHT
    fr = fp.add_run()
    fr.text = f"NatureRoute ACO  |  Slide {slide_num} of 10"
    fr.font.name = "Times New Roman"
    fr.font.size = Pt(9.5)
    fr.font.color.rgb = MUTED


def _add_card(slide, left: float, top: float, width: float, height: float, title: str, bullets: list[str], accent: RGBColor = NAVY) -> None:
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.adjustments[0] = 0.03
    card.fill.solid()
    card.fill.fore_color.rgb = CARD_BG
    card.line.color.rgb = BORDER_GRAY
    card.line.width = Pt(1)

    tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.14), Inches(width - 0.36), Inches(height - 0.24))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = title
    r0.font.name = "Times New Roman"
    r0.font.size = Pt(14)
    r0.font.bold = True
    r0.font.color.rgb = accent

    for b in bullets:
        p = tf.add_paragraph()
        p.space_before = Pt(6)
        r = p.add_run()
        r.text = "• " + b
        r.font.name = "Times New Roman"
        r.font.size = Pt(11.5)
        r.font.color.rgb = DARK_TEXT


def _add_picture(slide, filename: str, left: float, top: float, width: float | None = None, height: float | None = None) -> None:
    path = FIGURES_DIR / filename
    if not path.is_file():
        raise FileNotFoundError(f"Missing required figure: {path}")
    kwargs = {}
    if width is not None:
        kwargs["width"] = Inches(width)
    if height is not None:
        kwargs["height"] = Inches(height)
    slide.shapes.add_picture(str(path), Inches(left), Inches(top), **kwargs)


def _add_table(slide, left: float, top: float, width: float, height: float, headers: list[str], rows: list[list[str]], font_size: int = 10) -> None:
    shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = shape.table
    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        r = p.add_run()
        r.text = h
        r.font.name = "Times New Roman"
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = WHITE

    for i, row_data in enumerate(rows):
        bg = LIGHT_BG if i % 2 == 1 else CARD_BG
        for j, val in enumerate(row_data):
            cell = tbl.cell(i + 1, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            r = p.add_run()
            r.text = val
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size)
            r.font.color.rgb = DARK_TEXT


def _set_notes(slide, text: str) -> None:
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = text


def build_presentation() -> Path:
    DELIVERABLES_DIR.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    aco_summary = {(r["instance"], r["use_2opt"]): r for r in _read_csv(RESULTS_DIR / "aco_summary.csv")}
    baselines = {(r["instance"], r["algorithm"]): r for r in _read_csv(RESULTS_DIR / "baselines_summary.csv")}
    inst_d = {r["solver"]: r for r in _read_csv(RESULTS_DIR / "instance_d_comparison.csv")}

    # Slide 1: Title
    s1 = prs.slides.add_slide(blank)
    _set_slide_bg(s1, NAVY)
    tb = s1.shapes.add_textbox(Inches(0.9), Inches(1.7), Inches(11.5), Inches(3.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = "DESIGN & ANALYSIS OF ALGORITHMS"
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = RGBColor(0x93, 0xC5, 0xFD)

    p2 = tf.add_paragraph()
    p2.space_before = Pt(14)
    r2 = p2.add_run()
    r2.text = "NatureRoute ACO"
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(46)
    r2.font.bold = True
    r2.font.color.rgb = WHITE

    p3 = tf.add_paragraph()
    p3.space_before = Pt(10)
    r3 = p3.add_run()
    r3.text = "Ant Colony Optimization with Blocked-Edge-Aware 2-Opt Local Search\nfor the Symmetric Traveling Salesperson Problem"
    r3.font.name = "Times New Roman"
    r3.font.size = Pt(20)
    r3.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

    p4 = tf.add_paragraph()
    p4.space_before = Pt(28)
    r4 = p4.add_run()
    r4.text = "Instances A-D (n = 9, 28, 75, 28-blocked)  |  Seed 4014 (PCG64)  |  43/43 Automated Tests Passing"
    r4.font.name = "Times New Roman"
    r4.font.size = Pt(13)
    r4.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
    _set_notes(s1, "Welcome to the NatureRoute ACO presentation. Today we cover the theoretical formulation of the Symmetric TSP, our Ant System + blocked-edge-aware 2-opt implementation, a verified 5-city hand trace, asymptotic complexity, and empirical benchmarks across Instances A through D.")

    # Slide 2: Problem & Motivation
    s2 = prs.slides.add_slide(blank)
    _set_slide_bg(s2, LIGHT_BG)
    _add_header(s2, "Problem Formulation & Motivation", "Symmetric TSP with Blocked-Road Constraints on 2D Euclidean Graphs", 2)
    _add_card(
        s2, 0.6, 1.25, 5.5, 5.55,
        "Why Exact Solvers Do Not Scale",
        [
            "STSP seeks a minimum-length Hamiltonian cycle visiting n cities once and returning to start.",
            "NP-hard via reduction from Hamiltonian Cycle (Karp, 1972).",
            "Brute Force evaluates (n-1)!/2 tours in Theta(n!) — intractable beyond n ~ 12.",
            "Held-Karp DP uses Theta(n^2 2^n) time & Theta(n 2^n) space (~43.5 GB RAM at n=28).",
            "Real-world campus routing adds blocked-edge constraints B subset of E.",
            "Benchmarks: Instance A (n=9), B (n=28), C (n=75), D (n=28, 3 blocked).",
        ],
        accent=NAVY,
    )
    _add_picture(s2, "01_campus_graph.png", 6.3, 1.3, width=6.45)
    _set_notes(s2, "Slide 2 motivates why metaheuristics are needed. On Instance A (n=9), Brute Force takes 0.0304 s and Held-Karp takes 0.0031 s. By n=28 (Instance B) or n=75 (Instance C), exact methods are infeasible. Figure 1 shows the spatial layout of Instances A, B, and C sampled with seed 4014.")

    # Slide 3: ACO & 2-Opt Methodology
    s3 = prs.slides.add_slide(blank)
    _set_slide_bg(s3, LIGHT_BG)
    _add_header(s3, "Ant System & 2-Opt Hybrid Methodology", "Probabilistic Tour Construction + First-Improvement Local Uncrossing", 3)
    _add_card(
        s3, 0.6, 1.25, 5.9, 5.55,
        "Core Ant System (solve_aco)",
        [
            "Heuristic visibility: eta_ij = 1 / d_ij (0 on blocked edges; 1e12 if d_ij == 0).",
            "Default initial pheromone: tau_0 = 1 / (n * mean(d_unblocked)).",
            "Roulette-wheel selection: p_ij^k proportional to [tau_ij]^alpha * [eta_ij]^beta.",
            "Global evaporation: tau_ij <- max((1 - rho) * tau_ij, 1e-15).",
            "Global deposit: +Q / max(L_k, 1e-12) along every feasible ant tour.",
            "Numerical guards: OverflowError handling & uniform fallback if weights <= 0.",
        ],
        accent=TEAL,
    )
    _add_card(
        s3, 6.8, 1.25, 5.9, 5.55,
        "Individual Extension: Blocked-Edge-Aware 2-Opt",
        [
            "Pure ACO can leave local edge crossings on larger graphs under tight budgets.",
            "When use_2opt=True, each feasible ant tour is refined by two_opt before deposit.",
            "Scans pairs (i, j) and reverses sub-path pi[i : j+1] if Delta L < -1e-12.",
            "Blocked-edge check: rejects any swap introducing an edge in graph.blocked_edges.",
            "Preserves 100% tour feasibility while accelerating convergence.",
            "Combines ACO global diversification with 2-opt local exploitation.",
        ],
        accent=GREEN,
    )
    _set_notes(s3, "Slide 3 details the algorithm design. Left: Ant System with explicit float64 safety clamps and dead-end handling. Right: our individual extension, blocked-edge-aware 2-opt, which refines each ant's tour to a local optimum before pheromone deposition.")

    # Slide 4: 5-City Hand Trace
    s4 = prs.slides.add_slide(blank)
    _set_slide_bg(s4, LIGHT_BG)
    _add_header(s4, "Verified 5-City Hand Trace (A-E)", "1-Iteration Ant System Walkthrough (m=3, alpha=1.0, beta=2.0, rho=0.5, Q=100, seed=4014)", 4)
    _add_table(
        s4, 0.6, 1.3, 12.1, 2.2,
        ["Ant", "Start", "Constructed Tour", "Tour Length L_k", "Deposit Q / L_k", "Status"],
        [
            ["Ant 1", "A (0)", "A -> D -> E -> C -> B -> A", "20.000000", "5.000000", "Feasible"],
            ["Ant 2", "B (1)", "B -> A -> D -> C -> E -> B", "18.000000", "5.555556", "Global & Iter Best"],
            ["Ant 3", "B (1)", "B -> E -> A -> D -> C -> B", "23.211103", "4.308283", "Feasible"],
        ],
        font_size=11,
    )
    _add_card(
        s4, 0.6, 3.8, 5.9, 3.0,
        "Pheromone Update Summary (tau_0 = 1.0 -> tau(1))",
        [
            "Evaporation (1 - rho) = 0.5 reduces all edges to 0.500000.",
            "Edge (A, D) used by all 3 ants: 0.5 + 5.0 + 5.555556 + 4.308283 = 15.363839.",
            "Edges (A, B) and (C, E) used by Ants 1 & 2: 11.055556.",
            "Unused edges (A, C) and (B, D) decay to 0.500000.",
        ],
        accent=NAVY,
    )
    _add_card(
        s4, 6.8, 3.8, 5.9, 3.0,
        "Automated Arithmetic Verification",
        [
            "Coordinates: A(0,0), B(3,0), C(3,4), D(0,4), E(6,4).",
            "Every roulette threshold u * sum(w) and deposit verified in Python.",
            "scripts/verify_hand_trace.py asserts exact match with solve_aco.",
            "Confirmed output: B -> A -> D -> C -> E -> B (L = 18.000000).",
        ],
        accent=GREEN,
    )
    _set_notes(s4, "Slide 4 walks through our 5-city hand trace on A through E. Ant 2 discovers the optimal tour of length 18.000000. All arithmetic is independently verified against solve_aco by scripts/verify_hand_trace.py.")

    # Slide 5: Complexity & Runtime Scaling
    s5 = prs.slides.add_slide(blank)
    _set_slide_bg(s5, LIGHT_BG)
    _add_header(s5, "Algorithmic Complexity & Empirical Scaling", "Theoretical Asymptotic Bounds Confirmed by Measured Runtime Ratios", 5)
    _add_table(
        s5, 0.6, 1.3, 6.2, 3.3,
        ["Algorithm", "Avg / Worst Time", "Space", "Exact"],
        [
            ["Brute Force (n<=12)", "Theta(n!)", "Theta(n^2)", "Yes"],
            ["Held-Karp DP (n<=20)", "Theta(n^2 2^n)", "Theta(n 2^n)", "Yes"],
            ["NN (1-start)", "Theta(n^2)", "Theta(n^2)", "No"],
            ["NN (Multi-start)", "Theta(n^3)", "Theta(n^2)", "No"],
            ["ACO (Ant System)", "Theta(T m n^2)", "Theta(n^2 + mn + T)", "No"],
            ["ACO + 2-opt", "O(T m P n^2)", "Theta(n^2 + mn + T)", "No"],
        ],
        font_size=10,
    )
    _add_card(
        s5, 0.6, 4.8, 6.2, 2.0,
        "Empirical Scaling Verification",
        [
            "Instance A (n=9): Held-Karp (0.003146 s) is 9.66x faster than Brute Force (0.030376 s).",
            "From n=28 to n=75: (75/28)^2 = 7.17x; ACO runtime scales 1.938135 / 0.276149 = 7.02x.",
            "2-opt adds a modest 1.67x-4.30x runtime overhead across Instances A-D.",
        ],
        accent=TEAL,
    )
    _add_picture(s5, "04_runtime_comparison.png", 7.0, 1.3, width=5.75)
    _set_notes(s5, "Slide 5 compares theoretical complexity with measured runtimes. Notice how moving from Instance B (n=28) to Instance C (n=75) gives an expected quadratic ratio of 7.17x, and our measured pure ACO runtime scales by 7.02x.")

    # Slide 6: Tour Quality Across Instances A-C
    s6 = prs.slides.add_slide(blank)
    _set_slide_bg(s6, LIGHT_BG)
    _add_header(s6, "Tour Quality Across Benchmarks (Instances A-C)", "20 Independent Runs (Seeds 4014-4033, m=20, T=30) vs. Exact & Greedy Baselines", 6)
    _add_table(
        s6, 0.6, 1.3, 6.1, 3.2,
        ["Instance (n)", "NN Multi", "ACO Mean (Std)", "ACO+2-opt Mean (Std)"],
        [
            [
                "Inst A (9)",
                f"{float(baselines[('instance_a', 'nearest_neighbour_multistart')]['length']):.2f}",
                f"{float(aco_summary[('instance_a', 'False')]['mean_length']):.2f} ({float(aco_summary[('instance_a', 'False')]['std_length']):.2f})",
                f"{float(aco_summary[('instance_a', 'True')]['mean_length']):.2f} ({float(aco_summary[('instance_a', 'True')]['std_length']):.2f})",
            ],
            [
                "Inst B (28)",
                f"{float(baselines[('instance_b', 'nearest_neighbour_multistart')]['length']):.2f}",
                f"{float(aco_summary[('instance_b', 'False')]['mean_length']):.2f} ({float(aco_summary[('instance_b', 'False')]['std_length']):.2f})",
                f"{float(aco_summary[('instance_b', 'True')]['mean_length']):.2f} ({float(aco_summary[('instance_b', 'True')]['std_length']):.2f})",
            ],
            [
                "Inst C (75)",
                f"{float(baselines[('instance_c', 'nearest_neighbour_multistart')]['length']):.2f}",
                f"{float(aco_summary[('instance_c', 'False')]['mean_length']):.2f} ({float(aco_summary[('instance_c', 'False')]['std_length']):.2f})",
                f"{float(aco_summary[('instance_c', 'True')]['mean_length']):.2f} ({float(aco_summary[('instance_c', 'True')]['std_length']):.2f})",
            ],
        ],
        font_size=10,
    )
    _add_card(
        s6, 0.6, 4.75, 6.1, 2.05,
        "Key Quantitative Findings",
        [
            "Instance A (Held-Karp = 292.613601): ACO gap 0.1975%; ACO+2-opt 0.0000% (20/20).",
            "Instance B: ACO+2-opt reaches 392.137619 on 20/20 runs (11.64% better than NN Multi).",
            "Instance C: ACO+2-opt cuts mean length by 11.63% vs pure ACO (664.89 vs 753.03).",
        ],
        accent=GREEN,
    )
    _add_picture(s6, "05_tour_length_comparison.png", 6.9, 1.3, width=5.85)
    _set_notes(s6, "Slide 6 summarizes tour quality. On Instance A, ACO+2-opt hits the exact Held-Karp optimum on every single run. On Instance C (75 cities), pure ACO with 30 iterations has high variance, whereas ACO+2-opt outperforms NN Multi-start by 11.01%.")

    # Slide 7: Convergence & Repeated-Run Stability
    s7 = prs.slides.add_slide(blank)
    _set_slide_bg(s7, LIGHT_BG)
    _add_header(s7, "Convergence & Repeated-Run Stability", "2-Opt Eliminates Local Crossings Early & Collapses Run-to-Run Variance", 7)
    _add_picture(s7, "03_aco_convergence.png", 0.55, 1.25, width=6.05)
    _add_picture(s7, "06_repeated_run_boxplots.png", 6.75, 1.25, width=6.05)
    _add_card(
        s7, 0.55, 5.55, 12.25, 1.35,
        "Paired Comparison Highlights (80 Total Paired Runs Across Instances A-D)",
        [
            "ACO+2-opt achieved 62 wins, 18 ties, and 0 losses against pure ACO; std dev dropped to 0.000000 on Instances A, B, D and by 86.3% on C (22.79 -> 3.12).",
            "On Instance C, ACO+2-opt starts at 690.29 at Iteration 1 — already 8.3% better than pure ACO's Iteration 30 mean (753.03).",
        ],
        accent=NAVY,
    )
    _set_notes(s7, "Slide 7 pairs the convergence curves (Figure 3) with the repeated-run boxplots (Figure 6). Across all 80 paired runs, ACO+2-opt never lost to pure ACO and dramatically tightened the distribution.")

    # Slide 8: Parameter Sensitivity
    s8 = prs.slides.add_slide(blank)
    _set_slide_bg(s8, LIGHT_BG)
    _add_header(s8, "Parameter Sensitivity Analysis (Instance B)", "One-Factor-at-a-Time (OFAT) Sweep: 16 Configurations x 10 Runs = 160 Runs", 8)
    _add_picture(s8, "07_parameter_sensitivity.png", 0.55, 1.25, width=7.5)
    _add_card(
        s8, 8.25, 1.25, 4.5, 5.55,
        "Sensitivity Insights",
        [
            "alpha = 1.0 is optimal (mean 399.81, std 6.38); alpha >= 2.0 causes premature convergence (std 16.0-19.0).",
            "beta = 3.0 achieves lowest mean (394.00) and std (3.28); beta = 5.0 shows diminishing returns (394.72).",
            "rho = 0.8 performs best under 30 iterations (mean 395.69, std 3.38) by clearing stale trails fast.",
            "num_ants: m=5..40 improves mean monotonically (418.74 -> 394.54) at linear runtime cost (0.068s -> 0.624s).",
        ],
        accent=TEAL,
    )
    _set_notes(s8, "Slide 8 shows the 160-run parameter sensitivity sweep on Instance B. alpha=1.0 balances exploration and exploitation, beta=3.0 provides strong heuristic guidance, rho=0.8 adapts fast within 30 iterations, and larger colonies steadily reduce variance.")

    # Slide 9: Blocked-Road Adaptation (Instance D)
    s9 = prs.slides.add_slide(blank)
    _set_slide_bg(s9, LIGHT_BG)
    _add_header(s9, "Blocked-Road Constraint Adaptation (Instance D)", "Instance B (n=28) with 3 Shortest Non-Cycle Edges Blocked: (1,24), (10,22), (17,24)", 9)
    _add_picture(s9, "08_instance_d_blocked_roads.png", 0.55, 1.25, width=6.7)
    _add_table(
        s9, 7.45, 1.3, 5.3, 2.5,
        ["Solver", "Mean Length", "Impr. vs NN(0)"],
        [
            ["NN (start=0)", f"{float(inst_d['nearest_neighbour_start0']['mean_length']):.2f}", "0.00%"],
            ["NN Multi-start", f"{float(inst_d['nearest_neighbour_multistart']['mean_length']):.2f}", "6.08%"],
            ["ACO", f"{float(inst_d['aco']['mean_length']):.2f}", "12.19%"],
            ["ACO+2-opt", f"{float(inst_d['aco_2opt']['mean_length']):.2f}", "13.44%"],
        ],
        font_size=10.5,
    )
    _add_card(
        s9, 7.45, 4.0, 5.3, 2.8,
        "Constraint Handling Results",
        [
            "100% of constructed tours across 20 runs were valid Hamiltonian cycles avoiding all 3 blocked edges.",
            "Detour penalty vs Instance B: +7.54% (ACO) and +7.76% (ACO+2-opt).",
            "ACO+2-opt outperforms NN Multi-start (458.52) by 7.84% with 0.000000 std dev.",
        ],
        accent=GREEN,
    )
    _set_notes(s9, "Slide 9 demonstrates constraint handling on Instance D. Both ACO and 2-opt enforce blocked-edge feasibility structurally, yielding 100% valid tours and outperforming NN Multi-start by 7.84%.")

    # Slide 10: Conclusion & References
    s10 = prs.slides.add_slide(blank)
    _set_slide_bg(s10, LIGHT_BG)
    _add_header(s10, "Conclusion, Future Work & References", "Summary of Verified Contributions & Academic Citations", 10)
    _add_card(
        s10, 0.6, 1.25, 5.9, 5.55,
        "Key Conclusions & Future Work",
        [
            "ACO+2-opt achieves 0.0000% optimality gap on Instance A (20/20 runs).",
            "On 75-city Instance C, 2-opt improves mean tour length by 11.63% and cuts std dev by 86.3%.",
            "Empirical runtime scaling (7.02x) matches Theta(T m n^2) prediction (7.17x).",
            "100% constraint compliance on blocked-road Instance D.",
            "Future: Max-Min Ant System (MMAS), candidate lists for n > 500, and 3-opt.",
        ],
        accent=NAVY,
    )
    _add_card(
        s10, 6.8, 1.25, 5.9, 5.55,
        "Academic References (docs/references.bib)",
        [
            "Dorigo, M. (1992). Optimization, Learning and Natural Algorithms. PhD thesis, Politecnico di Milano.",
            "Dorigo, M., Maniezzo, V., & Colorni, A. (1996). Ant system: optimization by a colony of cooperating agents. IEEE Trans. SMC-B, 26(1), 29-41.",
            "Held, M., & Karp, R. M. (1962). A dynamic programming approach to sequencing problems. J. SIAM, 10(1), 196-210.",
            "Karp, R. M. (1972). Reducibility among combinatorial problems. Complexity of Computer Computations, 85-103.",
            "Cormen, T. H. et al. (2009). Introduction to Algorithms (3rd ed.). MIT Press.",
        ],
        accent=SLATE,
    )
    _set_notes(s10, "Slide 10 wraps up our key empirical findings, future algorithmic extensions, and the 5 peer-reviewed references from docs/references.bib. Thank you!")

    prs.save(str(OUTPUT_PPTX))
    return OUTPUT_PPTX


if __name__ == "__main__":
    out = build_presentation()
    print(f"Generated presentation: {out} ({out.stat().st_size} bytes)")
