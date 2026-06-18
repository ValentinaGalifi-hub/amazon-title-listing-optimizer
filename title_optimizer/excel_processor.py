"""Processes an Amazon 'Report Offerte per Categoria' workbook in place,
updating only 'Nome dell'articolo' and 'Caratteristiche principali
articolo' on the 'Modello' sheet. Every other sheet, column, row,
formula and style is left untouched.
"""

import io
import re

from openpyxl import load_workbook

from .splitter import split_title

SHEET_NAME = "Modello"

NAME_HEADER_PATTERNS = ["nome dell'articolo", "nome dell’articolo", "nome articolo"]
FEATURES_HEADER_PATTERNS = [
    "caratteristiche principali articolo",
    "caratteristiche principali dell'articolo",
    "caratteristiche principali",
]

_INTERNAL_FIELD_RE = re.compile(r"^[a-z0-9_]+$")


def _normalize(value) -> str:
    if value is None:
        return ""
    return str(value).strip().lower()


def _find_sheet(workbook):
    for name in workbook.sheetnames:
        if name.strip().lower() == SHEET_NAME.lower():
            return workbook[name]
    raise ValueError(f"Foglio '{SHEET_NAME}' non trovato nel file caricato.")


def _find_header_columns(sheet, max_header_rows: int = 10):
    """Scan the first rows of the sheet to locate the header row and the
    column indexes for the two target fields."""
    for row in range(1, min(max_header_rows, sheet.max_row) + 1):
        name_col = None
        features_col = None
        for col in range(1, sheet.max_column + 1):
            value = _normalize(sheet.cell(row=row, column=col).value)
            if not value:
                continue
            if name_col is None and any(p in value for p in NAME_HEADER_PATTERNS):
                name_col = col
            if features_col is None and any(p in value for p in FEATURES_HEADER_PATTERNS):
                features_col = col
        if name_col is not None:
            return row, name_col, features_col
    raise ValueError(
        f"Colonna 'Nome dell'articolo' non trovata nelle prime {max_header_rows} righe "
        f"del foglio '{SHEET_NAME}'."
    )


def _find_data_start(sheet, header_row: int, name_col: int) -> int:
    """Amazon templates often have extra header rows below the friendly
    label (e.g. an internal snake_case field name). Skip those rows."""
    row = header_row + 1
    while row <= sheet.max_row:
        value = sheet.cell(row=row, column=name_col).value
        if value is None or str(value).strip() == "":
            row += 1
            continue
        if _INTERNAL_FIELD_RE.match(str(value).strip()):
            row += 1
            continue
        break
    return row


def process_workbook(file_obj, keep_vba: bool = False):
    """Process an Amazon offers report.

    `file_obj` is a path or a file-like object containing the .xlsx/.xlsm
    data. Set `keep_vba=True` for macro-enabled (.xlsm) files so any
    macros are preserved in the output. Returns (output_bytes, summary)
    where `summary` is a dict with counters about what was changed.
    """
    workbook = load_workbook(file_obj, keep_vba=keep_vba)
    sheet = _find_sheet(workbook)
    header_row, name_col, features_col = _find_header_columns(sheet)

    if features_col is None:
        raise ValueError(
            "Colonna 'Caratteristiche principali articolo' non trovata nel foglio "
            f"'{SHEET_NAME}'."
        )

    data_start = _find_data_start(sheet, header_row, name_col)

    summary = {"rows_scanned": 0, "rows_updated": 0, "rows_unchanged": 0}

    for row in range(data_start, sheet.max_row + 1):
        title = sheet.cell(row=row, column=name_col).value
        if title is None or str(title).strip() == "":
            continue

        summary["rows_scanned"] += 1
        title = str(title).strip()

        new_name, new_features = split_title(title)
        if new_features == "":
            summary["rows_unchanged"] += 1
            continue

        sheet.cell(row=row, column=name_col).value = new_name
        sheet.cell(row=row, column=features_col).value = new_features
        summary["rows_updated"] += 1

    output = io.BytesIO()
    workbook.save(output)
    output.seek(0)
    return output.getvalue(), summary
