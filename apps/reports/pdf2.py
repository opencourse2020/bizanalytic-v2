"""ReportLab rendering for the sealed presentation-1 projection."""

from io import BytesIO
from xml.sax.saxutils import quoteattr

from reportlab.graphics.shapes import Drawing, Line, Rect
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import (
    KeepTogether,
    LongTable,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

from .layout import reading_order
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
    def beforeDocument(self):
        self.active_group = None
        self.active_title = ""

    def afterFlowable(self, item):
        if not hasattr(item, "outline_key"):
            return
        key = item.outline_key
        title = item.getPlainText()
        y = self.frame._y + item.height
        if self.active_group != item.group:
            self.active_group = item.group
            parent = "toc-" + item.group.lower()
            self.canv.bookmarkHorizontalAbsolute(parent, y)
            self.canv.addOutlineEntry(item.group, parent, level=0)
            self.notify("TOCEntry", (0, item.group, self.page, parent))
        self.canv.bookmarkHorizontalAbsolute(key, y)
        self.canv.addOutlineEntry(title, key, level=1)
        self.notify("TOCEntry", (1, title, self.page, key))
        self.active_title = title

    def afterPage(self):
        if self.page > 2 and self.active_title:
            self.canv.setFillColor(colors.white)
            self.canv.setFont(REGULAR.fontName, 8)
            self.canv.drawCentredString(A4[0] / 2, A4[1] - 23, self.active_title)


def table(columns, rows, widths):
    grid = [[para(c, LABEL) for c in columns]]
    grid.extend(
        [
            [
                cell if isinstance(cell, list) or hasattr(cell, "wrap") else para(cell)
                for cell in row
            ]
            for row in rows
        ]
    )
    return LongTable(
        grid,
        colWidths=[WIDTH * w for w in widths],
        repeatRows=1,
        rowSplitRange=(2, -2) if len(rows) > 3 else None,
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


NUM = ParagraphStyle("numeric", parent=BODY, alignment=2)
LABEL.keepWithNext = True


def analytical_tables(projection):
    for key in ("carrier", "lane"):
        comparison = projection["comparisons"][key]
        yield para(comparison["caption"], HEADING)
        rows = []
        for row in comparison["rows"]:
            cells = row["cells"]
            coverage = list(dict.fromkeys(cell["coverage_display"] for cell in cells))
            details = (
                coverage[0]
                if len(coverage) == 1
                else "; ".join(cell["label"] + ": " + cell["coverage_display"] for cell in cells)
            )
            # Keep tall wrapped names readable across pages. Only the first
            # physical row carries the measures for this evidence group.
            label = link(row["label"], row["ref"])
            width = WIDTH * 0.20 - 12
            fragments = []
            while label.wrap(width, 360)[1] > 360:
                first, label = label.split(width, 360)
                fragments.append(first)
            fragments.append(label)
            rows.append([fragments[0], *[para(cell["display"], NUM) for cell in cells], details])
            rows.extend([[fragment, *([""] * (len(cells) + 1))] for fragment in fragments[1:]])
        if rows:
            yield table(
                ["Group", *[col["label"] for col in comparison["columns"]], "Eligible population"],
                rows,
                [0.20, 0.17, 0.18, 0.12, 0.12, 0.21],
            )
        else:
            yield para("No eligible groups were selected.")
        yield para(
            f"{comparison['shown']} of {comparison['available']} groups. " + comparison["note"],
            META,
        )
    for key in sorted(projection["series"]):
        series = projection["series"][key]
        chart = [para(series["title"], HEADING)]
        rows = []
        for point in series["points"]:
            scale = point.get("scale")
            bar = para("Unavailable", META)
            if scale is not None:
                bar = Drawing(110, 14)
                zero = series["zero_scale"]
                bar.add(Line(1 + zero, 1, 1 + zero, 13, strokeColor=MUTED))
                if scale != zero:
                    bar.add(
                        Rect(
                            1 + min(zero, scale),
                            4,
                            abs(scale - zero),
                            7,
                            fillColor=TEAL,
                            strokeColor=None,
                        )
                    )
            rows.append(
                [
                    point["label"],
                    para(point["display"], NUM),
                    para(point["coverage_display"], NUM),
                    bar,
                ]
            )
        if rows:
            chart.append(
                table(
                    ["Period", "Value", "Coverage", "Scale from zero"],
                    rows,
                    [0.20, 0.29, 0.21, 0.30],
                )
            )
        else:
            chart.append(para("No comparable periods available."))
        chart.append(para(series["note"], META))
        chart.extend(
            para(f"{g['from']} to {g['to']} · {g['status']} · {g['reason']}", META)
            for g in series["gaps"]
        )
        yield KeepTogether(chart)


def section_body(section, heading_item):
    compact = section["type"] == "appendix" or section["id"] in {
        "section-carriers",
        "section-lanes",
    }
    rows = []
    if compact or not section["entries"]:
        yield heading_item
    for index, entry in enumerate(section["entries"]):
        marker = f"<a name={quoteattr(entry['ref'])}/>" if entry["ref"] else ""
        title = Paragraph(marker + pdf_text(entry["title"], BOLD), LABEL)
        text_lines = []
        for line in entry["lines"]:
            if line.startswith(("Amount basis · ", "Rule outcomes · ")):
                line = (
                    line.replace("observed_total", "observed total")
                    .replace("scenario_total", "scenario total")
                    .replace("not_applicable", "not applicable")
                    .replace("not_triggered", "not triggered")
                )
            text_lines.append(line)
        lines = [para(line) for line in text_lines]
        links = [link(c["title"], c["target"]) for c in entry["citations"]]
        if compact:
            details = (
                para(" · ".join(text_lines), BODY) if text_lines else para("No additional detail.")
            )
            rows.append((title, [details, *links]))
        else:
            yield KeepTogether([*([heading_item] if index == 0 else []), title, *lines, *links])
    if rows:
        yield table(["Evidence", "Value, scope and qualifications"], rows, [0.28, 0.72])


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
    scope = f"Dataset version {document['dataset_version']}"
    audience = (
        "Private · internal synthetic review"
        if synthetic
        else "Private · prepared for the workspace owner"
    )
    origin = {
        "fallback": "Rule-based interpretation",
        "openai": "AI-assisted interpretation",
        "fake": "Development test interpretation",
    }[document["interpretation_origin"]]
    story = [
        Spacer(1, 60),
        para("LOGIFLEX  /  FREIGHT INTELLIGENCE", LABEL),
        para(document["title"], TITLE),
        para(audience, HEADING),
        para(scope),
        para(document["subtitle"]),
        para(document["scope"]),
        para(origin),
        PageBreak(),
        para("Contents", TITLE),
    ]
    contents = TableOfContents()
    contents.levelStyles = [
        style("toc-group", 12, 16, bold=True, before=6),
        style("toc-item", 9, 13),
    ]
    contents.levelStyles[1].leftIndent = 14
    story.extend([contents, PageBreak()])
    for part in reading_order(document):
        section = part.get("section")
        title = part["title"]
        if section and section["type"] == "appendix":
            story.append(PageBreak())
            title = "Appendix · " + title
        h = heading(title, part["key"])
        h.group = part["group"]
        if section:
            story.extend(section_body(section, h))
            continue
        story.append(h)
        if part["panel"] == "report-dashboard":
            story.append(
                table(
                    ["Measure", "Value", "Eligible population / status"],
                    [
                        (
                            k["label"],
                            para(k["display"], NUM),
                            k["coverage_display"] + " · " + k["status_label"],
                        )
                        for k in projection["kpis"]
                    ],
                    [0.38, 0.26, 0.36],
                )
            )
            for k in projection["kpis"]:
                story.extend(para(k["label"] + " · " + limit, META) for limit in k["limitations"])
        elif part["panel"] == "report-comparisons":
            story.extend(analytical_tables(projection))
        else:
            story.append(
                para("Findings can overlap. Amounts retain their stated basis and conditions.")
            )
            if not projection["opportunities"]:
                story.append(para("No opportunity findings were selected."))
            else:
                story.append(
                    table(
                        ["Finding / priority", "Classification", "Amount and conditions"],
                        [
                            (
                                link(
                                    o["title"] + " · " + o["priority_label"].capitalize(), o["ref"]
                                ),
                                o["classification_label"].capitalize(),
                                (o["display"] if o["value"] is not None else "No amount claimed")
                                + " · "
                                + o["condition"],
                            )
                            for o in projection["opportunities"]
                        ],
                        [0.34, 0.26, 0.40],
                    )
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

    pdf.multiBuild(story, onFirstPage=furniture, onLaterPages=furniture, canvasmaker=invariant)
    output.seek(0)
    return output
