# Vendor Performance Scorecard

Ranks construction-material vendors on **delivery, quality, price and billing accuracy**, turning purchase-order history into a single weighted score and an A to D grade that procurement can act on.

Built from my day-to-day work managing 100+ vendors on PWD and Minor Irrigation projects, where vendor choice depends on more than the lowest rate.

> All vendors and figures are synthetic and for demonstration only.

![Scorecard ranking](images/scorecard_ranking.png)

## How the score works

| KPI | Measure | Scale to 0-100 | Weight |
|---|---|---|---|
| On-time delivery | % of POs delivered on or before promised date | as is | 30% |
| Quality | % of quantity rejected at site | 10% rejected = 0 | 30% |
| Price | Average rate vs benchmark / last-negotiated rate | 20% above benchmark = 0 | 20% |
| Billing accuracy | % of bills with no error | as is | 20% |

| Grade | Score | Action |
|---|---|---|
| A - Preferred | 85+ | First call for new POs, negotiate volume |
| B - Approved | 70-85 | Normal use |
| C - Watchlist | 55-70 | Review with vendor, set improvement targets |
| D - Review / replace | below 55 | Find alternatives before next tender |

Weights are configurable in `scorecard/metrics.py`. Vendors with fewer than 3 POs are left out so one bad order does not decide a grade.

![Delivery vs quality](images/delivery_vs_quality.png)

## Outputs

- `output/vendor_scorecard.xlsx` with sheets for the full scorecard, a summary by grade, and an action list of D-grade vendors
- `output/vendor_scorecard.csv` ready to load into **Power BI** as the scorecard table, alongside `data/purchase_orders.csv` as the transaction table
- Charts in `images/`

## Quick start

```bash
pip install -r requirements.txt
python make_sample_data.py     # 686 synthetic PO lines, 40 vendors, 18 months
python build_scorecard.py      # builds the Excel, CSV and charts
pytest -q
```

To use your own data, replace `data/purchase_orders.csv` with a file that has these columns:
`vendor, category, po_value, promised_date, delivered_date, qty_ordered, qty_rejected, unit_rate, benchmark_rate, bill_error`

## Power BI tips

Load both CSVs, relate them on `vendor`, and build: a KPI card row (vendors, spend, % spend with A/B vendors), a ranked bar of `overall_score` coloured by `grade`, and a scatter of `on_time_pct` vs `rejection_pct` sized by `spend` with a `category` slicer.

## Skills shown

Vendor management, KPI design, Python (pandas, matplotlib), Excel reporting, Power BI data modelling, unit testing.

## Author

**Darshan Harish Bhandary** · Procurement Analyst · MBA in Analytics and Data Science
