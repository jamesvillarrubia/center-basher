"""Which items move each fixed basket (B1, B3)? Contribution of each item, in points of income.

    /opt/homebrew/anaconda3/bin/python tools/analysis/basket_contributions.py

Reads each basket's components from config/indicators.yaml, so it stays in step
with the pipeline. basket = sum over items of weight_k * r_k, with weight_k the
1990-1999 share of income and r_k = item price / householder income, both
relative to 1990-1999. An item's contribution between two cohorts' 30s is
weight_k * (r_k,later - r_k,earlier). Writes report/analysis/basket_contributions.csv.
"""
from pathlib import Path

import pandas as pd
import yaml

import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from pipeline.metrics import linked_index  # noqa: E402

D = ROOT / "data" / "derived"
w = pd.read_csv(D / "annual" / (D / "annual" / "LATEST").read_text().strip() / "annual.csv").pivot(
    index="year", columns="series", values="value")
cfg = {i["id"]: i for i in yaml.safe_load((ROOT / "config" / "indicators.yaml").read_text())["indicators"]}
WIN = {"1960": (1990, 1999), "1970": (2000, 2009), "1985": (2015, 2024)}
LABEL = {"housing_rent": "housing: rent (rent CPI)", "housing_utilities": "housing: utilities (CPI)",
         "housing_goods": "housing: furnishings and operations (CPI)", "health": "health care", "transport": "transportation (CPI)",
         "education": "education (tuition CPI)", "childcare": "childcare (day care CPI)"}


def price(spec):
    if isinstance(spec, str):
        return w[spec]
    e, l_ = (w[x].dropna().to_dict() for x in spec["link"])
    return pd.Series(linked_index(e, l_, spec["at"]), dtype=float).reindex(w.index)


rows = []
for bid in ("B1", "B3"):
    f = cfg[bid]["formula"]
    b0, b1 = f["base_years"]
    inc = w[f["income"]] / w[f["income"]].loc[b0:b1].mean()
    part = []
    for k, (ws, ps) in f["components"].items():
        wt = w[ws].loc[b0:b1].dropna().mean()
        p = price(ps)
        r = (p / p.loc[b0:b1].dropna().mean()) / inc
        rr = {c: r.loc[a:b].mean() for c, (a, b) in WIN.items()}
        part.append({"basket": bid, "item": LABEL.get(k, k), "weight_pct_of_income_1990s": round(wt, 1),
                     "price_vs_income_1985": round(rr["1985"], 3),
                     "points_1960_to_1985": round(wt * (rr["1985"] - rr["1960"]), 2),
                     "points_1970_to_1985": round(wt * (rr["1985"] - rr["1970"]), 2)})
    if "plus_loan" in f:  # A-040: student-loan payments at each year's borrowing (not a fixed quantity)
        from pipeline.metrics import loan_burden
        pl = f["plus_loan"]
        terms = next(a for a in yaml.safe_load((ROOT / "assumptions" / "register.yaml").read_text())["assumptions"]
                     if a["id"] == pl["terms"])["parameter"]
        obs = {y: loan_burden(float(w[pl["balance"]][y]), float(w[pl["income"]][y]), terms["rate"], terms["years"],
                              share_pct=float(w[pl["share"]][y]))
               for y in w.index if all(pd.notna(w[pl[k]].get(y)) for k in ("balance", "income", "share"))}
        plus = pd.Series(obs).reindex(range(min(obs), max(obs) + 1)).interpolate()
        pm = {c: plus.loc[a:b].mean() for c, (a, b) in WIN.items()}
        part.append({"basket": bid, "item": "student loan payments (each year's borrowing)",
                     "weight_pct_of_income_1990s": round(pm["1960"], 1), "price_vs_income_1985": None,
                     "points_1960_to_1985": round(pm["1985"] - pm["1960"], 2),
                     "points_1970_to_1985": round(pm["1985"] - pm["1970"], 2)})
    part.append({"basket": bid, "item": "total", "weight_pct_of_income_1990s": round(sum(x["weight_pct_of_income_1990s"] for x in part), 1),
                 "price_vs_income_1985": None,
                 "points_1960_to_1985": round(sum(x["points_1960_to_1985"] for x in part), 2),
                 "points_1970_to_1985": round(sum(x["points_1970_to_1985"] for x in part), 2)})
    rows += part
out = pd.DataFrame(rows)
(ROOT / "report" / "analysis").mkdir(parents=True, exist_ok=True)
out.to_csv(ROOT / "report" / "analysis" / "basket_contributions.csv", index=False)
print(out.to_string(index=False))
