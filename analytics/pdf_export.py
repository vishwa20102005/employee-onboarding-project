"""
pdf_export.py
──────────────
Generates professional PDF reports using ReportLab.
Supports: onboarding plans, skill gap reports, chat history, and learning paths.
"""

import io
import json
import logging
from datetime import datetime
from typing import List, Dict, Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak,
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT

logger = logging.getLogger(__name__)

# ── Style helpers ─────────────────────────────────────────────────────────────
BRAND_BLUE = colors.HexColor("#1E3A5F")
BRAND_ACCENT = colors.HexColor("#2E86AB")
BRAND_LIGHT = colors.HexColor("#F0F4F8")

def _styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        "BrandTitle",
        parent=styles["Title"],
        textColor=BRAND_BLUE,
        fontSize=22,
        spaceAfter=6,
        alignment=TA_CENTER,
    ))
    styles.add(ParagraphStyle(
        "SectionHead",
        parent=styles["Heading1"],
        textColor=BRAND_BLUE,
        fontSize=14,
        spaceBefore=12,
        spaceAfter=4,
    ))
    styles.add(ParagraphStyle(
        "SubHead",
        parent=styles["Heading2"],
        textColor=BRAND_ACCENT,
        fontSize=12,
        spaceBefore=8,
        spaceAfter=2,
    ))
    styles.add(ParagraphStyle(
        "BodyText2",
        parent=styles["Normal"],
        fontSize=10,
        spaceAfter=3,
        leading=14,
    ))
    return styles


def _header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica-Bold", 8)
    canvas.setFillColor(BRAND_BLUE)
    canvas.drawString(2 * cm, A4[1] - 1.2 * cm, "AI Employee Onboarding Copilot")
    canvas.drawRightString(A4[0] - 2 * cm, A4[1] - 1.2 * cm, f"Generated: {datetime.now().strftime('%d %b %Y')}")
    canvas.setStrokeColor(BRAND_ACCENT)
    canvas.line(2 * cm, A4[1] - 1.5 * cm, A4[0] - 2 * cm, A4[1] - 1.5 * cm)
    # Footer
    canvas.drawCentredString(A4[0] / 2, 1 * cm, f"Page {doc.page}")
    canvas.restoreState()


# ── Onboarding Plan PDF ───────────────────────────────────────────────────────
def export_onboarding_plan_pdf(plan: Dict[str, Any], employee_name: str) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=2.5 * cm, bottomMargin=2 * cm,
    )
    s = _styles()
    story = []

    story.append(Paragraph("30-60-90 Day Onboarding Plan", s["BrandTitle"]))
    story.append(Paragraph(f"Employee: <b>{employee_name}</b>", s["SubHead"]))
    story.append(HRFlowable(width="100%", thickness=1, color=BRAND_ACCENT))
    story.append(Spacer(1, 0.4 * cm))

    phases = {
        "day_1_30": "📅 First 30 Days — Foundation & Orientation",
        "day_31_60": "📅 Days 31–60 — Learning & Integration",
        "day_61_90": "📅 Days 61–90 — Ownership & Contribution",
    }

    for key, title in phases.items():
        phase = plan.get(key, {})
        if not phase:
            continue
        story.append(Paragraph(title, s["SectionHead"]))
        story.append(Paragraph(f"<b>Theme:</b> {phase.get('title', '')}", s["BodyText2"]))

        for section_key, label in [
            ("objectives", "Objectives"),
            ("key_meetings", "Key Meetings"),
            ("resources", "Resources"),
        ]:
            items = phase.get(section_key, [])
            if items:
                story.append(Paragraph(f"<b>{label}:</b>", s["BodyText2"]))
                for item in items:
                    story.append(Paragraph(f"  • {item}", s["BodyText2"]))

        milestone = phase.get("milestone")
        if milestone:
            story.append(Paragraph(f"<b>Milestone:</b> {milestone}", s["BodyText2"]))
        story.append(Spacer(1, 0.3 * cm))

    doc.build(story, onFirstPage=_header_footer, onLaterPages=_header_footer)
    return buffer.getvalue()


# ── Skill Gap Report PDF ──────────────────────────────────────────────────────
def export_skill_gap_pdf(report: Dict[str, Any], employee_name: str) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=2.5 * cm, bottomMargin=2 * cm,
    )
    s = _styles()
    story = []

    story.append(Paragraph("Skill Gap Analysis Report", s["BrandTitle"]))
    story.append(Paragraph(f"Employee: <b>{employee_name}</b> | Target Role: <b>{report.get('target_role', 'N/A')}</b>", s["SubHead"]))
    story.append(HRFlowable(width="100%", thickness=1, color=BRAND_ACCENT))
    story.append(Spacer(1, 0.4 * cm))

    # Match score table
    score = report.get("skill_match_percentage", 0)
    data = [["Metric", "Value"], ["Skill Match Score", f"{score}%"],
            ["Matched Skills", str(len(report.get("matched_skills", [])))],
            ["Missing Skills", str(len(report.get("missing_critical", [])))]]
    t = Table(data, colWidths=[8 * cm, 8 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BRAND_BLUE),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [BRAND_LIGHT, colors.white]),
    ]))
    story.append(t)
    story.append(Spacer(1, 0.5 * cm))

    # Matched skills
    story.append(Paragraph("✅ Matched Skills", s["SectionHead"]))
    for skill in report.get("matched_skills", []):
        story.append(Paragraph(f"  • {skill}", s["BodyText2"]))

    # Missing skills
    story.append(Paragraph("❌ Missing Critical Skills", s["SectionHead"]))
    for skill in report.get("missing_critical", []):
        story.append(Paragraph(f"  • {skill}", s["BodyText2"]))

    doc.build(story, onFirstPage=_header_footer, onLaterPages=_header_footer)
    return buffer.getvalue()


# ── Chat History PDF ──────────────────────────────────────────────────────────
def export_chat_history_pdf(history: List[Dict], employee_name: str) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=2.5 * cm, bottomMargin=2 * cm,
    )
    s = _styles()
    story = []

    story.append(Paragraph("Chat History Export", s["BrandTitle"]))
    story.append(Paragraph(f"Employee: <b>{employee_name}</b>", s["SubHead"]))
    story.append(HRFlowable(width="100%", thickness=1, color=BRAND_ACCENT))
    story.append(Spacer(1, 0.4 * cm))

    for entry in history:
        story.append(Paragraph(f"<b>Q:</b> {entry.get('question', '')}", s["SubHead"]))
        story.append(Paragraph(f"<b>A:</b> {entry.get('answer', '')}", s["BodyText2"]))
        sources = entry.get("sources", [])
        if sources:
            story.append(Paragraph(f"<i>Sources: {', '.join(sources)}</i>", s["BodyText2"]))
        story.append(Spacer(1, 0.3 * cm))

    doc.build(story, onFirstPage=_header_footer, onLaterPages=_header_footer)
    return buffer.getvalue()
