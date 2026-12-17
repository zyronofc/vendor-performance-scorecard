"""Vendor KPIs and a weighted scorecard.

Inputs are purchase-order lines. Each KPI is scaled 0-100 (higher is better)
and combined with weights into an overall score and an A-D grade.
"""
from __future__ import annotations

import pandas as pd

DEFAULT_WEIGHTS = {
    "on_time_score": 0.30,
    "quality_score": 0.30,
    "price_score": 0.20,
    "billing_score": 0.20,
}

REQUIRED = ["vendor", "category", "po_value", "promised_date", "delivered_date",
            "qty_ordered", "qty_rejected", "unit_rate", "benchmark_rate", "bill_error"]


def grade(score: float) -> str:
    if score >= 85:
        return "A - Preferred"
    if score >= 70:
        return "B - Approved"
    if score >= 55:
        return "C - Watchlist"
    return "D - Review / replace"


def score_vendors(po: pd.DataFrame, weights: dict | None = None,
                  min_pos: int = 3) -> pd.DataFrame:
    """Return one row per vendor with KPIs, weighted score and grade."""
    missing = [c for c in REQUIRED if c not in po.columns]
    if missing:
        raise ValueError(f"PO data missing columns: {', '.join(missing)}")
    w = weights or DEFAULT_WEIGHTS
    if abs(sum(w.values()) - 1) > 1e-6:
        raise ValueError("Weights must add up to 1")

    d = po.copy()
    d["promised_date"] = pd.to_datetime(d["promised_date"])
    d["delivered_date"] = pd.to_datetime(d["delivered_date"])
    d["delay_days"] = (d["delivered_date"] - d["promised_date"]).dt.days.clip(lower=0)
    d["on_time"] = d["delay_days"] == 0
    d["price_var_pct"] = 100 * (d["unit_rate"] - d["benchmark_rate"]) / d["benchmark_rate"]

    g = d.groupby("vendor").agg(
        category=("category", lambda s: s.mode().iat[0]),
        pos=("po_value", "size"),
        spend=("po_value", "sum"),
        on_time_pct=("on_time", "mean"),
        avg_delay_days=("delay_days", "mean"),
        qty_ordered=("qty_ordered", "sum"),
        qty_rejected=("qty_rejected", "sum"),
        price_var_pct=("price_var_pct", "mean"),
        bill_error_pct=("bill_error", "mean"),
    )
    g["on_time_pct"] *= 100
    g["bill_error_pct"] *= 100
    g["rejection_pct"] = 100 * g["qty_rejected"] / g["qty_ordered"]

    # Scale each KPI to 0-100
    g["on_time_score"] = g["on_time_pct"]
    g["quality_score"] = (100 - g["rejection_pct"] * 10).clip(0, 100)        # 10% rejects -> 0
    g["price_score"] = (100 - g["price_var_pct"] * 5).clip(0, 100)           # 20% over benchmark -> 0
    g["billing_score"] = 100 - g["bill_error_pct"]

    g["overall_score"] = sum(g[k] * v for k, v in w.items()).round(1)
    g["grade"] = g["overall_score"].apply(grade)
    g = g[g["pos"] >= min_pos]
    g = g.drop(columns=["qty_ordered", "qty_rejected"]).round(2)
    return g.sort_values("overall_score", ascending=False).reset_index()
