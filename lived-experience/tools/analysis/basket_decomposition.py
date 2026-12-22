"""Paying more for the same, for less, or for more? (author, 2026-12-07)

    /opt/homebrew/anaconda3/bin/python tools/analysis/basket_decomposition.py

For households headed by 25-44-year-olds (BLS CE, mean of the 25-34 and 35-44
bands), splits each basket item's realized share of income into:
  price vs income  = item CPI / CE income, relative to the 1990s
  quantity         = CE dollars / item CPI, relative to the 1990s (real amount bought,
                     quality-adjusted as the CPI defines it)
realized share = 1990s share x price-vs-income x quantity / 1 (identity, by construction).
Writes report/analysis/basket_decomposition.csv and prints the table.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "data" / "derived"
annual = pd.read_csv(D / "annual" / (D / "annual" / "LATEST").read_text().strip() / "annual.csv")
cpi = annual.pivot(index="year", columns="series", values="value")
ce = pd.read_csv(ROOT / "research" / "findings" / "R-19_table.csv")
ce = ce[ce.age_band.isin(["25-34", "35-44"])].groupby(["year", "item"]).dollars.mean().unstack()
ITEMS = {"housing": "CUUR0000SEHA", "health_care": "CPIMEDSL", "transportation": "CPITRNSL", "education": "CUUR0000SEEB01"}
WINDOWS = {"born 1960 (1990-99)": (1990, 1999), "born 1970 (2000-09)": (2000, 2009), "born 1985 (2015-24)": (2015, 2024)}
inc = ce["income_before_taxes"]
rows = []
for item, series in ITEMS.items():
    share = ce[item] / inc * 100
    price_rel = cpi[series] / inc
    qty = ce[item] / cpi[series]
    base = {k: v.loc[1990:1999].mean() for k, v in (("share", share), ("price", price_rel), ("qty", qty))}
    for label, (a, b) in WINDOWS.items():
        rows.append({"item": item, "window": label,
                     "realized_share_pct": round(share.loc[a:b].mean(), 2),
                     "price_vs_income_idx": round(price_rel.loc[a:b].mean() / base["price"] * 100, 1),
                     "quantity_idx": round(qty.loc[a:b].mean() / base["qty"] * 100, 1)})
out = pd.DataFrame(rows)
(ROOT / "report" / "analysis").mkdir(parents=True, exist_ok=True)
out.to_csv(ROOT / "report" / "analysis" / "basket_decomposition.csv", index=False)
print(out.to_string(index=False))
