import io
from datetime import datetime, timezone
from typing import Any, Dict, Optional
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

# Unicode-capable font so non-Latin names/details render instead of being dropped.
# Bitstream Vera ships with reportlab, so there is no extra install or file to deploy.
_REGULAR = "Helvetica"
_BOLD = "Helvetica-Bold"
for _name, _file, _fallback in (("HireLensSans", "Vera.ttf", _REGULAR), ("HireLensSans-Bold", "VeraBd.ttf", _BOLD)):
    try:
        pdfmetrics.registerFont(TTFont(_name, _file))
    except Exception:  # pragma: no cover - only if reportlab packaging changes
        pass
else:
    _REGULAR, _BOLD = "HireLensSans", "HireLensSans-Bold"

# Sage Field palette (matches the web app)
C_FOREST = colors.HexColor("#40513B")
C_SAGE = colors.HexColor("#609966")
C_SOFT = colors.HexColor("#9DC08B")
C_CANVAS = colors.HexColor("#EDF1D6")
C_PAPER = colors.HexColor("#F8FAEC")
C_LINE = colors.HexColor("#C9D5B2")
C_INK = colors.HexColor("#26301F")
C_INK_2 = colors.HexColor("#40513B")
C_INK_3 = colors.HexColor("#6E7B64")
C_BAD = colors.HexColor("#A83D28")
C_WARN = colors.HexColor("#8A5F17")


def _safe_str(val: Any) -> str:
    """Convert any value to a clean string."""
    if val is None:
        return "N/A"
    return str(val).strip()


def _esc(val: Any) -> str:
    """Escape user/data text before it goes into a ReportLab Paragraph (XML markup)."""
    return escape(_safe_str(val), {'"': "&quot;", "'": "&apos;"})


def _join_escaped(values: Any) -> str:
    return ", ".join(_esc(v) for v in values) if values else ""


def _dedupe_key(val: Any) -> str:
    return " ".join(_safe_str(val).lower().split())


def generate_analysis_pdf_report(
    analysis_data: Dict[str, Any],
    candidate_name: Optional[str] = None,
    resume_filename: Optional[str] = None,
    job_title: Optional[str] = None,
    analysis_id: Optional[str] = None,
) -> bytes:
    """
    Generate an in-memory PDF report from stored analysis data.
    Does NOT rerun the matching pipeline; uses strictly existing stored results.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=letter, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "DocTitle", parent=styles["Normal"], fontName=_BOLD, fontSize=20, leading=24, textColor=C_INK
    )
    brand_style = ParagraphStyle(
        "DocBrand", parent=styles["Normal"], fontName=_BOLD, fontSize=12, leading=15, textColor=C_FOREST
    )
    h2_style = ParagraphStyle(
        "SectionHeader", parent=styles["Normal"], fontName=_BOLD, fontSize=12, leading=16,
        textColor=C_INK, spaceBefore=8, spaceAfter=4,
    )
    body_style = ParagraphStyle(
        "BodyTextCustom", parent=styles["Normal"], fontName=_REGULAR, fontSize=8.5, leading=11.5,
        textColor=C_INK_2,
    )
    table_cell = ParagraphStyle(
        "TableCell", parent=styles["Normal"], fontName=_REGULAR, fontSize=8, leading=10.5, textColor=C_INK_2
    )
    table_cell_bold = ParagraphStyle(
        "TableCellBold", parent=styles["Normal"], fontName=_BOLD, fontSize=8, leading=10.5, textColor=C_INK
    )
    meta_sub = ParagraphStyle(
        "MetaSub", parent=styles["Normal"], fontName=_REGULAR, fontSize=7.5, leading=9.5, textColor=C_INK_3
    )

    table_style_base = TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), C_CANVAS),
        ("BOX", (0, 0), (-1, -1), 0.75, C_LINE),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, C_LINE),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ])

    story = []

    # 1. Header & branding
    resolved_id = analysis_id or analysis_data.get("id") or analysis_data.get("analysis_id")
    header_data = [
        [
            Paragraph("HireLens", brand_style),
            Paragraph(
                f"Report generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}", meta_sub
            ),
        ],
        [
            Paragraph("Resume Analysis &amp; Job Match Report", title_style),
            Paragraph(
                f"Analysis ID: {_esc(_safe_str(resolved_id)[:12])}",
                meta_sub,
            ),
        ],
    ]
    t_header = Table(header_data, colWidths=[380, 160])
    t_header.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(t_header)
    story.append(Spacer(1, 6))
    story.append(HRFlowable(width="100%", thickness=1.5, color=C_FOREST, spaceBefore=2, spaceAfter=8))

    # 2. Overview
    resolved_job = job_title or analysis_data.get("job_title") or "Target Job Match Evaluation"
    resolved_filename = resume_filename or analysis_data.get("resume_filename") or "Candidate Resume"
    resolved_candidate = candidate_name or "Candidate"

    meta_table_data = [
        [
            Paragraph("<b>Target position:</b>", table_cell_bold),
            Paragraph(_esc(resolved_job), table_cell),
            Paragraph("<b>Candidate:</b>", table_cell_bold),
            Paragraph(_esc(resolved_candidate), table_cell),
        ],
        [
            Paragraph("<b>Resume file:</b>", table_cell_bold),
            Paragraph(_esc(resolved_filename), table_cell),
            Paragraph("<b>Method:</b>", table_cell_bold),
            Paragraph("Deterministic rules + term-frequency cosine", table_cell),
        ],
    ]
    t_meta = Table(meta_table_data, colWidths=[90, 180, 95, 175])
    t_meta.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), C_PAPER),
        ("BOX", (0, 0), (-1, -1), 0.75, C_LINE),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, C_LINE),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 10))

    # 3. Score breakdown
    overall_score = float(analysis_data.get("overall_score", 0.0) or 0.0)
    breakdown = analysis_data.get("score_breakdown", {}) or {}
    weights = analysis_data.get("weights", {}) or {}

    skill_score = float(breakdown.get("skill_score", 0.0) or 0.0)
    text_score = float(breakdown.get("text_similarity_score", 0.0) or 0.0)
    exp_score = float(breakdown.get("experience_score", 0.0) or 0.0)
    ats_score = float(breakdown.get("ats_quality_score", 0.0) or 0.0)

    w_skill = int(float(weights.get("skill", 0.40)) * 100)
    w_text = int(float(weights.get("text_similarity", 0.30)) * 100)
    w_exp = int(float(weights.get("experience", 0.15)) * 100)
    w_ats = int(float(weights.get("ats", 0.15)) * 100)

    story.append(Paragraph("Overall match score and sub-scores", h2_style))

    score_box_data = [
        [
            Paragraph(
                f"<font size=22 color='{C_FOREST.hexval()}'><b>{overall_score:.1f}%</b></font>"
                f"<br/><font size=7 color='{C_INK_3.hexval()}'>COMPOSITE SCORE</font>",
                ParagraphStyle("ScoreLg", parent=body_style, alignment=1),
            ),
            Paragraph(
                f"<b>Skill match ({w_skill}% weight):</b> {skill_score:.1f}%<br/>"
                f"<b>Text similarity ({w_text}% weight):</b> {text_score:.1f}%<br/>"
                f"<b>Experience &amp; education ({w_exp}% weight):</b> {exp_score:.1f}%<br/>"
                f"<b>ATS structure ({w_ats}% weight):</b> {ats_score:.1f}%",
                body_style,
            ),
        ]
    ]
    t_score = Table(score_box_data, colWidths=[140, 400])
    t_score.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), C_PAPER),
        ("BOX", (0, 0), (-1, -1), 1, C_SAGE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(t_score)
    story.append(Spacer(1, 10))

    # 4. Role recommendations
    roles = analysis_data.get("role_recommendations", []) or []
    if roles:
        story.append(Paragraph("Role fit", h2_style))
        story.append(Paragraph(
            "Alignment between your skills and standard technical role profiles "
            "(evaluated independently from this job description):",
            meta_sub,
        ))
        story.append(Spacer(1, 4))

        role_table_data = [[
            Paragraph("<b>Role</b>", table_cell_bold),
            Paragraph("<b>Score</b>", table_cell_bold),
            Paragraph("<b>Fit</b>", table_cell_bold),
            Paragraph("<b>Matched skills</b>", table_cell_bold),
            Paragraph("<b>Skills to strengthen</b>", table_cell_bold),
        ]]
        for r in roles[:5]:
            role_table_data.append([
                Paragraph(_esc(r.get("role", "N/A")), table_cell_bold),
                Paragraph(f"{float(r.get('score', 0) or 0):.1f}%", table_cell),
                Paragraph(_esc(r.get("fit_level", "N/A")), table_cell),
                Paragraph(_join_escaped(r.get("matched_skills")) or "None detected", table_cell),
                Paragraph(_join_escaped((r.get("missing_core_skills") or [])[:4]) or "None", table_cell),
            ])

        t_roles = Table(role_table_data, colWidths=[105, 45, 65, 160, 165])
        t_roles.setStyle(table_style_base)
        story.append(t_roles)
        story.append(Spacer(1, 10))

    # 5. Skill match & gaps
    matching_skills = analysis_data.get("matching_skills", []) or []
    prioritized_gaps = analysis_data.get("prioritized_skill_gaps", []) or []

    story.append(Paragraph("Skills and gaps", h2_style))
    story.append(Paragraph(
        f"<b>Matched skills ({len(matching_skills)}):</b> "
        f"{_join_escaped(matching_skills) or 'No direct skill matches detected.'}",
        body_style,
    ))
    story.append(Spacer(1, 4))

    if prioritized_gaps:
        gap_table_data = [[
            Paragraph("<b>Missing skill</b>", table_cell_bold),
            Paragraph("<b>Priority</b>", table_cell_bold),
            Paragraph("<b>Category</b>", table_cell_bold),
            Paragraph("<b>Requirement</b>", table_cell_bold),
            Paragraph("<b>Suggested action</b>", table_cell_bold),
        ]]
        for gap in prioritized_gaps[:8]:
            prio = _safe_str(gap.get("priority", "medium")).upper()
            prio_color = C_BAD if prio == "HIGH" else (C_WARN if prio == "MEDIUM" else C_INK_2)
            gap_table_data.append([
                Paragraph(_esc(gap.get("skill", "N/A")), table_cell_bold),
                Paragraph(f"<font color='{prio_color.hexval()}'><b>{_esc(prio)}</b></font>", table_cell),
                Paragraph(_esc(gap.get("category", "N/A")), table_cell),
                Paragraph(_esc(_safe_str(gap.get("required_or_preferred", "N/A")).title()), table_cell),
                Paragraph(_esc(gap.get("action", "N/A")), table_cell),
            ])

        t_gaps = Table(gap_table_data, colWidths=[72, 54, 58, 72, 284])
        t_gaps.setStyle(table_style_base)
        story.append(t_gaps)
        story.append(Spacer(1, 10))

    # 6. ATS health
    ats_breakdown = analysis_data.get("ats_breakdown", {}) or {}
    ats_details = ats_breakdown.get("details", {}) or {}
    ats_recs = analysis_data.get("ats_recommendations", []) or []

    sec_comp = float(ats_details.get("section_completeness_score", 0.0) or 0.0)
    verb_score = float(ats_details.get("action_verb_score", 0.0) or 0.0)
    metric_count = int(ats_details.get("metrics_count", 0) or 0)
    sections_found = _join_escaped(ats_details.get("sections_found")) or "None"
    sections_missing = _join_escaped(ats_details.get("sections_missing")) or "None"

    story.append(Paragraph("Resume structure (ATS)", h2_style))
    t_ats_sum = Table(
        [[
            Paragraph(f"<b>Structure score:</b> {float(ats_breakdown.get('score', 0) or 0):.1f}%", body_style),
            Paragraph(f"<b>Sections:</b> {sec_comp:.1f}%", body_style),
            Paragraph(f"<b>Action verbs:</b> {verb_score:.1f}%", body_style),
            Paragraph(f"<b>Metrics:</b> {metric_count} detected", body_style),
        ]],
        colWidths=[135, 135, 135, 135],
    )
    t_ats_sum.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), C_PAPER),
        ("BOX", (0, 0), (-1, -1), 0.75, C_LINE),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(t_ats_sum)
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        f"<b>Sections found:</b> {sections_found} | <b>Missing:</b> {sections_missing}", meta_sub
    ))
    story.append(Spacer(1, 4))

    # 7. Improvement roadmap. Unified list already contains the ATS items, so skip
    # anything already printed above instead of printing it twice.
    unified = analysis_data.get("unified_recommendations", []) or []
    seen_titles = {_dedupe_key(r.get("title")) for r in ats_recs}
    roadmap = [r for r in unified if _dedupe_key(r.get("title")) not in seen_titles]
    if roadmap:
        story.append(Spacer(1, 6))
        heading = Paragraph("Improvement roadmap", h2_style)
        for idx, rec in enumerate(roadmap[:6], start=1):
            prio = _safe_str(rec.get("priority", "medium")).upper()
            rec_type = _safe_str(rec.get("type", "General")).replace("_", " ").title()
            item = Paragraph(
                f"<b>{idx}. [{_esc(rec_type)}] {_esc(rec.get('title', 'Suggestion'))}</b> "
                f"- <i>{_esc(prio)} priority</i><br/>"
                f"<b>Reason:</b> {_esc(rec.get('reason', ''))}<br/>"
                f"<b>Action:</b> {_esc(rec.get('action', ''))}",
                body_style,
            )
            # Keep the heading with the first item and each item whole, so neither is orphaned.
            story.append(KeepTogether([heading, item] if idx == 1 else [item]))
            story.append(Spacer(1, 3.5))

    # Footer
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=0.5, color=C_LINE, spaceBefore=4, spaceAfter=4))
    story.append(Paragraph(
        "<b>HireLens</b> — Explainable resume analysis. Weights: 40% skill match, 30% text similarity, "
        "15% experience and education, 15% structure. Generated from your saved results.",
        meta_sub,
    ))

    doc.build(story)
    return buffer.getvalue()
