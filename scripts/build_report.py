"""Build the editable NatureRoute ACO academic report (DOCX) from verified artifacts."""

from __future__ import annotations

import csv
import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results"
FIGURES_DIR = ROOT / "figures"
DELIVERABLES_DIR = ROOT / "deliverables"
OUTPUT_DOCX = DELIVERABLES_DIR / "NatureRoute_Academic_Report.docx"

NAVY = RGBColor(0x9E, 0x1B, 0x1E)       # TUF Crimson primary accent
SLATE = RGBColor(0x6B, 0x1D, 0x21)      # Deep Burgundy secondary accent
BODY_COLOR = RGBColor(0x1F, 0x29, 0x33)
MUTED = RGBColor(0x52, 0x60, 0x6D)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _set_cell_shading(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _set_cell_margins(cell, top: int = 80, bottom: int = 80, left: int = 110, right: int = 110) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def _set_table_borders(table, color: str = "E2D5CF") -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="9E1B1E"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def _add_page_number(run) -> None:
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


TUF_LOGO = ROOT / "docs" / "assets" / "tuf_logo.png"
TUF_CRIMSON = RGBColor(0x9E, 0x1B, 0x1E)
TUF_TERRA = RGBColor(0xC9, 0x7A, 0x63)
GROUP_MEMBERS = "2024-bs-cys-11, 2024-bs-cys-14, 2024-bs-cys-23"


def _force_tnr_style(style) -> None:
    style.font.name = "Times New Roman"
    rPr = style.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = parse_xml(f'<w:rFonts {nsdecls("w")}/>')
        rPr.append(rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), "Times New Roman")
    for theme_attr in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if qn(theme_attr) in rFonts.attrib:
            del rFonts.attrib[qn(theme_attr)]


def _configure_styles(doc: Document) -> None:
    normal = doc.styles["Normal"]
    _force_tnr_style(normal)
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = BODY_COLOR
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.15

    for level, size in ((1, 16), (2, 13), (3, 11)):
        style = doc.styles[f"Heading {level}"]
        _force_tnr_style(style)
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = TUF_CRIMSON if level == 1 else (NAVY if level == 2 else SLATE)
        style.paragraph_format.space_before = Pt(14 if level == 1 else 10)
        style.paragraph_format.space_after = Pt(4)
        style.paragraph_format.keep_with_next = True


def _add_h1(doc: Document, text: str) -> None:
    p = doc.add_heading(text, level=1)
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="3" w:color="9E1B1E"/></w:pBdr>'
    )
    pPr.append(pBdr)


def _add_h2(doc: Document, text: str) -> None:
    doc.add_heading(text, level=2)


def _add_h3(doc: Document, text: str) -> None:
    doc.add_heading(text, level=3)


def _add_math_runs(p, text: str, font_size=None, color=None, italic: bool = False) -> None:
    """Emit runs on paragraph p, converting _{...} and ^{...} / ^x to native Word sub/superscripts."""
    pat = re.compile(r"_\{([^}]+)\}|\^\{([^}]+)\}|\^([αβρτηπΔΘΩA-Za-z0-9*]+)")
    pos = 0
    for m in pat.finditer(text):
        if m.start() > pos:
            r = p.add_run(text[pos:m.start()])
            r.italic = italic
            if font_size:
                r.font.size = font_size
            if color:
                r.font.color.rgb = color
        if m.group(1) is not None:
            r = p.add_run(m.group(1))
            r.font.subscript = True
        else:
            val = m.group(2) if m.group(2) is not None else m.group(3)
            r = p.add_run(val)
            r.font.superscript = True
        r.italic = italic
        if font_size:
            r.font.size = font_size
        if color:
            r.font.color.rgb = color
        pos = m.end()
    if pos < len(text):
        r = p.add_run(text[pos:])
        r.italic = italic
        if font_size:
            r.font.size = font_size
        if color:
            r.font.color.rgb = color


def _add_para(doc: Document, text: str, bold_prefix: str | None = None, italic: bool = False) -> None:
    p = doc.add_paragraph()
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.bold = True
        r_pre.font.color.rgb = NAVY
    _add_math_runs(p, text, italic=italic)


def _add_bullet(doc: Document, text: str, bold_prefix: str | None = None) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.bold = True
        r_pre.font.color.rgb = BODY_COLOR
    _add_math_runs(p, text)


def _add_callout(doc: Document, title: str, body: str) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    _set_cell_shading(cell, "FBF8F3")
    _set_cell_margins(cell, top=110, bottom=110, left=150, right=150)
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:left w:val="single" w:sz="18" w:space="0" w:color="9E1B1E"/>'
        f'<w:top w:val="none"/><w:right w:val="none"/><w:bottom w:val="none"/>'
        f"</w:tcBorders>"
    )
    tcPr.append(borders)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    r_t = p.add_run(title + "\n")
    r_t.bold = True
    r_t.font.color.rgb = NAVY
    _add_math_runs(p, body, font_size=Pt(10))
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def _add_code_block(doc: Document, title: str, code: str) -> None:
    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(6)
    p_title.paragraph_format.space_after = Pt(2)
    p_title.paragraph_format.keep_with_next = True
    rt = p_title.add_run(title)
    rt.bold = True
    rt.font.size = Pt(10)
    rt.font.color.rgb = SLATE

    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    _set_cell_shading(cell, "F7F9FC")
    _set_cell_margins(cell, top=90, bottom=90, left=130, right=130)
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'<w:left w:val="single" w:sz="12" w:space="0" w:color="334E68"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f"</w:tcBorders>"
    )
    tcPr.append(borders)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.05
    r = p.add_run(code)
    r.font.name = "Consolas"
    r.font.size = Pt(8.5)
    r.font.color.rgb = BODY_COLOR
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def _add_styled_table(
    doc: Document,
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float] | None = None,
    right_align_cols: set[int] | None = None,
) -> None:
    right_align_cols = right_align_cols or set()
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_borders(tbl)

    # Header row
    hdr_row = tbl.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    for j, h in enumerate(headers):
        cell = hdr_row.cells[j]
        _set_cell_shading(cell, "9E1B1E")
        _set_cell_margins(cell, top=80, bottom=80, left=90, right=90)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in right_align_cols else WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(9)
        r.font.color.rgb = WHITE

    # Data rows
    for i, row_data in enumerate(rows):
        row = tbl.rows[i + 1]
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        bg = "F8FAFC" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row_data):
            cell = row.cells[j]
            _set_cell_shading(cell, bg)
            _set_cell_margins(cell, top=60, bottom=60, left=90, right=90)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j in right_align_cols else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.size = Pt(8.8)
            r.font.color.rgb = BODY_COLOR

    if col_widths:
        for row in tbl.rows:
            for j, w in enumerate(col_widths):
                row.cells[j].width = Inches(w)

    doc.add_paragraph().paragraph_format.space_after = Pt(3)


def _add_figure(doc: Document, filename: str, caption: str, width_in: float = 6.2) -> None:
    img_path = FIGURES_DIR / filename
    if not img_path.is_file():
        raise FileNotFoundError(f"Missing required figure: {img_path}")
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(8)
    r = p_cap.add_run(caption)
    r.italic = True
    r.font.size = Pt(9)
    r.font.color.rgb = MUTED


def _build_title_page(doc: Document) -> None:
    # Top crimson accent bar via full-width single-row table
    top_bar = doc.add_table(rows=1, cols=1)
    top_bar.alignment = WD_TABLE_ALIGNMENT.CENTER
    top_cell = top_bar.cell(0, 0)
    top_cell.width = Inches(6.7)
    _set_cell_shading(top_cell, "9E1B1E")
    _set_cell_margins(top_cell, top=35, bottom=35, left=0, right=0)
    top_cell.paragraphs[0].paragraph_format.space_before = Pt(0)
    top_cell.paragraphs[0].paragraph_format.space_after = Pt(0)

    if TUF_LOGO.exists():
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_before = Pt(20)
        p_logo.paragraph_format.space_after = Pt(12)
        p_logo.add_run().add_picture(str(TUF_LOGO), width=Inches(2.75))
    else:
        for _ in range(2):
            doc.add_paragraph()

    p_kicker = doc.add_paragraph()
    p_kicker.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_kicker.paragraph_format.space_after = Pt(10)
    rk = p_kicker.add_run("———   THE UNIVERSITY OF FAISALABAD  •  FINAL ACADEMIC REPORT   ———")
    rk.bold = True
    rk.font.name = "Times New Roman"
    rk.font.size = Pt(10)
    rk.font.color.rgb = TUF_CRIMSON

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(4)
    p_title.paragraph_format.space_after = Pt(8)
    rt = p_title.add_run(
        "NatureRoute: Solving an NP-Hard Campus\nRouting Problem Using Ant Colony Optimization"
    )
    rt.bold = True
    rt.font.name = "Times New Roman"
    rt.font.size = Pt(22)
    rt.font.color.rgb = BODY_COLOR

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(10)
    rs = p_sub.add_run("Comprehensive Analysis of Algorithms (CS-301) Complex Computing Problem Report")
    rs.font.name = "Times New Roman"
    rs.font.size = Pt(12)
    rs.font.color.rgb = SLATE

    p_div = doc.add_paragraph()
    p_div.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_div.paragraph_format.space_after = Pt(16)
    rdiv = p_div.add_run("────────  ◆  ────────")
    rdiv.bold = True
    rdiv.font.name = "Times New Roman"
    rdiv.font.size = Pt(11)
    rdiv.font.color.rgb = TUF_CRIMSON

    meta_rows = [
        ["PROJECT", "NatureRoute: Campus Routing via Ant Colony Optimization (TSP)"],
        ["SUBJECT", "Analysis of Algorithms (CS-301) — Complex Computing Problem"],
        ["GROUP MEMBERS", GROUP_MEMBERS.upper()],
        ["REPRODUCIBILITY SEED", "4014 (Verified Deterministic Run)"],
        ["BENCHMARK INSTANCES", "Instances A (n=9), B (n=28), C (n=75), D (n=28, 3 blocked edges)"],
        ["REPOSITORY", "https://github.com/abdullahcertified-star/nature-route-aco"],
    ]
    tbl = doc.add_table(rows=len(meta_rows), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    _set_table_borders(tbl, color="E2D5CF")
    for idx, (lbl, val) in enumerate(meta_rows):
        c0, c1 = tbl.rows[idx].cells
        c0.width = Inches(2.1)
        c1.width = Inches(4.2)
        _set_cell_margins(c0, top=70, bottom=70, left=80, right=100)
        _set_cell_margins(c1, top=70, bottom=70, left=100, right=80)
        p0 = c0.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r0 = p0.add_run(lbl)
        r0.bold = True
        r0.font.name = "Times New Roman"
        r0.font.size = Pt(8.5)
        r0.font.color.rgb = TUF_CRIMSON
        p1 = c1.paragraphs[0]
        if lbl == "REPOSITORY":
            from docx.opc.constants import RELATIONSHIP_TYPE as RT
            r_id = p1.part.relate_to(val, RT.HYPERLINK, is_external=True)
            hl = OxmlElement("w:hyperlink")
            hl.set(qn("r:id"), r_id)
            run_el = OxmlElement("w:r")
            rpr = OxmlElement("w:rPr")
            r_fonts = OxmlElement("w:rFonts")
            r_fonts.set(qn("w:ascii"), "Times New Roman")
            r_fonts.set(qn("w:hAnsi"), "Times New Roman")
            rpr.append(r_fonts)
            sz = OxmlElement("w:sz")
            sz.set(qn("w:val"), "19")
            rpr.append(sz)
            color = OxmlElement("w:color")
            color.set(qn("w:val"), "6B1D21")
            rpr.append(color)
            u = OxmlElement("w:u")
            u.set(qn("w:val"), "single")
            rpr.append(u)
            run_el.append(rpr)
            t = OxmlElement("w:t")
            t.text = val
            run_el.append(t)
            hl.append(run_el)
            p1._p.append(hl)
        else:
            r1 = p1.add_run(val)
            r1.font.name = "Times New Roman"
            r1.font.size = Pt(9.5)
            r1.font.color.rgb = BODY_COLOR

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(16)
    _add_callout(
        doc,
        "Academic Integrity & Verification Note: ",
        "All algorithms in NatureRoute are implemented from scratch in Python without external TSP/ACO solver "
        "libraries. All quantitative tables, statistics, and plots are generated from deterministic, verified runs "
        "(Seed: 4014) and verified by 43 automated unit/integration tests.",
    )

    doc.add_page_break()


def build_report() -> Path:
    DELIVERABLES_DIR.mkdir(parents=True, exist_ok=True)
    doc = Document()

    for sec in doc.sections:
        sec.top_margin = Inches(0.85)
        sec.bottom_margin = Inches(0.85)
        sec.left_margin = Inches(0.9)
        sec.right_margin = Inches(0.9)
        sec.different_first_page_header_footer = True

        hdr = sec.header.paragraphs[0]
        hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        rh = hdr.add_run("NatureRoute ACO — Academic Report")
        rh.font.size = Pt(8.5)
        rh.font.color.rgb = MUTED

        ftr = sec.footer.paragraphs[0]
        ftr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        rf = ftr.add_run("Page ")
        rf.font.size = Pt(8.5)
        rf.font.color.rgb = MUTED
        _add_page_number(ftr.add_run())

    _configure_styles(doc)
    _build_title_page(doc)

    # Load verified CSV datasets
    baselines = _read_csv(RESULTS_DIR / "baselines_summary.csv")
    aco_summary = _read_csv(RESULTS_DIR / "aco_summary.csv")
    two_opt_cmp = _read_csv(RESULTS_DIR / "two_opt_comparison.csv")
    sensitivity = _read_csv(RESULTS_DIR / "sensitivity_summary.csv")
    inst_d_cmp = _read_csv(RESULTS_DIR / "instance_d_comparison.csv")

    # Abstract
    _add_h1(doc, "Abstract")
    _add_para(
        doc,
        "The Symmetric Traveling Salesperson Problem (STSP) is a canonical NP-hard combinatorial optimization problem "
        "in which a tour of minimum total Euclidean length must visit n cities exactly once and return to its origin. "
        "Exact methods such as Brute Force (Theta(n!)) and Held-Karp dynamic programming (Theta(n^2 2^n)) become "
        "intractable beyond small city counts, motivating swarm-intelligence metaheuristics. This report presents "
        "NatureRoute ACO, a reproducible Python implementation of Ant System (Dorigo et al., 1996) enhanced with "
        "blocked-edge-aware 2-opt local search. Across four benchmark instances (n=9, 28, 75, and a 28-city constrained "
        "instance with 3 blocked roads), ACO+2-opt achieves 0.0000% optimality gap across all 20/20 runs on Instance A "
        "(exact optimum 292.613601), reduces mean tour length on the 75-city Instance C by 11.63% (from 753.033902 to "
        "664.893119) while cutting standard deviation by 86.3%, and maintains 100% tour feasibility under blocked-road "
        "constraints on Instance D (422.555699, outperforming Nearest Neighbour Multi-start by 7.84%).",
    )

    # Chapter 1
    _add_h1(doc, "1. Introduction & Problem Formulation")
    _add_para(
        doc,
        "Given a complete weighted undirected graph G = (V, E) with |V| = n vertices (cities) and positive edge weights "
        "d_{ij} > 0 representing Euclidean travel distances, the Symmetric Traveling Salesperson Problem (STSP) seeks a "
        "Hamiltonian cycle π = (π_{1}, π_{2}, …, π_{n}) minimizing total tour length L(π) = d(π_{n}, π_{1}) + ∑_{k=1}^{n−1} d(π_{k}, π_{k+1}). "
        "In campus and urban routing applications, certain road segments may also be unavailable due to construction or "
        "access restrictions, modeled as a set of forbidden undirected edges B ⊆ E.",
    )
    _add_para(
        doc,
        "Karp (1972) proved that the Hamiltonian Cycle decision problem is NP-complete, establishing that the decision "
        "version of TSP is NP-complete and the optimization version is NP-hard (Cormen et al., 2009). Under P != NP, "
        "no polynomial-time exact algorithm exists. NatureRoute ACO addresses this gap by combining Ant System (AS) "
        "with a blocked-edge-aware 2-opt local search extension and benchmarking rigorously against exact and greedy baselines.",
    )

    # Chapter 2
    _add_h1(doc, "2. Theoretical Foundation")
    _add_h2(doc, "2.1 Ant System (AS) State Transition & Pheromone Update")
    _add_para(
        doc,
        "Introduced by Dorigo (1992) and formalized by Dorigo, Maniezzo, and Colorni (1996), Ant System models "
        "collective foraging via chemical pheromone trails. At city i, ant k selects the next unvisited feasible city "
        "j ∈ N_{i}^{k} using the random proportional (roulette-wheel) rule:",
    )
    _add_callout(
        doc,
        "State Transition & Global Pheromone Equations",
        "Transition probability:  p_{ij}^{k} = (τ_{ij}^{α} · η_{ij}^{β}) / ∑_{l ∈ N_{i}^{k}} (τ_{il}^{α} · η_{il}^{β})\n"
        "Heuristic visibility:    η_{ij} = 1 / d_{ij}  (clamped to 1e12 if d_{ij} = 0; 0 if edge is blocked)\n"
        "Global evaporation:      τ_{ij} ← (1 − ρ) · τ_{ij}\n"
        "Global deposit:          τ_{ij} ← τ_{ij} + ∑_{k=1}^{m} Δτ_{ij}^{k},  where Δτ_{ij}^{k} = Q / L_{k} if (i, j) ∈ tour k",
    )
    _add_h2(doc, "2.2 Baseline & Extension Algorithms")
    _add_bullet(doc, "Enumerates (n − 1)! / 2 distinct undirected Hamiltonian cycles with symmetry pruning (n ≤ 12).", "Brute Force: ")
    _add_bullet(doc, "Bitmask dynamic programming over subsets S ⊆ {1, …, n − 1} in Θ(n² · 2ⁿ) time (Held & Karp, 1962).", "Held-Karp DP: ")
    _add_bullet(doc, "Greedy O(n²) single-start and O(n³) multi-start construction choosing the closest unvisited feasible city.", "Nearest Neighbour: ")
    _add_bullet(doc, "First-improvement pairwise edge-swap refinement preserving blocked-edge feasibility before pheromone deposit.", "2-Opt Extension: ")

    # Chapter 3
    _add_h1(doc, "3. Dataset Specification & System Architecture")
    _add_para(
        doc,
        "All benchmark coordinates are sampled in IEEE-754 float64 on a [0.0, 100.0) x [0.0, 100.0) 2D Euclidean grid "
        "using numpy.random.default_rng(4014) (PCG64). Distance matrices are computed via numpy.hypot, explicitly "
        "symmetrized via 0.5 * (D + D^T) with zero diagonals, and serialized without rounding.",
    )
    dataset_rows = [
        ["instance_a", "data/instance_a.json", "9", "0", "Exact ground-truth optimality verification (Brute Force & Held-Karp)"],
        ["instance_b", "data/instance_b.json", "28", "0", "Medium-scale heuristic comparison & OFAT sensitivity sweeps"],
        ["instance_c", "data/instance_c.json", "75", "0", "Large-scale scalability, variance, & 2-opt convergence study"],
        ["instance_d", "data/instance_d.json", "28", "3", "Constrained routing variant of Instance B; blocks (1,24), (10,22), (17,24)"],
    ]
    _add_styled_table(
        doc,
        ["Instance", "Artifact", "Cities (n)", "Blocked", "Benchmark Purpose"],
        dataset_rows,
        col_widths=[1.0, 1.5, 0.7, 0.7, 2.5],
        right_align_cols={2, 3},
    )
    _add_figure(doc, "01_campus_graph.png", "Figure 1: Spatial topology of benchmark Instances A (n=9), B (n=28), and C (n=75) on the [0, 100)^2 grid.")

    arch_rows = [
        ["natureroute.graph / tour / dataset", "TSPGraph dataclass, blocked-edge lookup, tour validation, deterministic JSON generation"],
        ["natureroute.baselines.{brute_force,held_karp,nearest_neighbour}", "Exact and greedy baseline solvers with capacity guards and NoValidTourError handling"],
        ["natureroute.aco", "Ant System solver (solve_aco) with roulette selection, numerical clamps, and convergence tracking"],
        ["natureroute.local_search", "Blocked-edge-aware first-improvement two_opt refinement integrated via use_2opt flag"],
        ["natureroute.experiments", "Controlled 20-run benchmark runner, 160-run sensitivity sweep, CSV/JSON artifact export"],
    ]
    _add_styled_table(doc, ["Module", "Primary Responsibility"], arch_rows, col_widths=[2.4, 4.0])

    # Chapter 4
    _add_h1(doc, "4. Methodology & Algorithmic Pseudocode")
    _add_para(
        doc,
        "To guarantee numerical stability and strict feasibility on constrained graphs, solve_aco initializes "
        "τ₀ = 1 / (n · mean(d_unblocked)) when unspecified, sets ηᵢⱼ = 0 and τᵢⱼ = 0 on blocked edges, "
        "clamps zero distances to _ZERO_DIST_ETA = 1e12, guards _edge_weight against OverflowError, falls back to "
        "uniform random selection if roulette weights sum to ≤ 0, and clamps post-evaporation pheromones to _MIN_PHEROMONE = 1e-15.",
    )
    _add_code_block(
        doc,
        "Algorithm 1: Ant System with Optional 2-Opt (solve_aco)",
        "Input: TSPGraph G, num_ants m, num_iterations T, alpha, beta, rho, Q, tau_0, use_2opt, seed\n"
        "1. Build heuristic matrix eta[i,j] = 1/d[i,j] for unblocked i != j (0 otherwise); compute tau_0.\n"
        "2. Initialize tau[i,j] = tau_0 on unblocked_mask; best_tour = None, best_length = +inf.\n"
        "3. For iter = 1 to T:\n"
        "     ant_solutions = []\n"
        "     For k = 1 to m:\n"
        "       tour = ConstructAntTour(G, tau, eta, alpha, beta, rng)\n"
        "       If tour is feasible:\n"
        "         If use_2opt: tour = TwoOpt(tour, G)\n"
        "         L_k = TourLength(tour, G)\n"
        "         ant_solutions.append((tour, L_k)); update best_tour / best_length if L_k < best_length\n"
        "     Evaporate: tau[unblocked_mask] = max((1 - rho) * tau[unblocked_mask], 1e-15)\n"
        "     Deposit: For each (tour, L_k) in ant_solutions, add Q / max(L_k, 1e-12) to tau along tour edges.\n"
        "4. If best_tour is None: raise NoValidTourError; else return ACOResult.",
    )
    _add_code_block(
        doc,
        "Algorithm 2: Blocked-Edge-Aware First-Improvement 2-Opt (two_opt)",
        "Input: Valid tour π = [v₀, …, v_{n−1}, v₀], TSPGraph G, tol = 1e-12\n"
        "1. If n <= 3: return pi.\n"
        "2. Repeat until no improving move in a full pass:\n"
        "     For i = 1 to n - 2:\n"
        "       For j = i + 1 to n - 1:\n"
        "         If i == 1 and j == n - 1: continue\n"
        "         (a, b) = (pi[i-1], pi[i]);  (c, d) = (pi[j], pi[j+1])\n"
        "         If (a, c) in G.blocked_edges or (b, d) in G.blocked_edges: continue\n"
        "         delta = (d[a,c] + d[b,d]) - (d[a,b] + d[c,d])\n"
        "         If delta < -tol:\n"
        "           Reverse pi[i : j+1]; mark improved = True; restart pass.\n"
        "3. Validate and return pi.",
    )

    # Chapter 5
    _add_h1(doc, "5. 5-City Arithmetic Hand Trace (Verified Against solve_aco)")
    _add_para(
        doc,
        "To verify every mathematical step of Ant System, a 1-iteration trace was executed on a 5-city Euclidean "
        "instance: A(0,0), B(3,0), C(3,4), D(0,4), E(6,4) with m = 3 ants, T = 1, α = 1.0, β = 2.0, ρ = 0.5, Q = 100.0, "
        "τ₀ = 1.0, use_2opt = False, and seed = 4014. Every step below is asserted programmatically by scripts/verify_hand_trace.py.",
    )
    dist_rows = [
        ["A", "0.000000", "3.000000", "5.000000", "4.000000", "7.211103"],
        ["B", "3.000000", "0.000000", "4.000000", "5.000000", "5.000000"],
        ["C", "5.000000", "4.000000", "0.000000", "3.000000", "3.000000"],
        ["D", "4.000000", "5.000000", "3.000000", "0.000000", "6.000000"],
        ["E", "7.211103", "5.000000", "3.000000", "6.000000", "0.000000"],
    ]
    _add_styled_table(
        doc,
        ["City", "A", "B", "C", "D", "E"],
        dist_rows,
        col_widths=[0.8, 1.1, 1.1, 1.1, 1.1, 1.1],
        right_align_cols={1, 2, 3, 4, 5},
    )
    trace_rows = [
        ["Ant 1 (start A)", "A -> D -> E -> C -> B -> A", "20.000000", "5.000000"],
        ["Ant 2 (start B)", "B -> A -> D -> C -> E -> B", "18.000000 (Best)", "5.555556"],
        ["Ant 3 (start B)", "B -> E -> A -> D -> C -> B", "23.211103", "4.308283"],
    ]
    _add_styled_table(
        doc,
        ["Ant", "Constructed Tour", "Tour Length L_k", "Deposit Q / L_k"],
        trace_rows,
        col_widths=[1.4, 2.3, 1.4, 1.3],
        right_align_cols={2, 3},
    )
    _add_para(
        doc,
        "After evaporation by (1 - rho) = 0.5 (baseline 0.500000 on all off-diagonal edges) and symmetric deposits, "
        "edge (A, D) receives deposits from all three ants (0.5 + 5.000000 + 5.555556 + 4.308283 = 15.363839), "
        "edges (A, B) and (C, E) rise to 11.055556, (B, E) and (C, D) to 10.363839, (B, C) to 9.808283, "
        "(D, E) to 5.500000, (A, E) to 4.808283, and unused edges (A, C), (B, D) remain at 0.500000.",
    )

    # Chapter 6
    _add_h1(doc, "6. Algorithmic Complexity Analysis")
    _add_para(
        doc,
        "Let n = |V| denote city count, m = num_ants, T = num_iterations, and P the number of 2-opt neighborhood passes. "
        "Table 6.1 summarizes the derived asymptotic bounds across all implemented solvers.",
    )
    comp_rows = [
        ["Brute Force (n<=12)", "Omega((n-1)!)", "Theta(n!)", "Theta(n!)", "Theta(n^2)", "Yes"],
        ["Held-Karp DP (n<=20)", "Theta(n^2 2^n)", "Theta(n^2 2^n)", "Theta(n^2 2^n)", "Theta(n 2^n)", "Yes"],
        ["Nearest Neighbour (1-start)", "Omega(n)", "Theta(n^2)", "Theta(n^2)", "Theta(n^2)", "No"],
        ["Nearest Neighbour (Multi)", "Omega(n^2)", "Theta(n^3)", "Theta(n^3)", "Theta(n^2)", "No"],
        ["ACO (Ant System)", "Omega(T(mn + n^2))", "Theta(T m n^2)", "Theta(T m n^2)", "Theta(n^2 + mn + T)", "No"],
        ["ACO + 2-opt", "Theta(T m n^2)", "O(T m P n^2)", "O(T m 2^O(n))*", "Theta(n^2 + mn + T)", "No"],
    ]
    _add_styled_table(
        doc,
        ["Algorithm", "Best Case", "Average Case", "Worst Case", "Space", "Exact"],
        comp_rows,
        col_widths=[1.5, 1.0, 1.0, 1.0, 1.3, 0.6],
    )
    _add_para(
        doc,
        "*Unbounded max_passes theoretical worst case for 2-opt on arbitrary weights; on 2D Euclidean instances, "
        "empirical runtime scales as a low-degree polynomial. Moving from Instance B (n=28) to Instance C (n=75), "
        "(75/28)^2 = 7.17x, and measured pure ACO runtime scales by 1.938135 / 0.276149 = 7.02x, closely confirming Theta(T m n^2).",
    )

    # Chapter 7
    _add_h1(doc, "7. Experimental Results & Visual Analysis")
    _add_h2(doc, "7.1 Exact & Greedy Baseline Results")
    base_table_rows = [
        [
            r["instance"],
            r["num_cities"],
            r["blocked_edges"],
            r["algorithm"],
            f"{float(r['length']):.6f}",
            f"{float(r['runtime_seconds']):.6f}",
        ]
        for r in baselines
    ]
    _add_styled_table(
        doc,
        ["Instance", "n", "Blocked", "Algorithm", "Tour Length", "Runtime (s)"],
        base_table_rows,
        col_widths=[1.0, 0.5, 0.7, 2.0, 1.1, 1.1],
        right_align_cols={1, 2, 4, 5},
    )

    _add_h2(doc, "7.2 Repeated ACO vs. ACO+2-opt Benchmarks (R = 20 Runs)")
    aco_table_rows = [
        [
            r["instance"],
            "ACO+2-opt" if r["use_2opt"] == "True" else "ACO",
            r["num_runs"],
            f"{float(r['best_length']):.6f}",
            f"{float(r['mean_length']):.6f}",
            f"{float(r['worst_length']):.6f}",
            f"{float(r['std_length']):.6f}",
            f"{float(r['mean_runtime_seconds']):.6f}",
        ]
        for r in aco_summary
    ]
    _add_styled_table(
        doc,
        ["Instance", "Solver", "Runs", "Best", "Mean", "Worst", "Std Dev", "Mean Time (s)"],
        aco_table_rows,
        col_widths=[0.9, 0.85, 0.45, 0.85, 0.85, 0.85, 0.8, 0.85],
        right_align_cols={2, 3, 4, 5, 6, 7},
    )
    _add_para(
        doc,
        "On Instance A (exact Held-Karp optimum 292.613601), pure ACO achieves a mean optimality gap of 0.1975% "
        "(best 0.0000%, worst 1.9747%), whereas ACO+2-opt reaches the exact global optimum on all 20/20 runs (0.0000% gap, "
        "std = 0.000000). By contrast, Nearest Neighbour (start=0) has a 15.4503% gap and NN Multi-start has a 5.4555% gap.",
    )
    _add_figure(doc, "02_best_routes.png", "Figure 2: Best Hamiltonian tours across Instances A-C comparing NN Multi-start, ACO, and ACO+2-opt.")
    _add_figure(doc, "03_aco_convergence.png", "Figure 3: Mean best-so-far convergence curves (+/-1 SD) over 30 iterations across 20 independent runs.")
    _add_figure(doc, "04_runtime_comparison.png", "Figure 4: Solver runtime comparison across Instances A-D on a log10 scale.")
    _add_figure(doc, "05_tour_length_comparison.png", "Figure 5: Tour-length comparison across baselines, ACO, and ACO+2-opt (+/-1 SD error bars).")
    _add_figure(doc, "06_repeated_run_boxplots.png", "Figure 6: Repeated-run tour-length distributions (R=20, seeds 4014-4033) with individual run scatter.")

    _add_h2(doc, "7.3 Paired 2-Opt Extension Comparison")
    two_opt_rows = [
        [
            r["instance"],
            f"{float(r['aco_mean']):.6f}",
            f"{float(r['aco_2opt_mean']):.6f}",
            f"{float(r['mean_improvement_pct']):.4f}%",
            f"{float(r['max_improvement_pct']):.4f}%",
            f"{r['wins_2opt']} / {r['ties']}",
            f"{float(r['runtime_overhead_factor']):.2f}x",
        ]
        for r in two_opt_cmp
    ]
    _add_styled_table(
        doc,
        ["Instance", "ACO Mean", "ACO+2-opt Mean", "Mean Impr.", "Max Impr.", "Wins / Ties", "Overhead"],
        two_opt_rows,
        col_widths=[0.9, 0.95, 1.05, 0.85, 0.85, 0.85, 0.75],
        right_align_cols={1, 2, 3, 4, 5, 6},
    )

    _add_h2(doc, "7.4 Parameter Sensitivity Analysis (Instance B, R = 10 Runs)")
    sens_rows = [
        [
            r["parameter"],
            r["value"],
            f"{float(r['best_length']):.6f}",
            f"{float(r['mean_length']):.6f}",
            f"{float(r['worst_length']):.6f}",
            f"{float(r['std_length']):.6f}",
            f"{float(r['mean_runtime_seconds']):.6f}",
        ]
        for r in sensitivity
    ]
    _add_styled_table(
        doc,
        ["Parameter", "Value", "Best", "Mean", "Worst", "Std Dev", "Mean Time (s)"],
        sens_rows,
        col_widths=[0.9, 0.6, 1.0, 1.0, 1.0, 0.95, 0.95],
        right_align_cols={1, 2, 3, 4, 5, 6},
    )
    _add_figure(doc, "07_parameter_sensitivity.png", "Figure 7: One-factor-at-a-time (OFAT) parameter sensitivity on Instance B (alpha, beta, rho, num_ants).")

    _add_h2(doc, "7.5 Blocked-Road Adaptation (Instance D)")
    inst_d_rows = [
        [
            r["solver"],
            f"{float(r['best_length']):.6f}",
            f"{float(r['mean_length']):.6f}",
            f"+{float(r['penalty_vs_instance_b_mean_pct']):.2f}%" if r["penalty_vs_instance_b_mean_pct"] else "--",
            f"{float(r['improvement_vs_nn0_pct']):.2f}%",
        ]
        for r in inst_d_cmp
    ]
    _add_styled_table(
        doc,
        ["Solver", "Best Length", "Mean Length", "Detour vs Inst B", "Impr. vs NN(0)"],
        inst_d_rows,
        col_widths=[1.8, 1.15, 1.15, 1.15, 1.15],
        right_align_cols={1, 2, 3, 4},
    )
    _add_figure(doc, "08_instance_d_blocked_roads.png", "Figure 8: Blocked-road adaptation comparing Instance B and Instance D (3 blocked edges highlighted).")

    # Chapter 8: 12 Q&As
    _add_h1(doc, "8. Analytical Discussion (12 Core DAA & Experimental Questions)")
    qas = [
        ("Q1. Why is TSP NP-hard, and why do exact solvers fail on Instance C (n=75)?",
         "Karp (1972) reduced Hamiltonian Cycle to TSP, proving NP-hardness. Brute Force (Theta(n!)) would require 74!/2 ~= 1.65e107 tours at n=75, and Held-Karp (Theta(n^2 2^n)) would require 2^74 ~= 1.89e22 subset masks. On Instance A (n=9), Brute Force takes 0.030376 s and Held-Karp 0.003146 s, confirming exact methods are only viable for small n."),
        ("Q2. How does Held-Karp DP improve over Brute Force, and what is its bottleneck?",
         "Held-Karp exploits optimal substructure via bitmask memoization dp[mask, j], reducing (n-1)! permutations to 2^(n-1)(n-1) states (9.66x faster than Brute Force on Instance A). However, Theta(n 2^n) space becomes the immediate bottleneck: at n=28, 27 * 2^27 * 12 bytes ~= 43.5 GB RAM."),
        ("Q3. How close does ACO get to the exact optimum on Instance A?",
         "Against the Held-Karp optimum of 292.613601, pure ACO achieves 0.1975% mean gap (best 292.613601, worst 298.391836), while ACO+2-opt achieves 0.0000% gap across all 20/20 runs—far outperforming NN (15.4503% gap) and NN Multi-start (5.4555% gap)."),
        ("Q4. Why does pure ACO trail NN Multi-start on Instance C (n=75), and how does 2-opt fix it?",
         "With 20 ants and 30 iterations (600 tours) over 2,775 edges, pure ACO trails NN Multi-start slightly (mean 753.033902 vs 747.144257, std 22.794463). Adding 2-opt uncrosses every tour before deposit, cutting mean length by 11.63% to 664.893119 (11.01% better than NN Multi-start) and reducing std dev by 86.3% to 3.118984."),
        ("Q5. How does pheromone exponent alpha affect performance?",
         "alpha = 1.0 yields the best balance (mean 399.809479, std 6.381184). Too low (alpha = 0.5) ignores pheromone memory (mean 440.535464); too high (alpha = 2.0, 3.0) causes premature convergence and triples variance (std 16.00-19.02)."),
        ("Q6. How does heuristic exponent beta affect performance?",
         "Increasing beta from 1.0 to 3.0 improves mean length from 429.349761 to 394.003424 (-8.23%) and cuts std dev by 76.6% (13.99 -> 3.28), with slight diminishing returns at beta = 5.0 (394.717570)."),
        ("Q7. How does evaporation rate rho govern exploration vs. exploitation?",
         "Under a 30-iteration budget, rho = 0.8 performs best (mean 395.688684, std 3.375277) because rapid evaporation clears early suboptimal trails quickly, whereas lower rho (0.1) retains stale trails longer (mean 400.874913)."),
        ("Q8. How does colony size m affect quality, variance, and runtime?",
         "Increasing num_ants from 5 to 40 monotonically improves mean length (418.742693 → 394.540314) and drops std dev by 77.4% (13.89 → 3.13), while runtime scales nearly linearly (0.068387 s → 0.624257 s) per Θ(T · m · n²)."),
        ("Q9. Why does ACO+2-opt reduce both length and variance, and at what cost?",
         "Memetic hybridization pairs ACO's global diversification with 2-opt's local uncrossing. Across 80 paired runs (20 per instance), ACO+2-opt achieved 62 wins and 18 ties (0 losses), reducing std dev to 0.000000 on Instances A, B, and D at a 1.67x-4.30x runtime overhead."),
        ("Q10. How do ACO and 2-opt adapt to blocked roads on Instance D?",
         "Both enforce feasibility structurally: ηᵢⱼ = 0 on blocked edges for ACO, and swap rejection if either new edge is blocked in two_opt. All 20/20 runs produced valid tours, incurring a +7.54% (ACO) and +7.76% (ACO+2-opt) detour penalty vs Instance B while beating NN(0) by 12.19% and 13.44%."),
        ("Q11. How does convergence evolve over iterations 1 to 30?",
         "On Instance C, pure ACO drops from 1468.393375 (Iter 1) to 753.033902 (Iter 30, -48.72%). ACO+2-opt starts at 690.287635 (already 8.3% better than pure ACO's final iteration) and refines to 664.893119 (-3.68%)."),
        ("Q12. What numerical stability safeguards exist in solve_aco?",
         "Five guards prevent runtime failures: _ZERO_DIST_ETA = 1e12 for zero-distance pairs, OverflowError handling in _edge_weight, uniform fallback in _roulette_select if weights <= 0, _MIN_PHEROMONE = 1e-15 floor after evaporation, and NoValidTourError if zero feasible tours complete."),
    ]
    for q_title, q_body in qas:
        _add_para(doc, " " + q_body, bold_prefix=q_title)

    # Chapter 9
    _add_h1(doc, "9. Conclusion & Future Work")
    _add_para(
        doc,
        "NatureRoute ACO demonstrates that Ant System coupled with blocked-edge-aware 2-opt local search provides a "
        "robust, scalable, and constraint-safe solver for the Symmetric TSP. On small instances it matches exact "
        "Held-Karp optimality with 100% consistency; on larger 75-city instances it overcomes pure Ant System variance "
        "to outperform multi-start greedy baselines by 11.01%; and on constrained graphs it guarantees 100% feasible "
        "routing. Future extensions include Max-Min Ant System (MMAS) pheromone bounds, candidate-list pruning for "
        "n > 500, and 3-opt / Lin-Kernighan local search.",
    )

    # References
    _add_h1(doc, "References")
    refs = [
        "[1] M. Dorigo, \"Optimization, Learning and Natural Algorithms,\" Ph.D. dissertation, Politecnico di Milano, Milan, Italy, 1992.",
        "[2] M. Dorigo, V. Maniezzo, and A. Colorni, \"Ant system: optimization by a colony of cooperating agents,\" IEEE Transactions on Systems, Man, and Cybernetics, Part B (Cybernetics), vol. 26, no. 1, pp. 29-41, 1996. doi: 10.1109/3477.484436.",
        "[3] M. Held and R. M. Karp, \"A dynamic programming approach to sequencing problems,\" Journal of the Society for Industrial and Applied Mathematics, vol. 10, no. 1, pp. 196-210, 1962. doi: 10.1137/0110015.",
        "[4] R. M. Karp, \"Reducibility among combinatorial problems,\" in Complexity of Computer Computations, R. E. Miller and J. W. Thatcher, Eds. New York: Plenum Press, 1972, pp. 85-103.",
        "[5] T. H. Cormen, C. E. Leiserson, R. L. Rivest, and C. Stein, Introduction to Algorithms, 3rd ed. Cambridge, MA: MIT Press, 2009. isbn: 978-0-262-03384-8.",
    ]
    for ref in refs:
        p = doc.add_paragraph(ref)
        p.paragraph_format.left_indent = Inches(0.3)
        p.paragraph_format.first_line_indent = Inches(-0.3)
        p.paragraph_format.space_after = Pt(4)

    doc.save(str(OUTPUT_DOCX))
    return OUTPUT_DOCX


if __name__ == "__main__":
    out = build_report()
    print(f"Generated academic report: {out} ({out.stat().st_size} bytes)")
