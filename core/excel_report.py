"""Formatted Excel workbook export: Summary sheet + Clean Data sheet."""
from __future__ import annotations

import io

import pandas as pd
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from .analyzer import SalesReport

ACCENT = "1F519B"
LIGHT = "EEF3FA"

_header_font = Font(bold=True, color="FFFFFF", size=11)
_header_fill = PatternFill("solid", fgColor=ACCENT)
_thin = Side(style="thin", color="D0D7E2")
_border = Border(left=_thin, right=_thin, top=_thin, bottom=_thin)


def _write_table(ws, df: pd.DataFrame, start_row: int, title: str | None = None,
                 money_cols: set[str] = frozenset()) -> int:
    r = start_row
    if title:
        c = ws.cell(row=r, column=1, value=title)
        c.font = Font(bold=True, size=13, color=ACCENT)
        r += 1
    for j, col in enumerate(df.columns, start=1):
        c = ws.cell(row=r, column=j, value=str(col).title())
        c.font, c.fill, c.border = _header_font, _header_fill, _border
        c.alignment = Alignment(horizontal="center")
    r += 1
    for i, (_, row) in enumerate(df.iterrows()):
        for j, (col, val) in enumerate(zip(df.columns, row), start=1):
            if pd.isna(val):
                val = None
            elif hasattr(val, "to_pydatetime"):
                val = val.to_pydatetime()
            c = ws.cell(row=r, column=j, value=val)
            c.border = _border
            if i % 2:
                c.fill = PatternFill("solid", fgColor=LIGHT)
            if col in money_cols:
                c.number_format = "#,##0.00"
        r += 1
    return r + 1


def _autofit(ws, max_width: int = 45):
    for col_cells in ws.columns:
        letter = get_column_letter(col_cells[0].column)
        width = max((len(str(c.value)) for c in col_cells if c.value is not None), default=8)
        ws.column_dimensions[letter].width = min(max_width, max(10, width + 3))


def build_excel(clean_df: pd.DataFrame, report: SalesReport,
                title: str = "Sales Report") -> bytes:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        wb = writer.book

        # ---- Summary sheet
        ws = wb.create_sheet("Summary", 0)
        c = ws.cell(row=1, column=1, value=title)
        c.font = Font(bold=True, size=16, color=ACCENT)
        if report.period:
            ws.cell(row=2, column=1, value=report.period).font = Font(size=10, color="697078")

        r = 4
        kpi_df = pd.DataFrame(
            [(k, v) for k, v in report.kpis.items()], columns=["Metric", "Value"])
        r = _write_table(ws, kpi_df, r, "Key Metrics", money_cols={"Value"})

        sections = [
            (report.monthly, "Revenue by Month"),
            (report.top_products, "Top Products"),
            (report.top_customers, "Top Customers"),
            (report.by_category, "Revenue by Category"),
            (report.by_region, "Revenue by Region"),
        ]
        for df, label in sections:
            if df is not None and len(df):
                r = _write_table(ws, df, r, label, money_cols={"revenue"})
        _autofit(ws)

        # ---- Clean Data sheet
        ws2 = wb.create_sheet("Clean Data", 1)
        _write_table(ws2, clean_df, 1)
        ws2.freeze_panes = "A2"
        _autofit(ws2)

    return buf.getvalue()
