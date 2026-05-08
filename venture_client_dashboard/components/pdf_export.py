"""
pdf_export.py

Professional multi-page Venture Client evaluation report.
Layout:
  Page 1  — Cover: startup identity, overall score, recommendation,
             committee executive summary, qualifying checklist
  Page 2+ — Agent assessments (one section per agent, full reasoning per dimension)
  Last    — Committee decision + framework credit

All text passes through _s() for Latin-1 safety.
"""

from fpdf import FPDF
from datetime import datetime


# ─────────────────────────────────────────────────────────────────────────────
# Latin-1 sanitiser — must run before any text hits fpdf
# ─────────────────────────────────────────────────────────────────────────────

def _s(text) -> str:
    """Replace characters outside Latin-1 with ASCII approximations."""
    _MAP = {
        "–": "-",   # en dash
        "—": "-",   # em dash
        "’": "'",   # right single quote
        "‘": "'",   # left single quote
        "“": '"',   # left double quote
        "”": '"',   # right double quote
        "•": "-",   # bullet
        "€": "EUR", # euro sign
        "·": ".",   # middle dot
        "…": "...", # ellipsis
        " ": " ",   # non-breaking space
        "≤": "<=",  # less-than-or-equal
        "≥": ">=",  # greater-than-or-equal
        "×": "x",   # multiplication sign
        "✓": "OK",  # check mark
        "✗": "X",   # ballot x
        "●": "[H]", # black circle
        "◕": "[M]", # three-quarter circle
        "○": "[L]", # white circle
        "ü": "u",   # u-umlaut (u with two dots)  -- keep as u for safety
        "ä": "a",   # a-umlaut
        "ö": "o",   # o-umlaut
        "ß": "ss",  # eszett
        "™": "(TM)",# trademark
        "®": "(R)", # registered
    }
    s = str(text) if text is not None else ""
    for char, repl in _MAP.items():
        s = s.replace(char, repl)
    return s.encode("latin-1", errors="replace").decode("latin-1")


# ─────────────────────────────────────────────────────────────────────────────
# Report class
# ─────────────────────────────────────────────────────────────────────────────

class VCReport(FPDF):
    # Brand palette (RGB tuples)
    DARK  = (15,  17,  23)
    CARD  = (28,  35,  51)
    CARD2 = (22,  28,  42)
    GREEN = (46,  204, 113)
    AMBER = (243, 156, 18)
    RED   = (231, 76,  60)
    BLUE  = (52,  152, 219)
    TEXT  = (250, 250, 250)
    GREY  = (127, 140, 141)
    WHITE = (255, 255, 255)
    LIGHT = (189, 195, 199)

    REC_COLORS = {
        "Proceed to Pilot":   (46,  204, 113),
        "Further Evaluation": (243, 156, 18),
        "Decline":            (231, 76,  60),
    }
    STATUS_COLORS = {
        "green": (46,  204, 113),
        "amber": (243, 156, 18),
        "red":   (231, 76,  60),
    }
    SCORE_COLORS = {
        5: (46,  204, 113),
        4: (46,  204, 113),
        3: (52,  152, 219),
        2: (243, 156, 18),
        1: (231, 76,  60),
    }

    def setup_meta(self, startup_name: str, analyst: str, date_str: str):
        self._startup_name = startup_name
        self._analyst      = analyst
        self._date_str     = date_str

    def header(self):
        """Printed at top of every page automatically by fpdf2."""
        # Dark header bar
        self.set_fill_color(*self.CARD)
        self.rect(0, 0, 210, 14, "F")
        # Green left accent
        self.set_fill_color(*self.GREEN)
        self.rect(0, 0, 4, 14, "F")
        # company label
        self.set_xy(7, 3)
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(*self.GREEN)
        self.cell(60, 5, "Nexvia SE  |  Venture Client Unit")
        # Startup name (centre)
        self.set_xy(70, 3)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*self.LIGHT)
        name = _s(getattr(self, "_startup_name", "Evaluation Report"))
        self.cell(70, 5, name, align="C")
        # Date + analyst (right)
        self.set_xy(140, 3)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*self.GREY)
        meta = _s(f"{getattr(self, '_date_str', '')}  |  {getattr(self, '_analyst', '')}")
        self.cell(58, 5, meta, align="R")
        # Thin separator line
        self.set_draw_color(*self.CARD)
        self.set_line_width(0.3)
        self.line(0, 14, 210, 14)
        self.set_y(18)  # content starts here

    def footer(self):
        """Printed at bottom of every page automatically by fpdf2."""
        self.set_y(-12)
        self.set_fill_color(*self.CARD)
        self.rect(0, 285, 210, 12, "F")
        self.set_xy(12, 287)
        self.set_font("Helvetica", "", 7)
        self.set_text_color(*self.GREY)
        self.cell(90, 4, "CONFIDENTIAL  |  Nexvia SE Venture Client Unit")
        self.set_xy(100, 287)
        self.cell(98, 4, f"Page {self.page_no()}", align="R")

    # ── Helpers ───────────────────────────────────────────────────────────────

    def section_title(self, title: str):
        """Dark card section header."""
        self.set_fill_color(*self.CARD)
        self.rect(12, self.get_y(), 186, 9, "F")
        self.set_fill_color(*self.GREEN)
        self.rect(12, self.get_y(), 3, 9, "F")
        self.set_xy(17, self.get_y() + 1)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(*self.GREEN)
        self.cell(180, 6, _s(title.upper()))
        self.ln(12)

    def agent_header(self, icon_text: str, name: str, role: str, dimensions: str):
        """Reviewer name bar for each agent section."""
        y = self.get_y()
        self.set_fill_color(*self.CARD2)
        self.rect(12, y, 186, 12, "F")
        self.set_fill_color(*self.BLUE)
        self.rect(12, y, 3, 12, "F")
        self.set_xy(17, y + 1)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(*self.TEXT)
        self.cell(80, 5, _s(f"{icon_text}  {name}"))
        self.set_xy(17, y + 6)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*self.LIGHT)
        self.cell(80, 4, _s(role))
        self.set_xy(100, y + 3)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(*self.GREY)
        self.cell(96, 5, _s(f"Scope: {dimensions}"), align="R")
        self.ln(16)

    def dimension_block(self, dim_label: str, score: int, confidence: str,
                        source: str, reasoning: str):
        """One scored dimension card."""
        y = self.get_y()
        score_color = self.SCORE_COLORS.get(score, self.BLUE)
        conf_map = {"high": "[H] High", "medium": "[M] Med", "low": "[L] Low"}

        # Score box (left)
        self.set_fill_color(*score_color)
        self.rect(12, y, 18, 18, "F")
        self.set_xy(12, y + 2)
        self.set_font("Helvetica", "B", 18)
        self.set_text_color(*self.WHITE)
        self.cell(18, 10, str(score), align="C")
        self.set_xy(12, y + 11)
        self.set_font("Helvetica", "", 6)
        self.cell(18, 4, "/5", align="C")

        # Dimension name + confidence + source
        self.set_xy(33, y + 1)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(*self.TEXT)
        self.cell(100, 5, _s(dim_label))
        self.set_xy(33, y + 7)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*self.GREY)
        conf_label = _s(conf_map.get(confidence, confidence))
        src_label  = _s(source[:55])
        self.cell(165, 4, f"Confidence: {conf_label}   |   Source: {src_label}")

        # Reasoning (full text, wraps)
        self.set_xy(33, y + 13)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*self.LIGHT)
        self.set_right_margin(14)
        self.multi_cell(165, 4, _s(reasoning))
        self.set_right_margin(10)

        # Bottom border
        extra_h = max(0, self.get_y() - y - 18)
        self.set_draw_color(*self.CARD)
        self.set_line_width(0.2)
        self.line(12, self.get_y() + 2, 198, self.get_y() + 2)
        self.ln(5)


# ─────────────────────────────────────────────────────────────────────────────
# Main generator
# ─────────────────────────────────────────────────────────────────────────────

def generate_pdf_report(
    startup: dict,
    qualifying_result: dict,
    overall_result: dict,
    agent_reports: list = None,
    analyst_name: str = "Ravi Chaudhary"
) -> bytes:
    """
    Generates a multi-page professional PDF report.
    Returns PDF as bytes for st.download_button.
    """
    agent_reports = agent_reports or []
    date_str = datetime.now().strftime("%d %B %Y")
    ai_scores = startup.get("ai_scores", {})
    rec = overall_result.get("recommendation", "Further Evaluation")
    rec_color = VCReport.REC_COLORS.get(rec, VCReport.BLUE)
    score = overall_result.get("overall", 50)

    pdf = VCReport(orientation="P", unit="mm", format="A4")
    pdf.setup_meta(startup.get("name", "Startup"), analyst_name, date_str)
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.set_margins(12, 18, 12)

    # ══════════════════════════════════════════════════════════════════════════
    # PAGE 1 — COVER / EXECUTIVE SUMMARY
    # ══════════════════════════════════════════════════════════════════════════
    pdf.add_page()

    # ── Title block ──────────────────────────────────────────────────────────
    pdf.set_fill_color(*VCReport.DARK)
    pdf.rect(12, 18, 186, 22, "F")
    pdf.set_xy(16, 20)
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(*VCReport.TEXT)
    pdf.cell(120, 10, _s(startup.get("name", "Unknown Startup")))

    # Recommendation badge (right)
    pdf.set_fill_color(*rec_color)
    pdf.rect(138, 19, 58, 20, "F")
    pdf.set_xy(138, 21)
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(*VCReport.WHITE)
    pdf.cell(58, 9, _s(f"{score}/100"), align="C")
    pdf.set_xy(138, 30)
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(58, 5, _s(rec.upper()), align="C")

    # Startup descriptor line
    pdf.set_xy(16, 31)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(*VCReport.GREY)
    desc_short = _s(startup.get("description", "")[:120])
    pdf.cell(120, 5, desc_short)

    pdf.ln(28)

    # ── Key metrics row ───────────────────────────────────────────────────────
    metrics = [
        ("Founded",        _s(str(startup.get("founded_year", "N/A")))),
        ("HQ",             _s(startup.get("hq_location", "N/A"))),
        ("Stage",          _s(startup.get("funding_stage", "N/A"))),
        ("Raised",         _s(f"EUR {startup.get('total_raised_eur', 0):,}")),
        ("ARR",            _s(startup.get("arr_range", "N/A"))),
        ("Employees",      _s(str(startup.get("employees", "N/A")))),
    ]
    col_w = 186 / len(metrics)
    y_m = pdf.get_y()
    for i, (label, value) in enumerate(metrics):
        x = 12 + i * col_w
        pdf.set_fill_color(*VCReport.CARD)
        pdf.rect(x + 0.5, y_m, col_w - 1, 12, "F")
        pdf.set_xy(x + 1, y_m + 1)
        pdf.set_font("Helvetica", "", 7)
        pdf.set_text_color(*VCReport.GREY)
        pdf.cell(col_w - 2, 4, label, align="C")
        pdf.set_xy(x + 1, y_m + 5)
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_text_color(*VCReport.TEXT)
        pdf.cell(col_w - 2, 5, value, align="C")
    pdf.ln(17)

    # ── Score breakdown row ───────────────────────────────────────────────────
    breakdown = [
        ("Qualifying (20%)",    f"{overall_result.get('qualifying_contrib', 0):.1f} pts"),
        ("3Ts Matchmaking (30%)",  f"{overall_result.get('matchmaking_contrib', 0):.1f} pts"),
        ("Six Dimensions (50%)",   f"{overall_result.get('selection_contrib', 0):.1f} pts"),
        ("OVERALL SCORE",       f"{score} / 100"),
    ]
    y_b = pdf.get_y()
    bw = 186 / 4
    for i, (label, value) in enumerate(breakdown):
        x = 12 + i * bw
        is_total = i == 3
        fill = VCReport.GREEN if is_total else VCReport.CARD2
        pdf.set_fill_color(*fill)
        pdf.rect(x + 0.5, y_b, bw - 1, 14, "F")
        pdf.set_xy(x + 1, y_b + 1)
        pdf.set_font("Helvetica", "", 7)
        pdf.set_text_color(*VCReport.GREY if not is_total else VCReport.DARK)
        pdf.cell(bw - 2, 4, _s(label), align="C")
        pdf.set_xy(x + 1, y_b + 6)
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(*VCReport.TEXT if not is_total else VCReport.DARK)
        pdf.cell(bw - 2, 6, _s(value), align="C")
    pdf.ln(19)

    # ── Problem statement ─────────────────────────────────────────────────────
    pdf.section_title("Problem Statement — What Nexvia is Trying to Solve")
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(*VCReport.LIGHT)
    problem = _s(startup.get("problem_statement", "Not specified"))
    pdf.set_xy(12, pdf.get_y())
    pdf.multi_cell(186, 5, problem)
    pdf.ln(5)

    # ── Committee executive summary ───────────────────────────────────────────
    committee_note = _s(ai_scores.get("committee_note", "")
                        or ai_scores.get("recommendation_reason", ""))
    if committee_note:
        pdf.section_title("Committee Executive Summary — Heinrich Bauer, CIO")
        pdf.set_fill_color(*VCReport.CARD2)
        pdf.rect(12, pdf.get_y(), 186, 3, "F")
        pdf.ln(4)
        pdf.set_font("Helvetica", "I", 9)
        pdf.set_text_color(*VCReport.LIGHT)
        pdf.set_x(14)
        pdf.multi_cell(182, 5, committee_note)
        pdf.ln(4)

    # ── Qualifying checklist ──────────────────────────────────────────────────
    pdf.section_title("Qualifying Checklist — Minimum Requirements Gate")
    criteria = qualifying_result.get("criteria", {})
    STATUS_LABELS = {"green": "PASS", "amber": "CHECK", "red": "FAIL"}
    row_h = 10
    for ckey, crit in criteria.items():
        s = crit.get("status", "amber")
        sc = VCReport.STATUS_COLORS.get(s, VCReport.GREY)
        badge = STATUS_LABELS.get(s, "?")
        y_row = pdf.get_y()

        # Badge cell
        pdf.set_fill_color(*sc)
        pdf.rect(12, y_row, 22, row_h, "F")
        pdf.set_xy(12, y_row + 2)
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_text_color(*VCReport.WHITE)
        pdf.cell(22, 5, badge, align="C")

        # Criterion name
        pdf.set_xy(36, y_row + 1)
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_text_color(*VCReport.TEXT)
        pdf.cell(45, 4, _s(crit.get("label", "")))

        # Note text (wraps)
        pdf.set_xy(83, y_row + 1)
        pdf.set_font("Helvetica", "", 8)
        pdf.set_text_color(*VCReport.LIGHT)
        pdf.set_right_margin(14)
        start_y = pdf.get_y()
        pdf.multi_cell(113, 4, _s(crit.get("note", "")))
        pdf.set_right_margin(10)
        used_h = max(row_h, pdf.get_y() - start_y + 2)

        # Row bottom border
        pdf.set_draw_color(*VCReport.CARD)
        pdf.set_line_width(0.2)
        pdf.line(12, pdf.get_y() + 1, 198, pdf.get_y() + 1)
        pdf.ln(3)

    # ══════════════════════════════════════════════════════════════════════════
    # PAGE 2+ — AGENT ASSESSMENTS
    # Each agent gets its own section; dimensions get a full reasoning block
    # ══════════════════════════════════════════════════════════════════════════

    # Mapping from role to dimensions
    AGENT_DIMS = {
        "Innovation Scout":        [("team",          "Team"),
                                    ("traction",      "Traction"),
                                    ("technology",    "Technology")],
        "Business Unit Director":  [("desirability",  "Desirability"),
                                    ("feasibility",   "Feasibility"),
                                    ("viability",     "Viability")],
        "Risk & Compliance Officer":[("compatibility", "Compatibility"),
                                     ("capability",   "Capability"),
                                     ("contextuality","Contextuality")],
    }

    # Build lookup by agent role
    agent_by_role = {r.get("role", ""): r for r in agent_reports}

    for role, dims in AGENT_DIMS.items():
        # Check if we have any scores for these dimensions
        has_scores = any(d[0] in ai_scores for d, _ in [(d, None) for d in dims])
        if not has_scores:
            continue

        pdf.add_page()
        report = agent_by_role.get(role, {})

        # Agent header bar
        icon_map = {
            "Innovation Scout":         "[Scout]",
            "Business Unit Director":   "[BU Dir]",
            "Risk & Compliance Officer":"[Risk]",
        }
        pdf.agent_header(
            icon_text  = icon_map.get(role, "[Agent]"),
            name       = report.get("agent", role),
            role       = role,
            dimensions = report.get("dimensions", "")
        )

        # Agent summary paragraph
        summary = _s(report.get("summary", ""))
        if summary:
            pdf.set_fill_color(*VCReport.CARD2)
            y_s = pdf.get_y()
            pdf.set_xy(12, y_s)
            pdf.set_font("Helvetica", "B", 8)
            pdf.set_text_color(*VCReport.GREY)
            pdf.cell(186, 5, "AGENT SUMMARY")
            pdf.ln(6)
            pdf.set_font("Helvetica", "I", 9)
            pdf.set_text_color(*VCReport.LIGHT)
            pdf.set_x(12)
            pdf.multi_cell(186, 5, summary)
            pdf.ln(5)
            pdf.set_draw_color(*VCReport.CARD)
            pdf.set_line_width(0.4)
            pdf.line(12, pdf.get_y(), 198, pdf.get_y())
            pdf.ln(6)

        # Dimension blocks
        for dim_key, dim_label in dims:
            if dim_key not in ai_scores:
                continue
            dim = ai_scores[dim_key]
            pdf.dimension_block(
                dim_label  = dim_label,
                score      = dim.get("score", 3),
                confidence = dim.get("confidence", "low"),
                source     = dim.get("source", "insufficient data"),
                reasoning  = dim.get("reasoning", "No reasoning provided.")
            )

    # ══════════════════════════════════════════════════════════════════════════
    # FINAL PAGE — COMMITTEE DECISION
    # ══════════════════════════════════════════════════════════════════════════
    pdf.add_page()

    pdf.section_title("Venture Client Committee — Final Decision")

    # Large recommendation box
    pdf.set_fill_color(*rec_color)
    pdf.rect(12, pdf.get_y(), 186, 28, "F")
    pdf.set_xy(12, pdf.get_y() + 3)
    pdf.set_font("Helvetica", "B", 26)
    pdf.set_text_color(*VCReport.WHITE)
    pdf.cell(186, 14, _s(rec.upper()), align="C")
    pdf.set_xy(12, pdf.get_y() + 14)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(186, 6, _s(f"Overall Score: {score} / 100"), align="C")
    pdf.ln(32)

    # Recommendation reason
    rec_reason = _s(ai_scores.get("recommendation_reason", ""))
    if rec_reason:
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_text_color(*VCReport.GREEN)
        pdf.set_x(12)
        pdf.cell(186, 5, "DECISIVE EVIDENCE")
        pdf.ln(6)
        pdf.set_font("Helvetica", "I", 10)
        pdf.set_text_color(*VCReport.TEXT)
        pdf.set_x(12)
        pdf.multi_cell(186, 6, _s(f'"{rec_reason}"'))
        pdf.ln(6)

    # Full committee note
    if committee_note:
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_text_color(*VCReport.GREEN)
        pdf.set_x(12)
        pdf.cell(186, 5, "COMMITTEE NOTES")
        pdf.ln(6)
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(*VCReport.LIGHT)
        pdf.set_x(12)
        pdf.multi_cell(186, 5, committee_note)
        pdf.ln(6)

    # Committee member names (if available)
    committee_agent = agent_by_role.get("CIO / Committee Chair", {})
    if committee_agent:
        pdf.ln(4)
        pdf.set_draw_color(*VCReport.CARD)
        pdf.set_line_width(0.3)
        pdf.line(12, pdf.get_y(), 198, pdf.get_y())
        pdf.ln(5)
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_text_color(*VCReport.GREY)
        pdf.set_x(12)
        pdf.cell(186, 5, "EVALUATION COMMITTEE")
        pdf.ln(7)
        members = [
            ("Maria Chen",       "Innovation Scout"),
            ("Klaus Weber",      "Business Unit Director"),
            ("Dr. Anna Muller",  "Risk & Compliance Officer"),
            ("Heinrich Bauer",   "CIO / Committee Chair"),
        ]
        col_w2 = 186 / 2
        for i, (name, role) in enumerate(members):
            x = 12 + (i % 2) * col_w2
            y_c = pdf.get_y()
            pdf.set_xy(x, y_c)
            pdf.set_font("Helvetica", "B", 9)
            pdf.set_text_color(*VCReport.TEXT)
            pdf.cell(col_w2 - 2, 4, _s(name))
            pdf.set_xy(x, y_c + 4)
            pdf.set_font("Helvetica", "", 8)
            pdf.set_text_color(*VCReport.GREY)
            pdf.cell(col_w2 - 2, 4, _s(role))
            if i % 2 == 1:
                pdf.ln(10)
        pdf.ln(6)

    # Framework credit footer on last page
    pdf.set_draw_color(*VCReport.CARD)
    pdf.line(12, pdf.get_y(), 198, pdf.get_y())
    pdf.ln(4)
    pdf.set_font("Helvetica", "", 7)
    pdf.set_text_color(*VCReport.GREY)
    pdf.set_x(12)
    pdf.multi_cell(186, 4,
        "Evaluation methodology: Gutmann, Greiss & Huttenhein (2024). "
        "Venture Clienting. Kogan Page. "
        "This report was generated by an AI-assisted evaluation committee and "
        "should be reviewed by a qualified analyst before making investment decisions.")

    return bytes(pdf.output())
