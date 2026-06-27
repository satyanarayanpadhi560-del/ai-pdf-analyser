import os
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMP_DIR = os.path.join(BASE_DIR, "uploads")


def generate_keyword_chart(keywords, analysis_id):
    if isinstance(keywords, str):
        keywords = json.loads(keywords)

    top_kw = keywords[:10] if len(keywords) > 10 else keywords
    if not top_kw:
        return None

    labels = top_kw[::-1]
    values = list(range(len(top_kw), 0, -1))

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.barh(labels, values, color="#38bdf8")
    ax.set_xlabel("Relevance Rank")
    ax.set_title("Top Keywords")
    plt.tight_layout()

    chart_path = os.path.join(TEMP_DIR, f"chart_{analysis_id}.png")
    plt.savefig(chart_path, dpi=120)
    plt.close(fig)
    return chart_path


def generate_stats_chart(stats, analysis_id):
    labels = ["Pages", "Sentences"]
    values = [stats.get("page_count", 0), stats.get("sentence_count", 0)]

    fig, ax = plt.subplots(figsize=(4, 3))
    ax.bar(labels, values, color=["#38bdf8", "#facc15"])
    ax.set_title("Document Structure")
    plt.tight_layout()

    chart_path = os.path.join(TEMP_DIR, f"stats_chart_{analysis_id}.png")
    plt.savefig(chart_path, dpi=120)
    plt.close(fig)
    return chart_path


def build_pdf_report(analysis_id, filename, summary, keywords, stats):
    if isinstance(keywords, str):
        keywords_list = json.loads(keywords)
    else:
        keywords_list = keywords

    out_path = os.path.join(TEMP_DIR, f"report_{analysis_id}.pdf")
    doc = SimpleDocTemplate(out_path, pagesize=A4,
                             topMargin=0.7 * inch, bottomMargin=0.7 * inch)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleStyle", parent=styles["Title"],
                                  textColor=colors.HexColor("#0f172a"))
    heading_style = ParagraphStyle("HeadingStyle", parent=styles["Heading2"],
                                    textColor=colors.HexColor("#0369a1"))
    body_style = styles["BodyText"]

    elements = []
    elements.append(Paragraph("AI PDF Analyzer — Report", title_style))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph(f"File: {filename}", body_style))
    elements.append(Spacer(1, 16))

    elements.append(Paragraph("Document Statistics", heading_style))
    table_data = [
        ["Pages", "Words", "Characters", "Sentences", "File Size (KB)"],
        [
            stats.get("page_count", "-"),
            stats.get("word_count", "-"),
            stats.get("char_count", "-"),
            stats.get("sentence_count", "-"),
            stats.get("file_size_kb", "-"),
        ]
    ]
    t = Table(table_data, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0ea5e9")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 16))

    stats_chart = generate_stats_chart(stats, analysis_id)
    if stats_chart and os.path.exists(stats_chart):
        elements.append(Image(stats_chart, width=3.2 * inch, height=2.4 * inch))
        elements.append(Spacer(1, 16))

    elements.append(Paragraph("Summary", heading_style))
    elements.append(Paragraph(summary, body_style))
    elements.append(Spacer(1, 16))

    elements.append(Paragraph("Top Keywords", heading_style))
    kw_chart = generate_keyword_chart(keywords_list, analysis_id)
    if kw_chart and os.path.exists(kw_chart):
        elements.append(Image(kw_chart, width=5 * inch, height=3.3 * inch))
    else:
        elements.append(Paragraph(", ".join(keywords_list), body_style))

    doc.build(elements)

    for tmp in [stats_chart, kw_chart]:
        if tmp and os.path.exists(tmp):
            try:
                os.remove(tmp)
            except Exception:
                pass

    return out_path