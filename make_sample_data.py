"""Synthetic PO history for 40 construction vendors over 18 months (illustrative only)."""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
CATS = {
    "Cement": 420, "Steel (TMT)": 64000, "Aggregates": 1450, "Bitumen": 52000,
    "RCC Pipes": 5800, "Sand": 1900, "Electrical": 850, "Hardware": 320,
}
PROJECTS = ["PWD Road - Package 1", "PWD Road - Package 2", "MI Canal Lining",
            "MI Check Dam", "PWD Bridge Works"]

vendors = []
for i in range(40):
    vendors.append({
        "vendor": f"V{i + 1:02d} {list(CATS)[i % 8].split()[0]} Supplier",
        "category": list(CATS)[i % 8],
        "reliability": rng.beta(6, 2),     # chance of on-time delivery
        "quality": rng.beta(2, 25),        # mean rejection rate
        "price_bias": rng.normal(0.02, 0.05),
        "billing": rng.beta(2, 12),        # chance a bill has an error
    })

rows = []
start = pd.Timestamp("2025-06-01")
for v in vendors:
    for _ in range(rng.integers(6, 30)):
        po_date = start + pd.Timedelta(days=int(rng.integers(0, 540)))
        lead = int(rng.integers(5, 21))
        promised = po_date + pd.Timedelta(days=lead)
        delay = 0 if rng.random() < v["reliability"] else int(rng.integers(1, 15))
        bench = CATS[v["category"]] * rng.normal(1, 0.03)
        rate = bench * (1 + v["price_bias"] + rng.normal(0, 0.02))
        qty = int(rng.integers(20, 600)) if CATS[v["category"]] < 10000 else int(rng.integers(2, 40))
        rows.append({
            "po_no": f"PO-{len(rows) + 1:05d}",
            "po_date": po_date.date(),
            "project": rng.choice(PROJECTS),
            "vendor": v["vendor"],
            "category": v["category"],
            "qty_ordered": qty,
            "qty_rejected": int(rng.binomial(qty, v["quality"])),
            "unit_rate": round(rate, 2),
            "benchmark_rate": round(bench, 2),
            "po_value": round(qty * rate, 2),
            "promised_date": promised.date(),
            "delivered_date": (promised + pd.Timedelta(days=delay)).date(),
            "bill_error": int(rng.random() < v["billing"]),
        })

if __name__ == "__main__":
    out = Path(__file__).parent / "data" / "purchase_orders.csv"
    pd.DataFrame(rows).to_csv(out, index=False)
    print(f"Wrote {len(rows)} PO lines to {out}")
