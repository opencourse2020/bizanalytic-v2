"""ReportLab rendering for the sealed presentation-1 projection."""

from io import BytesIO
from xml.sax.saxutils import quoteattr

from reportlab.graphics.shapes import Drawing, Line, Rect
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import (
    LongTable,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    TableStyle,
)

from .pdf import BOLD, INK, MUTED, REGULAR, RULE, TEAL, pdf_text


def style(name, size, leading, *, bold=False, color=INK, before=0, after=4):
    return ParagraphStyle(
        name,
        fontName=(BOLD if bold else REGULAR).fontName,
        fontSize=size,
        leading=leading,
        textColor=color,
        spaceBefore=before,
        spaceAfter=after,
        splitLongWords=True,
    )


TITLE = style("cover", 30, 37, bold=True)
HEADING = style("section", 17, 22, bold=True, color=TEAL, before=12)
LABEL = style("label", 10, 14, bold=True, before=4)
BODY = style("body", 9, 13)
META = style("meta", 8, 11, color=MUTED)
HEADING.keepWithNext = 1
WIDTH = A4[0] - 100


def para(value, layout=BODY):
    font = BOLD if layout.fontName == BOLD.fontName else REGULAR
    return Paragraph(pdf_text(str(value), font), layout)


def heading(title, key):
    item = para(title, HEADING)
    item.outline_key = key
    return item


def link(label, target):
    return Paragraph(
        f'<link href={quoteattr("#" + target)} color="#116562">{pdf_text(label)}</link>', BODY
    )


class ReportTemplate(SimpleDocTemplate):
    def afterFlowable(self, item):
        if hasattr(item, "outline_key"):
            self.canv.bookmarkHorizontalAbsolute(item.outline_key, self.frame._y + item.height)
            self.canv.addOutlineEntry(item.getPlainText(), item.outline_key, level=0)


def table(columns, rows, widths):
    grid = [[para(c, LABEL) for c in columns]]
    grid.extend([[cell if hasattr(cell, "wrap") else para(cell) for cell in row] for row in rows])
    return LongTable(
        grid,
        colWidths=[WIDTH * w for w in widths],
        repeatRows=1,
        splitByRow=1,
        splitInRow=1,
        style=TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e1efed")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        ),
    )


def analytical_tables(projection):
    for key in sorted(projection["comparisons"]):
        comparison = projection["comparisons"][key]
        yield para(comparison["caption"], LABEL)
        columns = ["Group", *[col["label"] for col in comparison["columns"]]]
        rows = [
            [
                link(row["label"], row["ref"]),
                *[cell["display"] + " · " + cell["coverage_display"] for cell in row["cells"]],
            ]
            for row in comparison["rows"]
        ]
        yield table(columns, rows, [0.28] + [0.72 / (len(columns) - 1)] * (len(columns) - 1))
        yield para(
            f"{comparison['shown']} of {comparison['available']} groups. " + comparison["note"],
            META,
        )
    for key in sorted(projection["series"]):
        series = projection["series"][key]
        yield para(series["title"], LABEL)
        rows = []
        for point in series["points"]:
            scale = point.get("scale")
            if scale is None:
                bar = para("Unavailable", META)
            else:
                # Both endpoints come from the sealed signed domain.
                bar = Drawing(110, 14)
                zero = series["zero_scale"]
                bar.add(Line(1 + zero, 1, 1 + zero, 13, strokeColor=MUTED))
                length = abs(scale - zero)
                if length:
                    bar.add(
                        Rect(1 + min(zero, scale), 4, length, 7, fillColor=TEAL, strokeColor=None)
                    )
            rows.append(
                [point["label"], point["display"] + " · coverage " + point["coverage_display"], bar]
            )
        yield table(["Period", "Value", "Relative to zero"], rows, [0.30, 0.38, 0.32])
        yield para(series["note"], META)
        if not rows:
            yield para("No comparable periods available.")
        for gap in series["gaps"]:
            yield para(f"{gap['from']} to {gap['to']} · {gap['status']} · {gap['reason']}", META)


def build(document, synthetic):
    projection = document["presentation"]
    if document["kind"] != "advanced" or projection["version"] != "presentation-1":
        raise ValueError("Unsupported structured presentation")
    output = BytesIO()
    pdf = ReportTemplate(
        output,
        pagesize=A4,
        leftMargin=44,
        rightMargin=44,
        topMargin=52,
        bottomMargin=50,
        title=document["title"],
        lang="en-US",
        author="BizAnalytic",
        subject="Synthetic internal review" if synthetic else "Private freight analysis",
    )
    story = [
        Spacer(1, 90),
        para("LOGIFLEX  /  FREIGHT INTELLIGENCE", LABEL),
        para(document["title"], TITLE),
        para(document["subtitle"]),
        Spacer(1, 16),
        para(document["scope"]),
        para(
            "Internal synthetic review"
            if synthetic
            else f"Private report · dataset version {document['dataset_version']}",
            META,
        ),
        PageBreak(),
    ]
    story.extend(
        [
            para("Contents", TITLE),
            link("Executive KPI dashboard", "dashboard"),
            link("Comparative evidence", "comparisons"),
        ]
    )
    story.extend(link(part["title"], part["id"]) for part in document["sections"])
    story.extend([PageBreak(), heading("Executive KPI dashboard", "dashboard")])
    story.append(
        table(
            ["Measure", "Value", "Eligible population / status"],
            [
                (k["label"], k["display"], k["coverage_display"] + " · " + k["status_label"])
                for k in projection["kpis"]
            ],
            [0.38, 0.26, 0.36],
        )
    )
    for k in projection["kpis"]:
        for limitation in k.get("limitations", []):
            story.append(para(k["label"] + " · " + limitation, META))
    story.append(heading("Comparative evidence", "comparisons"))
    story.extend(analytical_tables(projection))
    if projection["opportunities"]:
        story.append(para("Opportunity register", HEADING))
        story.append(
            para("Findings can overlap. Monetary figures retain their stated basis and conditions.")
        )
        story.append(
            table(
                ["Finding", "Classification / basis", "Conditional or observed value"],
                [
                    (
                        link(o["title"], o["ref"]),
                        o["classification_label"] + " · " + (o["unit"] or "unquantified"),
                        o["display"] + " · " + (o["condition"] or ""),
                    )
                    for o in projection["opportunities"]
                ],
                [0.32, 0.28, 0.40],
            )
        )
    for part in document["sections"]:
        story.append(heading(part["title"], part["id"]))
        for block in part["entries"]:
            marker = f"<a name={quoteattr(block['ref'])}/>" if block["ref"] else ""
            story.append(Paragraph(marker + pdf_text(block["title"], BOLD), LABEL))
            story.extend(para(line) for line in block["lines"])
            story.extend(
                link(c["label"] + " · " + c["title"], c["target"]) for c in block["citations"]
            )

    def furniture(page, doc):
        w, h = A4
        page.setFillColor(INK)
        page.rect(0, h - 36, w, 36, stroke=0, fill=1)
        page.setFillColor(colors.white)
        page.setFont(BOLD.fontName, 9)
        page.drawString(44, h - 23, "BIZANALYTIC  /  LOGIFLEX")
        page.drawRightString(w - 44, h - 23, "SYNTHETIC REVIEW" if synthetic else "PRIVATE")
        page.setFillColor(MUTED)
        page.setFont(REGULAR.fontName, 8)
        page.drawString(44, 28, "ADVANCED FREIGHT REPORT  /  pdf-2")
        page.drawRightString(w - 44, 28, f"Page {doc.page}")

    def invariant(*args, **kwargs):
        return Canvas(*args, **(kwargs | {"invariant": True}))

    pdf.build(story, onFirstPage=furniture, onLaterPages=furniture, canvasmaker=invariant)
    output.seek(0)
    return output
