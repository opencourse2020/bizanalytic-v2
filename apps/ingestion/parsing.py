import csv
import io
import re
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import PurePosixPath
from zipfile import ZIP_DEFLATED, ZIP_STORED, BadZipFile, ZipFile
from zlib import error as CompressionError

from defusedxml import ElementTree
from defusedxml.common import DefusedXmlException
from django.conf import settings
from openpyxl import load_workbook
from openpyxl.utils.cell import coordinate_to_tuple
from openpyxl.utils.exceptions import InvalidFileException
from openpyxl.xml import DEFUSEDXML, LXML

DEFAULT_LIMITS = {
    "bytes": 5 * 1024 * 1024,
    "archive_bytes": 32 * 1024 * 1024,
    "archive_members": 200,
    "archive_ratio": 200,
    "rows": 20_000,
    "columns": 80,
    "sheets": 12,
    "cell_chars": 4096,
    "preview_rows": 10,
    "xml_elements": 900_000,
    "xml_depth": 64,
}
CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
FORMATS = {".csv": "csv", ".xlsx": "xlsx"}
DELIMITERS = (",", ";", "\t", "|")

ERRORS = {
    "unsupported_format": "Upload a CSV or a standard XLSX file.",
    "file_size": "The file is empty or exceeds the upload size limit.",
    "source_unavailable": "The original source is unavailable or changed. Upload the original again.",
    "text_encoding": "Use UTF-8, UTF-16 with a BOM, or Windows-1252 text.",
    "delimiter_ambiguous": "Export a consistently delimited CSV with one header row.",
    "header_invalid": "The first row must contain distinct column labels in nonempty columns.",
    "header_duplicate": "Rename duplicate column labels before uploading again.",
    "malformed_csv": "Use consistent columns and correctly quoted CSV values.",
    "workbook_invalid": "Upload a readable, standard XLSX workbook.",
    "workbook_unsupported": "Remove macros, external workbook links, merged cells and unsupported content.",
    "worksheet_invalid": "Choose a visible worksheet from the source.",
    "archive_limit": "The XLSX workbook exceeds the archive expansion or complexity limit.",
    "row_limit": "The file exceeds the configured row limit.",
    "column_limit": "The file exceeds the configured column limit.",
    "cell_limit": "A column label or cell exceeds the length limit or contains unsupported control characters.",
    "sheet_limit": "The workbook exceeds the configured worksheet limit.",
    "no_rows": "The selected source must contain at least one nonblank data record.",
    "queue_unavailable": "Validation could not be queued. Try validation again.",
    "authorization_changed": "The workspace or account is no longer eligible for processing.",
    "processing_failed": "Validation could not finish. Retry or contact support.",
}


class IntakeError(Exception):
    def __init__(self, code):
        self.code = code
        super().__init__(ERRORS[code])


def limit(name):
    return getattr(settings, "INGESTION_LIMITS", {}).get(name, DEFAULT_LIMITS[name])


@dataclass
class SourceRow:
    number: int
    cells: tuple
    formula_columns: tuple = ()


@dataclass
class ParsedSource:
    format: str
    headers: list = field(default_factory=list)
    rows: list = field(default_factory=list)
    sheets: list = field(default_factory=list)
    worksheet: str = ""
    encoding: str = ""
    delimiter: str = ""

    def metadata(self):
        return {
            "format": self.format,
            "headers": self.headers,
            "worksheets": self.sheets,
            "worksheet": self.worksheet,
            "encoding": self.encoding,
            "delimiter": self.delimiter,
            "row_count": len(self.rows) if self.headers else None,
            "row_count_exact": bool(self.headers),
            "preview": [
                {
                    "source_row": row.number,
                    "cells": [
                        str(value)[:256] if value is not None else None for value in row.cells
                    ],
                    "formula_columns": list(row.formula_columns),
                }
                for row in self.rows[: limit("preview_rows")]
            ],
            "formula_cells": sum(len(row.formula_columns) for row in self.rows),
        }


def read_bounded(stream):
    data = stream.read(limit("bytes") + 1)
    if not data or len(data) > limit("bytes"):
        raise IntakeError("file_size")
    return data


def header_key(value):
    return " ".join(value.strip().casefold().split())


def _header(cells):
    if not 2 <= len(cells) <= limit("columns"):
        raise IntakeError("column_limit" if len(cells) > limit("columns") else "header_invalid")
    if any(not isinstance(cell, str) or not header_key(cell) for cell in cells):
        raise IntakeError("header_invalid")
    if any(len(cell) > 160 or CONTROL.search(cell) for cell in cells):
        raise IntakeError("cell_limit")
    keys = [header_key(cell) for cell in cells]
    if len(keys) != len(set(keys)):
        raise IntakeError("header_duplicate")
    return [cell.strip() for cell in cells]


def _row_cells(cells):
    if any(
        len(str(value)) > limit("cell_chars") or CONTROL.search(str(value))
        for value in cells
        if value is not None
    ):
        raise IntakeError("cell_limit")


def _decode(data):
    try:
        if data.startswith((b"\xff\xfe", b"\xfe\xff")):
            return data.decode("utf-16"), "utf-16"
        try:
            return data.decode("utf-8-sig"), "utf-8-sig"
        except UnicodeDecodeError:
            return data.decode("cp1252"), "windows-1252"
    except UnicodeError:
        raise IntakeError("text_encoding") from None


def csv_source(data):
    source, encoding = _decode(data)
    if CONTROL.search(source):
        raise IntakeError("text_encoding")
    candidates = []
    for delimiter in DELIMITERS:
        try:
            columns = next(
                csv.reader(io.StringIO(source, newline=""), delimiter=delimiter, strict=True)
            )
        except (StopIteration, csv.Error):
            continue
        if len(columns) >= 2:
            candidates.append((len(columns), delimiter))
    if not candidates:
        raise IntakeError("delimiter_ambiguous")
    width = max(candidate[0] for candidate in candidates)
    best = [delimiter for size, delimiter in candidates if size == width]
    if len(best) != 1:
        raise IntakeError("delimiter_ambiguous")
    reader = csv.reader(io.StringIO(source, newline=""), delimiter=best[0], strict=True)
    try:
        headers = _header(next(reader))
        rows = []
        end = reader.line_num
        for cells in reader:
            start, end = end + 1, reader.line_num
            if not any(cell.strip() for cell in cells):
                continue
            if len(cells) != len(headers):
                raise IntakeError("malformed_csv")
            _row_cells(cells)
            rows.append(SourceRow(start, tuple(cells)))
            if len(rows) > limit("rows"):
                raise IntakeError("row_limit")
    except csv.Error:
        raise IntakeError("malformed_csv") from None
    if not rows:
        raise IntakeError("no_rows")
    return ParsedSource("csv", headers, rows, encoding=encoding, delimiter=best[0])


def _preflight_xml(archive, entry, budget):
    is_sheet = False
    row_number = column_number = 0
    stack = []
    with archive.open(entry) as stream:
        for event, node in ElementTree.iterparse(
            stream,
            events=("start", "end"),
            forbid_dtd=True,
            forbid_entities=True,
            forbid_external=True,
        ):
            if event == "end":
                stack.pop()
                node.clear()
                if stack:
                    stack[-1].remove(node)
                continue
            stack.append(node)
            budget -= 1
            if budget < 0 or len(stack) > limit("xml_depth"):
                raise IntakeError("archive_limit")
            tag = node.tag.rsplit("}", 1)[-1]
            if tag == "Relationship" and node.get("TargetMode", "").casefold() == "external":
                # Hyperlinks do not need to be followed. Reject workbook-related references.
                if not node.get("Type", "").endswith("/hyperlink"):
                    raise IntakeError("workbook_unsupported")
            if any(
                marker in node.get("ContentType", "").casefold()
                for marker in ("macroenabled", "vbaproject", "activex", "oleobject")
            ):
                raise IntakeError("workbook_unsupported")
            if tag == "worksheet":
                is_sheet = True
            if not is_sheet:
                continue
            if tag == "mergeCell":
                raise IntakeError("workbook_unsupported")
            if tag == "row":
                row_number = int(node.get("r")) if node.get("r") else row_number + 1
                column_number = 0
                if not 1 <= row_number <= limit("rows") + 1:
                    raise IntakeError("row_limit")
            if tag == "c":
                row, column_number = (
                    coordinate_to_tuple(node.get("r"))
                    if node.get("r")
                    else (row_number, column_number + 1)
                )
                if row != row_number:
                    raise IntakeError("workbook_invalid")
                if not 1 <= column_number <= limit("columns"):
                    raise IntakeError("column_limit")
    return budget


@contextmanager
def _workbook(data):
    if not DEFUSEDXML or LXML:
        # The locked XLSX stack uses hardened XML without the optional lxml backend.
        raise IntakeError("workbook_invalid")
    try:
        with ZipFile(io.BytesIO(data)) as archive:
            entries = archive.infolist()
            if len(entries) > limit("archive_members"):
                raise IntakeError("archive_limit")
            names = {entry.filename for entry in entries}
            if len(names) != len(entries) or "xl/workbook.xml" not in names:
                raise IntakeError("workbook_invalid")
            if sum(entry.file_size for entry in entries) > limit("archive_bytes"):
                raise IntakeError("archive_limit")
            budget = limit("xml_elements")
            for entry in entries:
                name = entry.filename
                if (
                    PurePosixPath(name).is_absolute()
                    or ".." in PurePosixPath(name).parts
                    or "\\" in name
                    or entry.flag_bits & 1
                    or entry.compress_type not in (ZIP_STORED, ZIP_DEFLATED)
                ):
                    raise IntakeError("workbook_unsupported")
                if entry.file_size > limit("archive_ratio") * max(1, entry.compress_size):
                    raise IntakeError("archive_limit")
                if any(
                    part in name.lower()
                    for part in ("vbaproject", "xl/externallinks/", "xl/activex/", "xl/embeddings/")
                ):
                    raise IntakeError("workbook_unsupported")
                if not entry.is_dir():
                    if not name.endswith((".xml", ".rels")):
                        raise IntakeError("workbook_unsupported")
                    budget = _preflight_xml(archive, entry, budget)
        book = load_workbook(io.BytesIO(data), read_only=True, data_only=False, keep_links=False)
        try:
            yield book
        finally:
            book.close()
    except IntakeError:
        raise
    except (
        BadZipFile,
        CompressionError,
        DefusedXmlException,
        InvalidFileException,
        OSError,
        ValueError,
        TypeError,
        KeyError,
        IndexError,
        RuntimeError,
        ElementTree.ParseError,
        OverflowError,
        AttributeError,
    ):
        raise IntakeError("workbook_invalid") from None


def xlsx_source(data, worksheet=""):
    with _workbook(data) as book:
        if len(book.sheetnames) > limit("sheets"):
            raise IntakeError("sheet_limit")
        sheets = [sheet.title for sheet in book.worksheets if sheet.sheet_state == "visible"]
        if not sheets or (worksheet and worksheet not in sheets):
            raise IntakeError("worksheet_invalid")
        if not worksheet and len(sheets) != 1:
            return ParsedSource("xlsx", sheets=sheets)
        worksheet = worksheet or sheets[0]
        sheet = book[worksheet]
        sheet.reset_dimensions()
        iterator = sheet.iter_rows(max_row=limit("rows") + 2)
        first = next(iterator, ())
        if any(getattr(cell, "data_type", "") == "f" for cell in first):
            raise IntakeError("header_invalid")
        headers = _header([cell.value for cell in first])
        rows = []
        for number, cells in enumerate(iterator, start=2):
            formulas = tuple(
                i for i, cell in enumerate(cells) if getattr(cell, "data_type", "") in ("f", "e")
            )
            values = tuple(None if i in formulas else cell.value for i, cell in enumerate(cells))
            if not formulas and not any(
                value is not None and str(value).strip() for value in values
            ):
                continue
            if number > limit("rows") + 1:
                raise IntakeError("row_limit")
            if any(value is not None for value in values[len(headers) :]) or any(
                i >= len(headers) for i in formulas
            ):
                raise IntakeError("header_invalid")
            values = values[: len(headers)] + (None,) * max(0, len(headers) - len(values))
            _row_cells(values)
            rows.append(SourceRow(number, values, formulas))
        if not rows:
            raise IntakeError("no_rows")
        return ParsedSource("xlsx", headers, rows, sheets, worksheet)


def parse(data, format_name, worksheet=""):
    if format_name == "csv" and not worksheet:
        return csv_source(data)
    if format_name == "xlsx":
        return xlsx_source(data, worksheet)
    raise IntakeError("unsupported_format")
