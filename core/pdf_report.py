"""Professional PDF sales report built with fpdf2 + matplotlib charts."""
from __future__ import annotations

import io
from datetime import datetime

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from fpdf import FPDF

from .analyzer import SalesReport

ACCENT = (31, 81, 155)      # deep blue
LIGHT = (238, 243, 250)
GREY = (105, 112, 122)
DARK = (33, 37, 41)


def _money(v: float) -> str:
    if isinstance(v, (int, float)) and float(v).is_integer():
        return f"{v:,.0f}"
    return f"{v:,.2f}"


class ReportPDF(FPDF):
    def __init__(self, title: str, period: str):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.title_text = title
        self.period_text = period
        self.set_auto_page_break(auto=True, margin=18)

    def header(self):
        self.set_fill_color(*ACCENT)
        self.rect(0, 0, 210, 24, "F")
        self.set_xy(12, 6)
        self.set_font("Helvetica", "B", 16)
        self.set_text_color(255, 255, 255)
        self.cell(0, 8, self.title_text, ln=1)
        self.set_x(12)
        self.set_font("Helvetica", "", 9)
        sub = self.period_text or f"Generated {datetime.now():%b %d, %Y}"
        self.cell(0, 5, sub)
        self.set_y(30)
        self.set_text_color(*DARK)

    def footer(self):
        self.set_y(-14)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(*GREY)
        self.cell(0, 6, f"Page {self.page_no()}  |  Generated with ReportForge", align="C")

    # ---- building blocks -------------------------------------------------
    def section_title(self, text: str):
        self.ln(4)
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(*ACCENT)
        self.cell(0, 8, text, ln=1)
        self.set_draw_color(*ACCENT)
        self.set_line_width(0.4)
        self.line(self.l_margin, self.get_y(), self.l_margin + 60, self.get_y())
        self.ln(3)
        self.set_text_color(*DARK)

    def kpi_cards(self, kpis: dict):
        items = list(kpis.items())
        per_row, gap = 3, 4
        w = (self.w - self.l_margin - self.r_margin - gap * (per_row - 1)) / per_row
        h = 20
        for i in range(0, len(items), per_row):
            y = self.get_y()
            if y + h > self.h - 20:
                self.add_page()
                y = self.get_y()
            for j, (label, value) in enumerate(items[i:i + per_row]):
                x = self.l_margin + j * (w + gap)
                self.set_fill_color(*LIGHT)
                self.rect(x, y, w, h, "F")
                self.set_xy(x + 3, y + 3)
                self.set_font("Helvetica", "", 8)
                self.set_text_color(*GREY)
                self.cell(w - 6, 4, str(label))
                self.set_xy(x + 3, y + 9)
                self.set_font("Helvetica", "B", 12)
                self.set_text_color(*DARK)
                text = _money(value) if isinstance(value, (int, float)) else str(value)
                self.cell(w - 6, 7, text[:28])
            self.set_y(y + h + 3)

    def table(self, df: pd.DataFrame, headers: list[str], money_cols: set[int]):
        widths = [90] + [(self.w - self.l_margin - self.r_margin - 90) / (len(headers) - 1)] * (len(headers) - 1)
        self.set_font("Helvetica", "B", 9)
        self.set_fill_color(*ACCENT)
        self.set_text_color(255, 255, 255)
        for wd, htxt in zip(widths, headers):
            self.cell(wd, 7, f" {htxt}", fill=True)
        self.ln()
        self.set_text_color(*DARK)
        self.set_font("Helvetica", "", 9)
        for i, (_, row) in enumerate(df.iterrows()):
            if self.get_y() > self.h - 26:
                self.add_page()
            self.set_fill_color(*(LIGHT if i % 2 else (255, 255, 255)))
            for j, (wd, val) in enumerate(zip(widths, row)):
                text = _money(val) if j in money_cols and isinstance(val, (int, float)) else str(val)
                self.cell(wd, 6.5, f" {text[:52]}", fill=True,
                          align="R" if j in money_cols else "L")
            self.ln()
        self.ln(2)

    def chart(self, fig):
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
        plt.close(fig)
        buf.seek(0)
        w = self.w - self.l_margin - self.r_margin
        if self.get_y() + w * 0.45 > self.h - 20:
            self.add_page()
        self.image(buf, x=self.l_margin, w=w)
        self.ln(3)


def _style_ax(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=8)
    ax.grid(axis="y", alpha=0.3, linewidth=0.5)


def build_pdf(report: SalesReport, title: str = "Sales Report") -> bytes:
    pdf = ReportPDF(title, report.period)
    pdf.add_page()

    pdf.section_title("Key Metrics")
    pdf.kpi_cards(report.kpis)

    if report.monthly is not None and len(report.monthly) > 1:
        pdf.section_title("Revenue by Month")
        fig, ax = plt.subplots(figsize=(8, 3))
        ax.bar(report.monthly["month"], report.monthly["revenue"],
               color="#1F519B", width=0.6)
        _style_ax(ax)
        ax.set_ylabel("Revenue", fontsize=8)
        plt.xticks(rotation=45, ha="right")
        pdf.chart(fig)

    def add_breakdown(df, label, name_col):
        if df is None or not len(df):
            return
        pdf.section_title(label)
        if len(df) >= 3:
            fig, ax = plt.subplots(figsize=(8, max(2, 0.35 * len(df))))
            d = df.iloc[::-1]
            ax.barh(d[name_col].astype(str).str[:32], d["revenue"], color="#1F519B")
            _style_ax(ax)
            ax.grid(axis="x", alpha=0.3, linewidth=0.5)
            ax.grid(axis="y", alpha=0)
            pdf.chart(fig)
        out = df.rename(columns={name_col: name_col.title(),
                                 "revenue": "Revenue", "orders": "Orders"})
        pdf.table(out, list(out.columns), money_cols={1})

    add_breakdown(report.top_products, "Top Products", "product")
    add_breakdown(report.top_customers, "Top Customers", "customer")
    add_breakdown(report.by_category, "Revenue by Category", "category")
    add_breakdown(report.by_region, "Revenue by Region", "region")

    return bytes(pdf.output())
