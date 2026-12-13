from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).parent / "fixtures" / "p5a"
MINIMAL = (ROOT / "synthetic_minimal.csv").read_bytes()
FREIGHT = (ROOT / "synthetic_freight.csv").read_bytes()
EXCEPTIONS = (ROOT / "synthetic_exceptions.csv").read_bytes()
MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
PKG = "http://schemas.openxmlformats.org/package/2006/relationships"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
TYPES = "http://schemas.openxmlformats.org/package/2006/content-types"
CONTENT = "application/vnd.openxmlformats-officedocument.spreadsheetml"


def workbook(*, second=False, formula=False, merge=False):
    """Deterministic values-only XLSX fixture, independent of the application's reader."""
    titles = ("Shipments", "Also shipments") if second else ("Shipments",)
    sheets = []
    links = []
    overrides = []
    stream = BytesIO()
    with ZipFile(stream, "w") as book:

        def add(name, body):
            entry = ZipInfo(name, (2000, 1, 1, 0, 0, 0))
            book.writestr(entry, body, compress_type=ZIP_DEFLATED)

        for i, title in enumerate(titles, 1):
            sheets.append(f'<sheet name="{title}" sheetId="{i}" r:id="rId{i}"/>')
            path = f"worksheets/sheet{i}.xml"
            links.append(f'<Relationship Id="rId{i}" Type="{REL}/worksheet" Target="{path}"/>')
            overrides.append(
                f'<Override PartName="/xl/{path}" ContentType="{CONTENT}.worksheet+xml"/>'
            )
            row_values = (
                ("ShipmentID", "Date_ship", "OriginCity", "DestinationCity", "FreightCost_USD"),
                (f"SYN-XLSX-{i}", "2026-09-10", "Synthetic North", "Synthetic South", "120.55"),
            )
            records = []
            for row, values in enumerate(row_values, 1):
                parts = []
                for column, value in zip("ABCDE", values, strict=True):
                    cell = f"{column}{row}"
                    if row == 2 and column == "E":
                        raw = "<f>1+1</f><v>2</v>" if formula else f"<v>{value}</v>"
                        parts.append(f'<c r="{cell}" t="n">{raw}</c>')
                    else:
                        parts.append(
                            f'<c r="{cell}" t="inlineStr"><is><t>{escape(value)}</t></is></c>'
                        )
                records.append(f'<row r="{row}">{"".join(parts)}</row>')
            merged = '<mergeCells count="1"><mergeCell ref="A1:B1"/></mergeCells>' if merge else ""
            add(
                "xl/" + path,
                f'<worksheet xmlns="{MAIN}"><dimension ref="A1:E2"/><sheetData>{"".join(records)}</sheetData>{merged}</worksheet>',
            )
        add(
            "xl/workbook.xml",
            f'<workbook xmlns="{MAIN}" xmlns:r="{REL}"><sheets>{"".join(sheets)}</sheets></workbook>',
        )
        add(
            "xl/_rels/workbook.xml.rels",
            f'<Relationships xmlns="{PKG}">{"".join(links)}</Relationships>',
        )
        add(
            "_rels/.rels",
            f'<Relationships xmlns="{PKG}"><Relationship Id="rId1" Type="{REL}/officeDocument" Target="xl/workbook.xml"/></Relationships>',
        )
        add(
            "[Content_Types].xml",
            f'<Types xmlns="{TYPES}"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Override PartName="/xl/workbook.xml" ContentType="{CONTENT}.sheet.main+xml"/>{"".join(overrides)}</Types>',
        )
    return stream.getvalue()
