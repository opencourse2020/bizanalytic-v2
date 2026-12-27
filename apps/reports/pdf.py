from io import BytesIO
from pathlib import Path
from threading import Lock
from xml.sax.saxutils import escape, quoteattr

import reportlab
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, SimpleDocTemplate

from .policy import ADVANCED, PDF_VERSION

INK = colors.HexColor("#14253d")
MUTED = colors.HexColor("#495971")
TEAL = colors.HexColor("#116562")
RULE = colors.HexColor("#ccd9e4")


PDF_BUILD_LOCK = Lock()
FONT_DIR = Path(reportlab.__file__).parent / "fonts"
REGULAR = TTFont("LogiFlexBody", str(FONT_DIR / "Vera.ttf"))
BOLD = TTFont("LogiFlexBold", str(FONT_DIR / "VeraBd.ttf"))
for font in (REGULAR, BOLD):
    pdfmetrics.registerFont(font)


def pdf_text(value, font=REGULAR):
    if any(ord(ch) not in font.face.charToGlyph for ch in value):
        raise ValueError("Unsupported character in the PDF font")
    return escape(value)


def make_pdf(document, *, synthetic_sample=False):
    # Font objects and layout memory are shared within one worker process.
    if not PDF_BUILD_LOCK.acquire(blocking=False):
        raise ValueError("PDF renderer busy")
    try:
        if document.get("pdf_version") == "pdf-2":
            from .pdf2 import build

            return build(document, synthetic_sample)
        return build_pdf(document, synthetic_sample)
    finally:
        PDF_BUILD_LOCK.release()


def build_pdf(document, synthetic_sample):
    if document["kind"] != ADVANCED or document["pdf_version"] != PDF_VERSION:
        raise ValueError("Unsupported PDF document")
    output = BytesIO()
    pdf = SimpleDocTemplate(
        output,
        pagesize=A4,
        leftMargin=48,
        rightMargin=48,
        topMargin=54,
        bottomMargin=49,
        title=document["title"],
        author="BizAnalytic",
        subject="Synthetic public sample" if synthetic_sample else "Private freight analysis",
    )
    title = ParagraphStyle(
        "title",
        fontName=BOLD.fontName,
        fontSize=28,
        leading=32,
        textColor=INK,
        spaceAfter=10,
        keepWithNext=True,
    )
    meta = ParagraphStyle(
        "meta", fontName=REGULAR.fontName, fontSize=10, leading=15, textColor=MUTED
    )
    heading = ParagraphStyle(
        "heading",
        fontName=BOLD.fontName,
        fontSize=16,
        leading=21,
        textColor=TEAL,
        spaceBefore=18,
        spaceAfter=7,
        keepWithNext=True,
    )
    item = ParagraphStyle(
        "item",
        fontName=BOLD.fontName,
        fontSize=10,
        leading=14,
        textColor=INK,
        spaceBefore=6,
        keepWithNext=True,
    )
    body = ParagraphStyle(
        "body",
        fontName=REGULAR.fontName,
        fontSize=9.5,
        leading=13,
        textColor=INK,
        spaceAfter=3,
        splitLongWords=True,
    )

    story = [
        Paragraph(pdf_text(document["title"], BOLD), title),
        Paragraph(pdf_text(document["subtitle"]), meta),
        Paragraph(pdf_text(document["scope"]), meta),
        Paragraph(
            "Synthetic demonstration · fictional shipments and planning assumptions."
            if synthetic_sample
            else f"Dataset version {document['dataset_version']}",
            meta,
        ),
    ]
    for part in document["sections"]:
        story.append(Paragraph(pdf_text(part["title"], BOLD), heading))
        for block in part["entries"]:
            marker = f"<a name={quoteattr(block['ref'])}/>" if block["ref"] else ""
            style = item if block["lines"] or block["citations"] else body
            story.append(
                Paragraph(
                    marker + pdf_text(block["title"], BOLD if style is item else REGULAR), style
                )
            )
            story.extend(Paragraph(pdf_text(line), body) for line in block["lines"])
            if block["citations"]:
                links = " · ".join(
                    f'<link href={quoteattr("#" + c["target"])} color="#116562">{escape(c["label"])}</link>'
                    for c in block["citations"]
                )
                story.append(Paragraph(links, body))

    def furniture(page, doc):
        width, height = doc.pagesize
        page.setStrokeColor(RULE)
        page.line(48, height - 40, width - 48, height - 40)
        page.line(48, 39, width - 48, 39)
        page.setFont(REGULAR.fontName, 8)
        page.setFillColor(MUTED)
        page.drawString(48, height - 31, "BIZANALYTIC  /  LOGIFLEX")
        page.drawRightString(
            width - 48,
            height - 31,
            "SYNTHETIC PUBLIC SAMPLE" if synthetic_sample else "PRIVATE FREIGHT ANALYSIS",
        )
        page.drawString(48, 26, f"{document['version']}  /  {document['pdf_version']}")
        page.drawRightString(width - 48, 26, f"Page {doc.page}")

    def pdf_canvas(*args, **kwargs):
        kwargs["invariant"] = True
        return canvas.Canvas(*args, **kwargs)

    pdf.build(story, onFirstPage=furniture, onLaterPages=furniture, canvasmaker=pdf_canvas)
    output.seek(0)
    return output
