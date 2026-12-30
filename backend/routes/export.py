
from io import BytesIO
from xml.sax.saxutils import escape
import re

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable
)

from database.database import get_db
from database.models import Project

router = APIRouter(
    prefix="/export-pdf",
    tags=["PDF Export"]
)


def format_inline_markdown(text):
    """Convert inline Markdown into safe ReportLab markup."""

    text = escape(text)

    text = re.sub(
        r"\*\*(.+?)\*\*",
        r"<b>\1</b>",
        text
    )

    text = re.sub(
        r"(?<!\*)\*([^*]+)\*(?!\*)",
        r"<i>\1</i>",
        text
    )

    text = re.sub(
        r"`([^`]+)`",
        r'<font name="Courier">\1</font>',
        text
    )

    return text


def markdown_to_flowables(content, styles):
    """Convert Markdown headings, paragraphs and lists into PDF elements."""

    if not content:
        return [
            Paragraph("Not available", styles["Normal"])
        ]

    elements = []
    paragraph_lines = []

    def flush_paragraph():
        if paragraph_lines:
            paragraph = " ".join(paragraph_lines)

            elements.append(
                Paragraph(
                    format_inline_markdown(paragraph),
                    styles["Normal"]
                )
            )

            elements.append(Spacer(1, 7))
            paragraph_lines.clear()

    for raw_line in content.splitlines():
        line = raw_line.strip()

        if not line:
            flush_paragraph()
            continue

        # Horizontal separator
        if re.fullmatch(r"[-*_]{3,}", line):
            flush_paragraph()

            elements.append(
                HRFlowable(
                    width="100%",
                    thickness=0.6,
                    color=colors.HexColor("#CBD5E1"),
                    spaceBefore=6,
                    spaceAfter=10
                )
            )
            continue

        # Markdown headings
        heading_match = re.match(
            r"^(#{1,3})\s+(.+)$",
            line
        )

        if heading_match:
            flush_paragraph()

            level = len(heading_match.group(1))
            heading_text = heading_match.group(2)

            style_name = {
                1: "BRHeading1",
                2: "BRHeading2",
                3: "BRHeading3"
            }[level]

            elements.append(
                Paragraph(
                    format_inline_markdown(heading_text),
                    styles[style_name]
                )
            )
            continue

        # Bullet lists
        if re.match(r"^[-*]\s+", line):
            flush_paragraph()

            bullet_text = re.sub(
                r"^[-*]\s+",
                "",
                line
            )

            elements.append(
                Paragraph(
                    format_inline_markdown(bullet_text),
                    styles["BRBullet"],
                    bulletText="•"
                )
            )

            elements.append(Spacer(1, 3))
            continue

        # Numbered lists
        number_match = re.match(
            r"^(\d+)\.\s+(.*)$",
            line
        )

        if number_match:
            flush_paragraph()

            elements.append(
                Paragraph(
                    format_inline_markdown(number_match.group(2)),
                    styles["BRNumbered"],
                    bulletText=number_match.group(1) + "."
                )
            )

            elements.append(Spacer(1, 3))
            continue

        paragraph_lines.append(line)

    flush_paragraph()

    return elements


@router.get("/{project_id}")
def export_project_pdf(
    project_id: int,
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if not project:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    buffer = BytesIO()

    pdf = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=48,
        leftMargin=48,
        topMargin=48,
        bottomMargin=48,
        title=f"BriefReady - {project.project_name or 'Project Report'}",
        author="BriefReady"
    )

    styles = getSampleStyleSheet()

    # Main title
    title_style = ParagraphStyle(
        "BRTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#153E75"),
        fontSize=25,
        leading=30,
        spaceAfter=8
    )

    subtitle_style = ParagraphStyle(
        "BRSubtitle",
        parent=styles["Normal"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#64748B"),
        fontSize=11,
        spaceAfter=22
    )

    # Custom heading styles
    styles.add(
        ParagraphStyle(
            "BRHeading1",
            parent=styles["Heading1"],
            fontSize=17,
            leading=22,
            textColor=colors.HexColor("#153E75"),
            spaceBefore=12,
            spaceAfter=9,
            keepWithNext=True
        )
    )

    styles.add(
        ParagraphStyle(
            "BRHeading2",
            parent=styles["Heading2"],
            fontSize=13,
            leading=17,
            textColor=colors.HexColor("#1D4ED8"),
            spaceBefore=12,
            spaceAfter=7,
            keepWithNext=True
        )
    )

    styles.add(
        ParagraphStyle(
            "BRHeading3",
            parent=styles["Heading3"],
            fontSize=11,
            leading=14,
            textColor=colors.HexColor("#334155"),
            spaceBefore=9,
            spaceAfter=5,
            keepWithNext=True
        )
    )

    # Bullet style
    styles.add(
        ParagraphStyle(
            "BRBullet",
            parent=styles["BodyText"],
            fontSize=9.5,
            leading=14,
            leftIndent=18,
            firstLineIndent=-10,
            spaceAfter=3
        )
    )

    # Numbered list style
    styles.add(
        ParagraphStyle(
            "BRNumbered",
            parent=styles["BodyText"],
            fontSize=9.5,
            leading=14,
            leftIndent=22,
            firstLineIndent=-18,
            spaceAfter=3
        )
    )

    # Normal paragraph style
    styles["Normal"].fontName = "Helvetica"
    styles["Normal"].fontSize = 9.5
    styles["Normal"].leading = 14
    styles["Normal"].textColor = colors.HexColor("#334155")

    elements = []

    # Document header
    elements.append(
        Paragraph("BriefReady", title_style)
    )

    elements.append(
        Paragraph("PROJECT REPORT", subtitle_style)
    )

    elements.append(
        HRFlowable(
            width="100%",
            thickness=1.2,
            color=colors.HexColor("#2563EB"),
            spaceAfter=18
        )
    )

    # Project information
    elements.append(
        Paragraph(
            "Project Information",
            styles["BRHeading2"]
        )
    )

    project_data = [
        [
            Paragraph("<b>Project ID</b>", styles["Normal"]),
            str(project.id)
        ],
        [
            Paragraph("<b>Project Name</b>", styles["Normal"]),
            Paragraph(
                escape(project.project_name or "Not available"),
                styles["Normal"]
            )
        ],
        [
            Paragraph("<b>Client Request</b>", styles["Normal"]),
            Paragraph(
                escape(project.client_request or "Not available"),
                styles["Normal"]
            )
        ],
        [
            Paragraph("<b>Estimated Budget</b>", styles["Normal"]),
            (
                f"INR {project.budget:,}"
                if project.budget is not None
                else "Not available"
            )
        ],
        [
            Paragraph("<b>Estimated Timeline</b>", styles["Normal"]),
            escape(project.timeline or "Not available")
        ],
        [
            Paragraph("<b>Project Status</b>", styles["Normal"]),
            escape(project.status or "Not available")
        ],
        [
            Paragraph("<b>Created At</b>", styles["Normal"]),
            escape(str(project.created_at or "Not available"))
        ]
    ]

    table = Table(
        project_data,
        colWidths=[1.55 * inch, 4.75 * inch]
    )

    table.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (0, -1),
                colors.HexColor("#E8F0FE")
            ),
            (
                "BACKGROUND",
                (1, 0),
                (1, -1),
                colors.white
            ),
            (
                "TEXTCOLOR",
                (0, 0),
                (0, -1),
                colors.HexColor("#153E75")
            ),
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.HexColor("#CBD5E1")
            ),
            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "TOP"
            ),
            (
                "LEFTPADDING",
                (0, 0),
                (-1, -1),
                9
            ),
            (
                "RIGHTPADDING",
                (0, 0),
                (-1, -1),
                9
            ),
            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                8
            ),
            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                8
            )
        ])
    )

    elements.append(table)

    # AI-generated project brief
    elements.append(
        Paragraph(
            "Project Brief",
            styles["BRHeading1"]
        )
    )

    elements.extend(
        markdown_to_flowables(
            project.project_brief,
            styles
        )
    )

    # AI-generated proposal
    elements.append(Spacer(1, 12))

    elements.append(
        HRFlowable(
            width="100%",
            thickness=0.8,
            color=colors.HexColor("#CBD5E1"),
            spaceBefore=8,
            spaceAfter=8
        )
    )

    elements.append(
        Paragraph(
            "Project Proposal",
            styles["BRHeading1"]
        )
    )

    elements.extend(
        markdown_to_flowables(
            project.proposal,
            styles
        )
    )

    # Footer
    elements.append(Spacer(1, 20))

    footer_style = ParagraphStyle(
        "BRFooter",
        parent=styles["Normal"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#64748B"),
        fontSize=8,
        spaceBefore=10
    )

    elements.append(
        Paragraph(
            "Generated by BriefReady",
            footer_style
        )
    )

    pdf.build(elements)

    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition":
                f"attachment; filename=briefready_project_{project.id}.pdf"
        }
    )
