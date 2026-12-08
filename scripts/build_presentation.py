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
TUF_LOGO = ROOT / "docs" / "assets" / "tuf_logo.png"
GROUP_MEMBERS = "2024-bs-cys-11  |  2024-bs-cys-14  |  2024-bs-cys-23"

TUF_CRIMSON = RGBColor(0x9E, 0x1B, 0x1E)
TUF_TERRA = RGBColor(0xC9, 0x7A, 0x63)
TUF_TINT = RGBColor(0xFD, 0xF6, 0xF5)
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
    bar.fill.fore_color.rgb = TUF_CRIMSON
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
    fr.text = f"The University of Faisalabad  |  Group: {GROUP_MEMBERS}   |   Slide {slide_num} of 10"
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

    # Slide 1: Title (TUF Crimson + White Logo Card)
    s1 = prs.slides.add_slide(blank)
    _set_slide_bg(s1, TUF_CRIMSON)

    if TUF_LOGO.exists():
        card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.4), Inches(1.8), Inches(4.2), Inches(3.2))
        card.fill.solid()
        card.fill.fore_color.rgb = WHITE
        card.line.color.rgb = TUF_TERRA
        card.line.width = Pt(2)
        s1.shapes.add_picture(str(TUF_LOGO), Inches(8.65), Inches(2.25), width=Inches(3.7))

    tb = s1.shapes.add_textbox(Inches(0.8), Inches(1.55), Inches(7.2), Inches(4.5))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = "THE UNIVERSITY OF FAISALABAD  |  ANALYSIS OF ALGORITHMS (CS-301)"
    r.font.name = "Times New Roman"
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = RGBColor(0xFD, 0xE8, 0xE8)

    p2 = tf.add_paragraph()
    p2.space_before = Pt(14)
    r2 = p2.add_run()
    r2.text = "NatureRoute: Easy Campus Route Finder"
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(38)
    r2.font.bold = True
    r2.font.color.rgb = WHITE

    p3 = tf.add_paragraph()
    p3.space_before = Pt(10)
    r3 = p3.add_run()
    r3.text = "Using Ant Colony Optimization (ACO) to Find the Shortest Path Across Campus"
    r3.font.name = "Times New Roman"
    r3.font.size = Pt(19)
    r3.font.color.rgb = RGBColor(0xFB, 0xEA, 0xE5)

    p4 = tf.add_paragraph()
    p4.space_before = Pt(24)
    r4 = p4.add_run()
    r4.text = f"Group Members: {GROUP_MEMBERS}\nReproducibility Seed: 4014  |  43/43 Automated Tests Passing"
    r4.font.name = "Times New Roman"
    r4.font.size = Pt(13.5)
    r4.font.color.rgb = WHITE
    _set_notes(s1, "Hello everyone! Today we are presenting NatureRoute, our Analysis of Algorithms (CS-301) project that finds the shortest delivery route across campus buildings using Ant Colony Optimization.")

    # Slide 2: Problem & Motivation
    s2 = prs.slides.add_slide(blank)
    _set_slide_bg(s2, LIGHT_BG)
    _add_header(s2, "What Is the Problem?", "Visit every campus stop once and return to the gate in the shortest distance", 2)
    _add_card(
        s2, 0.6, 1.25, 5.5, 5.55,
        "Why This Problem Is Hard",
        [
            "Goal: Visit every building once and return to the start with minimum total distance.",
            "This is the Travelling Salesman Problem (TSP) — it is NP-hard.",
            "Trying every possible route (Brute Force) is too slow after ~12 stops.",
            "Dynamic Programming (Held-Karp) runs out of memory by 28 stops (~43.5 GB RAM).",
            "Our 4 test maps: 9 stops (A), 28 stops (B), 75 stops (C), and 28 stops with 3 blocked roads (D).",
        ],
        accent=NAVY,
    )
    _add_picture(s2, "01_campus_graph.png", 6.3, 1.3, width=6.45)
    _set_notes(s2, "Slide 2 explains the problem simply. Checking every possible path explodes as the number of stops grows, so exact solvers only work on small maps like Instance A (9 stops). For 28 or 75 stops, we need smart heuristics like ACO.")

    # Slide 3: ACO & 2-Opt Methodology
    s3 = prs.slides.add_slide(blank)
    _set_slide_bg(s3, LIGHT_BG)
    _add_header(s3, "How Ant Colony Optimization Works", "Virtual ants build routes, leave scent (pheromone), and untangle crossings", 3)
    _add_card(
        s3, 0.6, 1.25, 5.9, 5.55,
        "Step 1: Ants Build Routes (ACO)",
        [
            "20 virtual ants walk the map for 30 rounds.",
            "At each stop, an ant prefers shorter roads and roads with stronger pheromone.",
            "Blocked roads get zero chance, so ants never take illegal shortcuts.",
            "After each round, old scent fades (evaporation) and shorter routes leave stronger scent.",
            "Over 30 rounds, ants naturally converge on short paths.",
        ],
        accent=TEAL,
    )
    _add_card(
        s3, 6.8, 1.25, 5.9, 5.55,
        "Step 2: 2-Opt Untangles Crossings",
        [
            "Sometimes an ant's route has two edges that cross like an 'X'.",
            "2-Opt swaps crossing edges to make the loop shorter.",
            "It checks every swap to make sure no blocked road is ever used.",
            "Doing this before updating scent makes ACO much faster and more accurate.",
        ],
        accent=GREEN,
    )
    _set_notes(s3, "Slide 3 explains our algorithm in two easy steps: first, ants explore paths using distance and pheromone scent; second, 2-opt untangles any crossing edges while respecting blocked roads.")

    # Slide 4: 5-City Hand Trace
    s4 = prs.slides.add_slide(blank)
    _set_slide_bg(s4, LIGHT_BG)
    _add_header(s4, "Simple 5-City Example (Hand Trace)", "Tracing 3 ants by hand on 5 stops (A, B, C, D, E) for 1 round", 4)
    _add_table(
        s4, 0.6, 1.3, 12.1, 2.2,
        ["Ant", "Starts At", "Route Taken", "Total Distance", "Scent Added (Q / L)", "Result"],
        [
            ["Ant 1", "A (0)", "A -> D -> E -> C -> B -> A", "20.00", "5.00", "Valid"],
            ["Ant 2", "B (1)", "B -> A -> D -> C -> E -> B", "18.00", "5.56", "Best Route!"],
            ["Ant 3", "B (1)", "B -> E -> A -> D -> C -> B", "23.21", "4.31", "Valid"],
        ],
        font_size=11.5,
    )
    _add_card(
        s4, 0.6, 3.8, 5.9, 3.0,
        "How Scent Updates After Round 1",
        [
            "All roads start with scent = 1.0, then half fades away (to 0.50).",
            "Ant 2 found the shortest route (18.00), so its roads get the biggest scent boost (+5.56).",
            "Road (A, D) was used by all 3 ants, so its scent jumps to 15.36.",
            "Unused roads like (A, C) drop down to 0.50.",
        ],
        accent=NAVY,
    )
    _add_card(
        s4, 6.8, 3.8, 5.9, 3.0,
        "Verified Step-by-Step in Python",
        [
            "Every single probability and random pick was checked by hand.",
            "Our script (verify_hand_trace.py) proves the Python code matches the hand math 100%.",
            "Confirmed best route: B -> A -> D -> C -> E -> B (Length = 18.00).",
        ],
        accent=GREEN,
    )
    _set_notes(s4, "Slide 4 shows a tiny 5-stop example we worked out by hand. Ant 2 finds the best loop of length 18, so its edges get the most pheromone. Our Python verification script confirms the code matches every number.")

    # Slide 5: Complexity & Runtime Scaling
    s5 = prs.slides.add_slide(blank)
    _set_slide_bg(s5, LIGHT_BG)
    _add_header(s5, "Speed & Time Complexity", "How fast each algorithm runs as the number of stops (n) grows", 5)
    _add_table(
        s5, 0.6, 1.3, 6.2, 3.3,
        ["Method", "Time Complexity", "Memory", "Always Optimal?"],
        [
            ["Brute Force (n<=12)", "O(n!)", "O(n^2)", "Yes (Too slow)"],
            ["Held-Karp (n<=20)", "O(n^2 2^n)", "O(n 2^n)", "Yes (Out of RAM)"],
            ["Nearest Neighbour", "O(n^2)", "O(n^2)", "No (Fast, greedy)"],
            ["NN Multi-start", "O(n^3)", "O(n^2)", "No"],
            ["ACO (Pure)", "O(T * m * n^2)", "O(n^2 + mn + T)", "Near-optimal"],
            ["ACO + 2-opt", "O(T * m * P * n^2)", "O(n^2 + mn + T)", "Best quality"],
        ],
        font_size=10.5,
    )
    _add_card(
        s5, 0.6, 4.8, 6.2, 2.0,
        "What We Measured in Practice",
        [
            "At 9 stops: Held-Karp (0.003 s) is almost 10x faster than Brute Force (0.030 s).",
            "Going from 28 to 75 stops: math predicts 7.17x slower; ACO measured 7.02x slower.",
            "Adding 2-opt takes only 1.7x to 4.3x longer, and runs in ~8.3 s even for 75 stops.",
        ],
        accent=TEAL,
    )
    _add_picture(s5, "04_runtime_comparison.png", 7.0, 1.3, width=5.75)
    _set_notes(s5, "Slide 5 compares speed. Exact solvers explode as stops increase. ACO scales smoothly as n-squared: going from 28 to 75 stops takes 7.02 times longer, matching the theoretical 7.17x prediction.")

    # Slide 6: Tour Quality Across Instances A-C
    s6 = prs.slides.add_slide(blank)
    _set_slide_bg(s6, LIGHT_BG)
    _add_header(s6, "Route Quality Results (Shorter Is Better)", "Comparing 20 runs of ACO and ACO+2-opt against Greedy Nearest Neighbour", 6)
    _add_table(
        s6, 0.6, 1.3, 6.1, 3.2,
        ["Map (Stops)", "Greedy Best", "Pure ACO Mean", "ACO+2-opt Mean"],
        [
            [
                "Map A (9)",
                f"{float(baselines[('instance_a', 'nearest_neighbour_multistart')]['length']):.2f}",
                f"{float(aco_summary[('instance_a', 'False')]['mean_length']):.2f}",
                f"{float(aco_summary[('instance_a', 'True')]['mean_length']):.2f}",
            ],
            [
                "Map B (28)",
                f"{float(baselines[('instance_b', 'nearest_neighbour_multistart')]['length']):.2f}",
                f"{float(aco_summary[('instance_b', 'False')]['mean_length']):.2f}",
                f"{float(aco_summary[('instance_b', 'True')]['mean_length']):.2f}",
            ],
            [
                "Map C (75)",
                f"{float(baselines[('instance_c', 'nearest_neighbour_multistart')]['length']):.2f}",
                f"{float(aco_summary[('instance_c', 'False')]['mean_length']):.2f}",
                f"{float(aco_summary[('instance_c', 'True')]['mean_length']):.2f}",
            ],
        ],
        font_size=11,
    )
    _add_card(
        s6, 0.6, 4.75, 6.1, 2.05,
        "Main Takeaways",
        [
            "Map A (9 stops): ACO+2-opt found the exact best route (292.61) in all 20 out of 20 runs.",
            "Map B (28 stops): ACO+2-opt reached 392.14 every time (11.6% shorter than Greedy).",
            "Map C (75 stops): ACO+2-opt beat Pure ACO by 11.6% and Greedy by 11.0%.",
        ],
        accent=GREEN,
    )
    _add_picture(s6, "05_tour_length_comparison.png", 6.9, 1.3, width=5.85)
    _set_notes(s6, "Slide 6 shows route lengths. On Map A, ACO+2-opt hits the exact global optimum 20 out of 20 times. On the big 75-stop map, 2-opt makes a huge difference, beating both Pure ACO and Greedy by over 11%.")

    # Slide 7: Convergence & Repeated-Run Stability
    s7 = prs.slides.add_slide(blank)
    _set_slide_bg(s7, LIGHT_BG)
    _add_header(s7, "How Fast It Improves & How Consistent It Is", "ACO+2-opt finds great routes right away and gives steady results every time", 7)
    _add_picture(s7, "03_aco_convergence.png", 0.55, 1.25, width=6.05)
    _add_picture(s7, "06_repeated_run_boxplots.png", 6.75, 1.25, width=6.05)
    _add_card(
        s7, 0.55, 5.55, 12.25, 1.35,
        "Why ACO+2-opt Is Much More Reliable (80 Paired Runs)",
        [
            "Across 80 tests, ACO+2-opt beat Pure ACO 62 times, tied 18 times, and NEVER lost (0 losses).",
            "On Maps A, B, and D, every single run gave the exact same best score (zero variance); on Map C, spread dropped by 86.3%.",
        ],
        accent=NAVY,
    )
    _set_notes(s7, "Slide 7 shows learning curves on the left and consistency boxplots on the right. Pure ACO starts high and improves over 30 rounds, while ACO+2-opt jumps straight to a great solution in round 1 and barely varies between runs.")

    # Slide 8: Parameter Sensitivity
    s8 = prs.slides.add_slide(blank)
    _set_slide_bg(s8, LIGHT_BG)
    _add_header(s8, "Tuning the Settings (Map B, 28 Stops)", "Testing how scent weight, distance weight, evaporation, and colony size affect results", 8)
    _add_picture(s8, "07_parameter_sensitivity.png", 0.55, 1.25, width=7.5)
    _add_card(
        s8, 8.25, 1.25, 4.5, 5.55,
        "Best Settings Found",
        [
            "Scent weight (alpha = 1.0): Balanced best; too high (>= 2.0) locks onto early bad paths.",
            "Distance weight (beta = 3.0): Gives the shortest average route (394.00) and lowest spread.",
            "Evaporation (rho = 0.8): Forgetting old paths fast helps within a 30-round budget.",
            "Number of ants (5 -> 40): More ants steadily improve results (418.7 -> 394.5).",
        ],
        accent=TEAL,
    )
    _set_notes(s8, "Slide 8 shows how each ACO setting behaves across 160 test runs on Map B. Balanced pheromone weight (1.0), strong distance preference (3.0), fast evaporation (0.8), and more ants all improve route quality.")

    # Slide 9: Blocked-Road Adaptation (Instance D)
    s9 = prs.slides.add_slide(blank)
    _set_slide_bg(s9, LIGHT_BG)
    _add_header(s9, "Handling Blocked Roads (Map D)", "What happens when 3 shortcut roads on Map B are closed?", 9)
    _add_picture(s9, "08_instance_d_blocked_roads.png", 0.55, 1.25, width=6.7)
    _add_table(
        s9, 7.45, 1.3, 5.3, 2.5,
        ["Method", "Avg Length", "Better Than Greedy"],
        [
            ["Greedy (from gate)", f"{float(inst_d['nearest_neighbour_start0']['mean_length']):.2f}", "Baseline"],
            ["Greedy Multi-start", f"{float(inst_d['nearest_neighbour_multistart']['mean_length']):.2f}", "6.1% shorter"],
            ["Pure ACO", f"{float(inst_d['aco']['mean_length']):.2f}", "12.2% shorter"],
            ["ACO + 2-opt", f"{float(inst_d['aco_2opt']['mean_length']):.2f}", "13.4% shorter"],
        ],
        font_size=11,
    )
    _add_card(
        s9, 7.45, 4.0, 5.3, 2.8,
        "Blocked-Road Results",
        [
            "100% of all ACO and ACO+2-opt runs found legal routes avoiding all 3 blocked roads.",
            "Detour only added +7.8% extra distance compared to the open map.",
            "ACO+2-opt beat Greedy Multi-start (458.52) by 7.8% with zero variance.",
        ],
        accent=GREEN,
    )
    _set_notes(s9, "Slide 9 tests real-world obstacles: 3 short roads on Map B are blocked. Both ACO and 2-opt skip blocked roads automatically, giving 100% legal routes and beating Greedy by over 13%.")

    # Slide 10: Conclusion & References
    s10 = prs.slides.add_slide(blank)
    _set_slide_bg(s10, LIGHT_BG)
    _add_header(s10, "Summary & References", "What we proved and sources used", 10)
    _add_card(
        s10, 0.6, 1.25, 5.9, 5.55,
        "Key Takeaways",
        [
            "Exact solvers (Brute Force & Held-Karp) cannot handle large maps; ACO scales smoothly.",
            "On 9 stops, ACO+2-opt hit the exact optimal route in 20/20 runs.",
            "On 75 stops, adding 2-opt cut route length by 11.6% and spread by 86.3%.",
            "On blocked roads, 100% of routes were valid and 13.4% shorter than Greedy.",
            "All 43 automated tests and 9 verification checks pass.",
        ],
        accent=NAVY,
    )
    _add_card(
        s10, 6.8, 1.25, 5.9, 5.55,
        "References",
        [
            "Dorigo, M. (1992). Optimization, Learning and Natural Algorithms. PhD thesis.",
            "Dorigo, M., Maniezzo, V., & Colorni, A. (1996). Ant system: optimization by a colony of cooperating agents. IEEE Trans. SMC-B.",
            "Held, M., & Karp, R. M. (1962). A dynamic programming approach to sequencing problems. J. SIAM.",
            "Karp, R. M. (1972). Reducibility among combinatorial problems.",
            "Cormen, T. H. et al. (2009). Introduction to Algorithms (3rd ed.). MIT Press.",
        ],
        accent=SLATE,
    )
    _set_notes(s10, "Slide 10 summarizes the whole project: ACO + 2-opt is fast, accurate, consistent, and handles blocked roads cleanly. Thank you for listening!")

    prs.save(str(OUTPUT_PPTX))
    return OUTPUT_PPTX


if __name__ == "__main__":
    out = build_presentation()
    print(f"Generated presentation: {out} ({out.stat().st_size} bytes)")
