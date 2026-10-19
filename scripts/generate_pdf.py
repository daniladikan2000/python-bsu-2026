# -*- coding: utf-8 -*-
"""
Script to generate PDF report from REPORT.md for Laboratory Work 2.
"""
import os
import re
import sys
from pathlib import Path

# --- REPORTLAB IMPORTS ---
import reportlab
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm, cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Preformatted
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.pdfbase.pdfmetrics import registerFontFamily

# Register system fonts for Cyrillic support
FONT_REG = "/System/Library/Fonts/Supplemental/Times New Roman.ttf"
FONT_BOLD = "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf"
FONT_ITALIC = "/System/Library/Fonts/Supplemental/Times New Roman Italic.ttf"
FONT_BI = "/System/Library/Fonts/Supplemental/Times New Roman Bold Italic.ttf"
FONT_MONO = "/System/Library/Fonts/Supplemental/Courier New.ttf"
FONT_MONO_BOLD = "/System/Library/Fonts/Supplemental/Courier New Bold.ttf"

pdfmetrics.registerFont(TTFont("Times", FONT_REG))
pdfmetrics.registerFont(TTFont("Times-Bold", FONT_BOLD))
pdfmetrics.registerFont(TTFont("Times-Italic", FONT_ITALIC))
pdfmetrics.registerFont(TTFont("Times-BoldItalic", FONT_BI))
pdfmetrics.registerFont(TTFont("Courier", FONT_MONO))
pdfmetrics.registerFont(TTFont("Courier-Bold", FONT_MONO_BOLD))

registerFontFamily("Times", normal="Times", bold="Times-Bold", italic="Times-Italic", boldItalic="Times-BoldItalic")
registerFontFamily("Courier", normal="Courier", bold="Courier-Bold")


class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_decorations(self, num_pages):
        if self._pageNumber == 1:
            return  # No header/footer on title page

        self.saveState()
        self.setFont("Times", 9)
        self.setFillColor(colors.HexColor("#444444"))

        # Header
        self.drawString(20 * mm, 285 * mm, "БГУ | Факультет радиофизики и компьютерных технологий | Лабораторная работа № 2")
        self.setStrokeColor(colors.HexColor("#B0B0B0"))
        self.setLineWidth(0.5)
        self.line(20 * mm, 282 * mm, 190 * mm, 282 * mm)

        # Footer
        self.line(20 * mm, 16 * mm, 190 * mm, 16 * mm)
        self.drawString(20 * mm, 11 * mm, "Основы программирования на Python (2026)")
        self.drawRightString(190 * mm, 11 * mm, f"Стр. {self._pageNumber} из {num_pages}")
        self.restoreState()


def clean_inline_md(text):
    return re.sub(r'`([^`]+)`', r'\1', text)


def parse_report_md(md_path):
    with open(md_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    blocks = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        if stripped in ("---", "***"):
            i += 1
            continue

        if stripped.startswith("```"):
            code_lines = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            blocks.append(("code", "".join(code_lines)))
            continue

        if stripped.startswith("|") and stripped.endswith("|"):
            table_lines = []
            while i < n and lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
                table_lines.append(lines[i].strip())
                i += 1
            blocks.append(("table", table_lines))
            continue

        if stripped.startswith("### "):
            blocks.append(("h3", clean_inline_md(stripped[4:].strip())))
            i += 1
            continue
        if stripped.startswith("## "):
            blocks.append(("h2", clean_inline_md(stripped[3:].strip())))
            i += 1
            continue
        if stripped.startswith("# "):
            blocks.append(("h1", clean_inline_md(stripped[2:].strip())))
            i += 1
            continue

        if stripped.startswith("- ") or stripped.startswith("* "):
            blocks.append(("bullet", stripped[2:].strip()))
            i += 1
            continue
        m_num = re.match(r'^(\d+)\.\s+(.*)$', stripped)
        if m_num:
            blocks.append(("numbered", (m_num.group(1), m_num.group(2).strip())))
            i += 1
            continue

        p_lines = [stripped]
        i += 1
        while i < n:
            next_s = lines[i].strip()
            if not next_s or next_s.startswith(("#", "```", "|", "- ", "* ", "---")) or re.match(r'^\d+\.\s+', next_s):
                break
            p_lines.append(next_s)
            i += 1
        blocks.append(("p", " ".join(p_lines)))

    return blocks


def build_pdf(blocks, output_path):
    styles = getSampleStyleSheet()

    title_univ_style = ParagraphStyle(
        "UnivTitle", fontName="Times-Bold", fontSize=11, leading=14, alignment=1, textColor=colors.HexColor("#111111"), spaceAfter=15
    )
    title_main_style = ParagraphStyle(
        "MainTitle", fontName="Times-Bold", fontSize=20, leading=24, alignment=1, textColor=colors.HexColor("#113366"), spaceAfter=10
    )
    title_sub_style = ParagraphStyle(
        "SubTitle", fontName="Times-Bold", fontSize=14, leading=18, alignment=1, textColor=colors.HexColor("#222222"), spaceAfter=12
    )
    title_meta_style = ParagraphStyle(
        "MetaTitle", fontName="Times", fontSize=11, leading=15, alignment=2, spaceAfter=40
    )
    h1_style = ParagraphStyle(
        "H1", fontName="Times-Bold", fontSize=15, leading=18, textColor=colors.HexColor("#113366"), spaceBefore=14, spaceAfter=6, keepWithNext=True
    )
    h2_style = ParagraphStyle(
        "H2", fontName="Times-Bold", fontSize=13, leading=16, textColor=colors.HexColor("#1F4E79"), spaceBefore=10, spaceAfter=4, keepWithNext=True
    )
    h3_style = ParagraphStyle(
        "H3", fontName="Times-Bold", fontSize=11.5, leading=15, textColor=colors.HexColor("#333333"), spaceBefore=8, spaceAfter=3, keepWithNext=True
    )
    body_style = ParagraphStyle(
        "Body", fontName="Times", fontSize=10.5, leading=14, alignment=4, spaceAfter=5
    )
    bullet_style = ParagraphStyle(
        "Bullet", fontName="Times", fontSize=10.5, leading=14, leftIndent=15, firstLineIndent=-10, spaceAfter=3
    )
    code_style = ParagraphStyle(
        "CodeText", fontName="Courier", fontSize=8.0, leading=10.5, textColor=colors.HexColor("#24292F")
    )

    story = []

    # Title page
    story.append(Spacer(1, 10 * mm))
    story.append(Paragraph(
        "МИНИСТЕРСТВО ОБРАЗОВАНИЯ РЕСПУБЛИКИ БЕЛАРУСЬ<br/>"
        "БЕЛОРУССКИЙ ГОСУДАРСТВЕННЫЙ УНИВЕРСИТЕТ<br/>"
        "Факультет радиофизики и компьютерных технологий<br/>"
        "Кафедра информатики и компьютерных систем",
        title_univ_style
    ))
    story.append(Spacer(1, 35 * mm))
    story.append(Paragraph("ОТЧЁТ<br/>по лабораторной работе № 2", title_main_style))
    story.append(Paragraph("«Консольное приложение для управления списком студентов и их оценок (CSV)»", title_sub_style))
    story.append(Paragraph("<i>по дисциплине «Основы программирования на Python»</i>", ParagraphStyle("Disc", fontName="Times-Italic", fontSize=12, alignment=1)))
    story.append(Spacer(1, 45 * mm))

    meta_text = (
        "<b>Выполнил:</b><br/>"
        "студент 2 курса<br/>"
        "Дикан Данила<br/><br/>"
        "<b>Проверил:</b><br/>"
        "преподаватель кафедры<br/>"
    )
    story.append(Paragraph(meta_text, title_meta_style))
    story.append(Spacer(1, 30 * mm))
    story.append(Paragraph("<b>Минск, 2026</b>", ParagraphStyle("City", fontName="Times-Bold", fontSize=11, alignment=1)))
    story.append(PageBreak())

    skip_title_headers = True

    def md_to_reportlab(text):
        text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
        text = re.sub(r'`(.*?)`', r'<font face="Courier" color="#801020">\1</font>', text)
        return text

    for btype, content in blocks:
        if skip_title_headers:
            if btype in ("h1", "h2") and ("Отчёт по лабораторной работе" in content or "Консольное приложение" in content):
                continue
            if btype == "p" and ("Дисциплина:" in content or "Выполнил:" in content or "Семестр:" in content):
                continue
            skip_title_headers = False

        if btype == "h1":
            story.append(Paragraph(md_to_reportlab(content), h1_style))
        elif btype == "h2":
            story.append(Paragraph(md_to_reportlab(content), h2_style))
        elif btype == "h3":
            story.append(Paragraph(md_to_reportlab(content), h3_style))
        elif btype == "p":
            story.append(Paragraph(md_to_reportlab(content), body_style))
        elif btype == "bullet":
            story.append(Paragraph(f"• {md_to_reportlab(content)}", bullet_style))
        elif btype == "numbered":
            num_str, num_text = content
            story.append(Paragraph(f"<b>{num_str}.</b> {md_to_reportlab(num_text)}", bullet_style))
        elif btype == "code":
            code_text = content.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            p_code = Preformatted(code_text.rstrip(), code_style)
            tbl = Table([[p_code]], colWidths=[170 * mm])
            tbl.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F6F8FA")),
                ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#D0D7DE")),
                ('LINEBEFORE', (0, 0), (0, -1), 2.5, colors.HexColor("#0969DA")),
                ('TOPPADDING', (0, 0), (-1, -1), 4),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                ('LEFTPADDING', (0, 0), (-1, -1), 6),
                ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ]))
            story.append(tbl)
            story.append(Spacer(1, 2 * mm))
        elif btype == "table":
            rows = [line.strip("|").split("|") for line in content]
            clean_rows = []
            for r_items in rows:
                items = [c.strip() for c in r_items]
                if all(re.match(r'^:?-+:?$', c) for c in items if c):
                    continue
                clean_rows.append(items)

            if clean_rows:
                table_data = []
                for r_idx, r_items in enumerate(clean_rows):
                    row_cells = []
                    for c_idx, cell_str in enumerate(r_items):
                        cell_fmt = md_to_reportlab(cell_str)
                        if r_idx == 0:
                            p_cell = Paragraph(f"<b>{cell_fmt}</b>", ParagraphStyle("TH", fontName="Times-Bold", fontSize=8.5, leading=11, alignment=1))
                        else:
                            p_cell = Paragraph(cell_fmt, ParagraphStyle("TD", fontName="Times", fontSize=8.0, leading=10, alignment=0))
                        row_cells.append(p_cell)
                    table_data.append(row_cells)

                num_cols = len(clean_rows[0])
                if num_cols == 4:
                    col_widths = [18 * mm, 38 * mm, 80 * mm, 34 * mm]
                elif num_cols == 6:
                    col_widths = [26 * mm, 24 * mm, 24 * mm, 24 * mm, 26 * mm, 46 * mm]
                else:
                    col_widths = [170 * mm / num_cols] * num_cols

                t = Table(table_data, colWidths=col_widths)
                t.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#EEEEEE")),
                    ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#BBBBBB")),
                    ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#DDDDDD")),
                    ('TOPPADDING', (0, 0), (-1, -1), 4),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                    ('LEFTPADDING', (0, 0), (-1, -1), 4),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 4),
                ]))
                story.append(t)
                story.append(Spacer(1, 3 * mm))

    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
    )
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"[✓] PDF generated: {output_path}")


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent.parent
    md_file = base_dir / "lab2" / "REPORT.md"
    if not md_file.exists():
        md_file = base_dir / "lb_2" / "REPORT.md"
    if not md_file.exists():
        md_file = base_dir / "REPORT.md"

    out_file = md_file.parent / "REPORT.pdf"

    if len(sys.argv) > 1:
        md_file = Path(sys.argv[1])
    if len(sys.argv) > 2:
        out_file = Path(sys.argv[2])

    print(f"Reading: {md_file}")
    blocks = parse_report_md(md_file)
    build_pdf(blocks, out_file)
