"""Sales analytics: computes KPIs and breakdowns from a cleaned DataFrame."""
from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd


@dataclass
class SalesReport:
    kpis: dict = field(default_factory=dict)
    monthly: pd.DataFrame | None = None       # month, revenue, orders
    top_products: pd.DataFrame | None = None  # product, revenue, orders
    top_customers: pd.DataFrame | None = None
    by_category: pd.DataFrame | None = None
    by_region: pd.DataFrame | None = None
    period: str = ""


def analyze(df: pd.DataFrame, mapping: dict, top_n: int = 10) -> SalesReport:
    rep = SalesReport()
    tc = mapping.get("total")
    if not tc or tc not in df.columns:
        raise ValueError("No revenue/total column detected - cannot build a sales report.")

    revenue = float(df[tc].sum())
    orders = int(len(df))
    rep.kpis = {
        "Total Revenue": revenue,
        "Orders / Rows": orders,
        "Average Order Value": revenue / orders if orders else 0.0,
    }

    if (qc := mapping.get("quantity")) and qc in df.columns:
        rep.kpis["Units Sold"] = float(df[qc].sum())

    dc = mapping.get("date")
    if dc and dc in df.columns and df[dc].notna().any():
        dates = df[dc].dropna()
        rep.period = f"{dates.min():%b %d, %Y} - {dates.max():%b %d, %Y}"
        m = (
            df.dropna(subset=[dc])
            .assign(_month=lambda d: d[dc].dt.to_period("M").astype(str))
            .groupby("_month")
            .agg(revenue=(tc, "sum"), orders=(tc, "count"))
            .reset_index()
            .rename(columns={"_month": "month"})
            .sort_values("month")
        )
        rep.monthly = m
        if len(m) > 1:
            rep.kpis["Best Month"] = m.loc[m["revenue"].idxmax(), "month"]

    def breakdown(role: str) -> pd.DataFrame | None:
        col = mapping.get(role)
        if not col or col not in df.columns:
            return None
        g = (
            df.dropna(subset=[col])
            .groupby(col)
            .agg(revenue=(tc, "sum"), orders=(tc, "count"))
            .reset_index()
            .rename(columns={col: role})
            .sort_values("revenue", ascending=False)
            .head(top_n)
        )
        return g if len(g) else None

    rep.top_products = breakdown("product")
    rep.top_customers = breakdown("customer")
    rep.by_category = breakdown("category")
    rep.by_region = breakdown("region")

    if rep.top_products is not None and len(rep.top_products):
        rep.kpis["Top Product"] = str(rep.top_products.iloc[0]["product"])

    return rep
