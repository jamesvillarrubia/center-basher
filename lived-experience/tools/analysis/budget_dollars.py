"""A young family's budget in 2025 dollars, by generation (author, 2026-12-07: every line in dollars).

    /opt/homebrew/anaconda3/bin/python tools/analysis/budget_dollars.py

For each generation's 30s (born 1960: 1990-99, 1970: 2000-09, 1985: 2015-24):
  income      = median income of householders 25-44 (Census H-10, 2025 dollars), window mean
  item k      = (1990s weight_k x price_k / householder income, relative to 1990s) x income   [B3 components]
  student loans = all-family burden (A-040) x income
  left over   = income - sum of items
Shares are window means of yearly values, so item dollars sum to the B3 share of income.
Writes report/analysis/budget_dollars.csv.
"""
import sys
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from pipeline.metrics import linked_index, loan_burden  # noqa: E402

D = ROOT / "data" / "derived"
w = pd.read_csv(D / "annual" / (D / "annual" / "LATEST").read_text().strip() / "annual.csv").pivot(
    index="year", columns="series", values="value")
f = {i["id"]: i for i in yaml.safe_load((ROOT / "config" / "indicators.yaml").read_text())["indicators"]}["B3"]["formula"]
reg = {a["id"]: a for a in yaml.safe_load((ROOT / "assumptions" / "register.yaml").read_text())["assumptions"]}
WIN = {"boomer50": (1980, 1989), "boomer": (1990, 1999), "genx": (2000, 2009), "millennial": (2015, 2024)}
LABEL = {"housing_rent": "Housing", "housing_utilities": "Housing", "housing_goods": "Housing", "health": "Health coverage", "transport": "Transportation", "education": "Tuition and school fees",
         "childcare": "Childcare"}
b0, b1 = f["base_years"]
inc_n = w[f["income"]] / w[f["income"]].loc[b0:b1].mean()
real = w["hh_income_25_44_real"]


def price(spec):
    if isinstance(spec, str):
        return w[spec]
    e, l_ = (w[x].dropna().to_dict() for x in spec["link"])
    return pd.Series(linked_index(e, l_, spec["at"]), dtype=float).reindex(w.index)


share = {}
for k, (ws, ps) in f["components"].items():
    p = price(ps)
    share[LABEL[k]] = share.get(LABEL[k], 0) + w[ws].loc[b0:b1].dropna().mean() * (p / p.loc[b0:b1].dropna().mean()) / inc_n
pl = f["plus_loan"]
terms = reg[pl["terms"]]["parameter"]
obs = {y: loan_burden(float(w[pl["balance"]][y]), float(w[pl["income"]][y]), terms["rate"], terms["years"],
                      share_pct=float(w[pl["share"]][y]))
       for y in w.index if all(pd.notna(w[pl[k]].get(y)) for k in ("balance", "income", "share"))}
share["Student loan payments"] = pd.Series(obs).reindex(range(min(obs), max(obs) + 1)).interpolate().reindex(w.index)

rows = []
for gen, (a, b) in WIN.items():
    income = real.loc[a:b].mean()
    rec = {"gen": gen, "Income": income}
    for k, sh in share.items():
        rec[k] = sh.loc[a:b].mean() / 100 * income
    rec["Basket total"] = sum(rec[k] for k in share)
    rec["Left after the same basket"] = income - rec["Basket total"]
    rows.append(rec)
out = pd.DataFrame(rows).set_index("gen").T.round(0)
out.index.name = "line"
order = ["Income", "Housing", "Health coverage", "Transportation", "Tuition and school fees", "Student loan payments",
         "Childcare", "Basket total", "Left after the same basket"]
out = out.loc[order]
(ROOT / "report" / "analysis").mkdir(parents=True, exist_ok=True)
out.to_csv(ROOT / "report" / "analysis" / "budget_dollars.csv")
print(out.to_string())
