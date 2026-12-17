"""Build the vendor scorecard: Excel report, Power BI-ready CSVs and charts."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from scorecard import score_vendors

ROOT = Path(__file__).parent
OUT, IMG = ROOT / "output", ROOT / "images"
GRADE_COLORS = {"A": "#2a9d8f", "B": "#8ab17d", "C": "#e9c46a", "D": "#e76f51"}


def main() -> None:
    po = pd.read_csv(ROOT / "data" / "purchase_orders.csv")
    sc = score_vendors(po)

    OUT.mkdir(exist_ok=True)
    IMG.mkdir(exist_ok=True)
    sc.to_csv(OUT / "vendor_scorecard.csv", index=False)            # Power BI fact table
    with pd.ExcelWriter(OUT / "vendor_scorecard.xlsx") as xw:
        sc.to_excel(xw, sheet_name="Scorecard", index=False)
        sc.groupby("grade").agg(vendors=("vendor", "size"), spend=("spend", "sum")) \
          .to_excel(xw, sheet_name="By grade")
        sc[sc.grade.str.startswith("D")].to_excel(xw, sheet_name="Action list", index=False)

    # Chart 1: ranked scores
    top = sc.sort_values("overall_score")
    fig, ax = plt.subplots(figsize=(9, 10))
    ax.barh(top.vendor, top.overall_score,
            color=[GRADE_COLORS[g[0]] for g in top.grade])
    for x in (55, 70, 85):
        ax.axvline(x, color="#999", lw=0.8, ls="--")
    ax.set_xlabel("Overall score (0-100)")
    ax.set_title("Vendor performance scorecard (dashed lines = grade cut-offs)")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(IMG / "scorecard_ranking.png", dpi=120)

    # Chart 2: on-time vs quality, bubble = spend
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.scatter(sc.on_time_pct, 100 - sc.rejection_pct, s=sc.spend / sc.spend.max() * 900,
               c=[GRADE_COLORS[g[0]] for g in sc.grade], alpha=0.75, edgecolor="white")
    ax.set_xlabel("On-time delivery (%)")
    ax.set_ylabel("Accepted quantity (%)")
    ax.set_title("Delivery vs quality (bubble size = spend)")
    from matplotlib.lines import Line2D
    ax.legend(handles=[Line2D([], [], marker="o", ls="", color=c, markersize=9, label=f"Grade {g}")
                       for g, c in GRADE_COLORS.items()], frameon=False, loc="lower left")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(IMG / "delivery_vs_quality.png", dpi=120)

    print(sc[["vendor", "overall_score", "grade"]].head(5).to_string(index=False))
    print("...")
    print(sc.grade.value_counts().sort_index().to_string())


if __name__ == "__main__":
    main()
