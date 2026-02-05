#!/usr/bin/env python3
"""
Generate a PDF document from the Slidev slides.md file using ReportLab.
Parses the markdown slides and produces a professional PDF documentation.
"""

import re
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm, cm
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Preformatted, KeepTogether, HRFlowable
)
from reportlab.lib.fonts import addMapping


# Colors
PRIMARY = HexColor("#1E3C78")
SECONDARY = HexColor("#32508C")
ACCENT = HexColor("#4A7BCC")
LIGHT_BG = HexColor("#F5F7FA")
CODE_BG = HexColor("#F0F0F0")
TEXT_COLOR = HexColor("#2A2A2A")
MUTED = HexColor("#808080")


def remove_emojis(text):
    """Remove emoji characters."""
    emoji_pattern = re.compile(
        "["
        "\U0001F300-\U0001F9FF"
        "\U00002702-\U000027B0"
        "\U0000FE00-\U0000FE0F"
        "\U0000200D"
        "\U000020E3"
        "\U00002600-\U000026FF"
        "\U0000231A-\U0000231B"
        "\U00002934-\U00002935"
        "\U000025AA-\U000025FE"
        "\U00002B05-\U00002B55"
        "\U00003030\U000000A9\U000000AE"
        "\U00003297\U00003299"
        "\U00002705"
        "\U000026A0"
        "]+",
        flags=re.UNICODE,
    )
    return emoji_pattern.sub("", text).strip()


def clean_markdown(text):
    """Remove markdown formatting for plain display."""
    text = remove_emojis(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<i>\1</i>", text)
    text = re.sub(r"`(.+?)`", r'<font face="Courier" size="9">\1</font>', text)
    text = re.sub(r"\[(.+?)\]\(.+?\)", r"\1", text)
    return text.strip()


def clean_plain(text):
    """Fully strip markdown for table cells etc."""
    text = remove_emojis(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"\*(.+?)\*", r"\1", text)
    text = re.sub(r"`(.+?)`", r"\1", text)
    text = re.sub(r"\[(.+?)\]\(.+?\)", r"\1", text)
    return text.strip()


def build_styles():
    """Create all paragraph styles."""
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="DocTitle",
        fontName="Helvetica-Bold",
        fontSize=28,
        leading=34,
        textColor=PRIMARY,
        alignment=TA_CENTER,
        spaceAfter=12,
    ))
    styles.add(ParagraphStyle(
        name="DocSubtitle",
        fontName="Helvetica",
        fontSize=14,
        leading=20,
        textColor=MUTED,
        alignment=TA_CENTER,
        spaceAfter=8,
    ))
    styles.add(ParagraphStyle(
        name="SectionTitle",
        fontName="Helvetica-Bold",
        fontSize=17,
        leading=22,
        textColor=PRIMARY,
        spaceBefore=14,
        spaceAfter=8,
    ))
    styles.add(ParagraphStyle(
        name="SubTitle",
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        textColor=SECONDARY,
        spaceBefore=10,
        spaceAfter=5,
    ))
    styles.add(ParagraphStyle(
        name="BodyText2",
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        textColor=TEXT_COLOR,
        alignment=TA_JUSTIFY,
        spaceAfter=4,
    ))
    styles.add(ParagraphStyle(
        name="BulletItem",
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        textColor=TEXT_COLOR,
        leftIndent=20,
        bulletIndent=10,
        spaceAfter=3,
    ))
    styles.add(ParagraphStyle(
        name="SubBullet",
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=TEXT_COLOR,
        leftIndent=35,
        bulletIndent=25,
        spaceAfter=2,
    ))
    styles.add(ParagraphStyle(
        name="CodeBlock",
        fontName="Courier",
        fontSize=8,
        leading=11,
        textColor=HexColor("#333333"),
        backColor=CODE_BG,
        leftIndent=10,
        rightIndent=10,
        spaceBefore=4,
        spaceAfter=4,
        borderPadding=(6, 8, 6, 8),
    ))
    styles.add(ParagraphStyle(
        name="NumberedItem",
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        textColor=TEXT_COLOR,
        leftIndent=25,
        bulletIndent=12,
        spaceAfter=3,
    ))
    return styles


def parse_table(lines):
    """Parse markdown table lines into headers and rows."""
    headers = []
    rows = []
    for line in lines:
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.split("|")[1:-1]]
        if all(set(c.replace(" ", "")) <= set("-:") for c in cells):
            continue  # separator
        if not headers:
            headers = cells
        else:
            rows.append(cells)
    return headers, rows


def make_table(headers, rows, styles):
    """Build a ReportLab Table from headers and rows."""
    clean_headers = [clean_plain(h) for h in headers]
    clean_rows = [[clean_plain(c) for c in row] for row in rows]

    # Ensure all rows have same number of columns
    nb_cols = len(clean_headers)
    for row in clean_rows:
        while len(row) < nb_cols:
            row.append("")

    data = [clean_headers] + clean_rows

    # Calculate column widths
    avail_width = 170 * mm
    col_width = avail_width / nb_cols

    t = Table(data, colWidths=[col_width] * nb_cols, repeatRows=1)
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), PRIMARY),
        ("TEXTCOLOR", (0, 0), (-1, 0), white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 8),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 1), (-1, -1), 8),
        ("LEADING", (0, 0), (-1, -1), 11),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#CCCCCC")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]
    # Alternate row colors
    for i in range(1, len(data)):
        if i % 2 == 0:
            style_cmds.append(("BACKGROUND", (0, i), (-1, i), LIGHT_BG))

    t.setStyle(TableStyle(style_cmds))
    return t


def render_content(content, styles):
    """Convert slide content to a list of ReportLab flowables."""
    flowables = []
    lines = content.split("\n")
    i = 0
    in_code_block = False
    code_buffer = []
    code_lang = ""
    in_table = False
    table_buffer = []

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Skip Slidev directives
        if stripped.startswith(("<v-click", "</v-click", "<v-clicks", "</v-clicks",
                                "<div", "</div", "::right::", "<span", "</span",
                                "<carbon:", "<a href", "</a>")):
            i += 1
            continue
        if stripped.startswith(("layout:", "class:", "transition:")):
            i += 1
            continue

        # Code blocks
        if stripped.startswith("```"):
            if in_code_block:
                # flush table if pending
                code_text = "\n".join(code_buffer)
                # Remove line highlight markers like {all|2|3-4|...}
                flowables.append(Preformatted(code_text, styles["CodeBlock"]))
                code_buffer = []
                in_code_block = False
            else:
                if in_table and table_buffer:
                    headers, rows = parse_table(table_buffer)
                    if headers:
                        flowables.append(make_table(headers, rows, styles))
                        flowables.append(Spacer(1, 4 * mm))
                    table_buffer = []
                    in_table = False
                in_code_block = True
                code_lang = stripped[3:].split("{")[0].split(" ")[0].strip()
            i += 1
            continue

        if in_code_block:
            code_buffer.append(line)
            i += 1
            continue

        # Tables
        if stripped.startswith("|"):
            in_table = True
            table_buffer.append(stripped)
            i += 1
            continue
        elif in_table and table_buffer:
            headers, rows = parse_table(table_buffer)
            if headers:
                flowables.append(make_table(headers, rows, styles))
                flowables.append(Spacer(1, 4 * mm))
            table_buffer = []
            in_table = False

        # Section title
        if stripped.startswith("# ") and not stripped.startswith("## "):
            title = remove_emojis(stripped[2:])
            flowables.append(Paragraph(title, styles["SectionTitle"]))
            flowables.append(HRFlowable(
                width="35%", thickness=2, color=PRIMARY,
                spaceAfter=6, spaceBefore=0, hAlign="LEFT"
            ))
        elif stripped.startswith("### "):
            title = remove_emojis(stripped[4:])
            flowables.append(Paragraph(title, styles["SubTitle"]))
        elif stripped.startswith("## "):
            title = remove_emojis(stripped[3:])
            flowables.append(Paragraph(title, styles["SubTitle"]))
        # Bullets
        elif stripped.startswith("- "):
            text = clean_markdown(stripped[2:])
            if text.startswith("[ ] "):
                text = "[A faire] " + text[4:]
            flowables.append(Paragraph(
                f"\u2022  {text}", styles["BulletItem"]
            ))
        elif stripped.startswith("  - ") or stripped.startswith("   - "):
            text = clean_markdown(stripped.strip()[2:])
            flowables.append(Paragraph(
                f"\u2013  {text}", styles["SubBullet"]
            ))
        # Numbered items
        elif re.match(r"^\d+\.\s", stripped):
            match = re.match(r"^(\d+)\.\s(.+)", stripped)
            if match:
                num = match.group(1)
                text = clean_markdown(match.group(2))
                flowables.append(Paragraph(
                    f"<b>{num}.</b>  {text}", styles["NumberedItem"]
                ))
        # Regular text
        elif stripped and not stripped.startswith(("<", "{")):
            text = clean_markdown(stripped)
            if text:
                flowables.append(Paragraph(text, styles["BodyText2"]))

        i += 1

    # Flush remaining
    if in_code_block and code_buffer:
        code_text = "\n".join(code_buffer)
        flowables.append(Preformatted(code_text, styles["CodeBlock"]))
    if in_table and table_buffer:
        headers, rows = parse_table(table_buffer)
        if headers:
            flowables.append(make_table(headers, rows, styles))

    return flowables


def header_footer(canvas, doc):
    """Draw header and footer on each page."""
    canvas.saveState()
    width, height = A4

    if doc.page > 1:
        # Header
        canvas.setFont("Helvetica-Oblique", 8)
        canvas.setFillColor(MUTED)
        canvas.drawCentredString(
            width / 2, height - 12 * mm,
            "DV360 - Integration complete | Documentation technique"
        )
        canvas.setStrokeColor(HexColor("#DDDDDD"))
        canvas.setLineWidth(0.5)
        canvas.line(15 * mm, height - 14 * mm, width - 15 * mm, height - 14 * mm)

    # Footer
    canvas.setFont("Helvetica-Oblique", 8)
    canvas.setFillColor(MUTED)
    canvas.drawCentredString(width / 2, 10 * mm, f"Page {doc.page}")

    canvas.restoreState()


def main():
    with open("/home/user/Doc/slides.md", "r", encoding="utf-8") as f:
        content = f.read()

    output_path = "/home/user/Doc/DV360_Documentation.pdf"

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        topMargin=20 * mm,
        bottomMargin=18 * mm,
        leftMargin=15 * mm,
        rightMargin=15 * mm,
        title="DV360 - Integration complete",
        author="Additi",
    )

    styles = build_styles()
    story = []

    # ===== TITLE PAGE =====
    story.append(Spacer(1, 50 * mm))
    story.append(Paragraph("DV360", styles["DocTitle"]))
    story.append(Paragraph("Integration complete", styles["DocTitle"]))
    story.append(Spacer(1, 10 * mm))
    story.append(HRFlowable(
        width="40%", thickness=2, color=PRIMARY,
        spaceAfter=10, spaceBefore=0, hAlign="CENTER"
    ))
    story.append(Paragraph(
        "Presentation technique de l'integration<br/>Display &amp; Video 360",
        styles["DocSubtitle"]
    ))
    story.append(Spacer(1, 15 * mm))
    story.append(Paragraph(
        "Conception technique pour l'automatisation<br/>des campagnes YouTube &amp; Partners",
        styles["DocSubtitle"]
    ))
    story.append(Spacer(1, 30 * mm))
    story.append(Paragraph("Additi", styles["DocSubtitle"]))
    story.append(PageBreak())

    # ===== TABLE OF CONTENTS (manual) =====
    story.append(Paragraph("Table des matieres", styles["SectionTitle"]))
    story.append(HRFlowable(
        width="35%", thickness=2, color=PRIMARY,
        spaceAfter=10, spaceBefore=0, hAlign="LEFT"
    ))

    toc_items = [
        "1.  Vue d'ensemble",
        "2.  Contraintes techniques",
        "3.  Gestion des statuts",
        "4.  Flux de creation complet",
        "5.  API Adlinks - Creation Campaign & IO",
        "6.  Mapping des champs sources",
        "7.  Transformations des valeurs",
        "8.  Mapping Campaign DV360",
        "9.  Mapping Insertion Order (IO)",
        "10. Upload videos sur YouTube",
        "11. Generation fichiers SDF",
        "12. Fichiers SDF generes",
        "13. Export SDF via API",
        "14. Workflow complet trafic",
        "15. Modifications du modele de donnees",
        "16. Gestion des chaines YouTube",
        "17. Gestion des erreurs",
        "18. Bilan et reel delivre",
        "19. Metriques disponibles",
        "20. Parametrage par environnement",
        "21. Standards de nommage",
        "22. Prochaines etapes",
    ]
    for item in toc_items:
        story.append(Paragraph(item, styles["BodyText2"]))
        story.append(Spacer(1, 1 * mm))

    story.append(PageBreak())

    # ===== PARSE AND RENDER SLIDES =====
    # Split by slide separators
    raw_parts = content.split("\n---\n")
    slide_contents = []

    for part in raw_parts:
        stripped = part.strip()
        if not stripped:
            continue
        # Skip frontmatter
        if "theme:" in stripped and "background:" in stripped:
            continue
        # Skip config-only blocks
        lines_list = stripped.split("\n")
        non_empty = [l for l in lines_list if l.strip()]
        is_config_only = all(
            any(l.strip().startswith(kw) for kw in ("layout:", "class:", "transition:"))
            for l in non_empty
        )
        if is_config_only and non_empty:
            continue
        # Remove config lines at the start
        cleaned_lines = []
        started = False
        for l in lines_list:
            ls = l.strip()
            if not started and ls in ("", ) or ls.startswith(("layout:", "class:", "transition:")):
                continue
            started = True
            cleaned_lines.append(l)
        cleaned = "\n".join(cleaned_lines).strip()
        if cleaned:
            slide_contents.append(cleaned)

    is_first_content_slide = True
    for slide in slide_contents:
        first_line = slide.split("\n")[0].strip()
        clean_first = remove_emojis(first_line.lstrip("# "))

        # Skip the "Questions ?" slide
        if "Questions" in first_line and "?" in slide:
            continue

        # Skip the title slide (already rendered as title page)
        if "DV360" in clean_first and ("Integration" in clean_first or "gration" in clean_first) and is_first_content_slide:
            is_first_content_slide = False
            continue

        # Add page break before major sections (but not if we just had a PageBreak from TOC)
        if first_line.startswith("# "):
            if not is_first_content_slide:
                story.append(PageBreak())
            is_first_content_slide = False

        flowables = render_content(slide, styles)
        story.extend(flowables)
        story.append(Spacer(1, 3 * mm))

    # Build the PDF
    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print(f"PDF genere avec succes : {output_path}")


if __name__ == "__main__":
    main()
