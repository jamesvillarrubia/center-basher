"""Dollar equivalent of each row, per year, 2025 dollars (author, 2026-12-07; A-043).

    /opt/homebrew/anaconda3/bin/python tools/analysis/dollar_equivalents.py

Used to color the generation table on one scale: a cell's color is its dollar distance from the
row's cross-generation average. Original figures stay on the card; these are context.

Conversions (per household per year unless noted):
  budget lines            report/analysis/budget_dollars.csv (B3 basket lines, total, left over)
  W2 / W1 / B1 / H1 / H6  value or share x median income of householders 25-44 (Census H-10, 2025 $)
  stocks (H8, H2, R2, S5) annual payment over 30 years at a fixed 6% (rate cycle held out)
  M2 deaths               rate per 100,000 x DOT value of a statistical life ($14.2M, 2025), per person
  T1 commute              hours x DOT value of local travel time (50% of hourly median household income), per worker
  C1 card interest        rate x per-person card balance, ages 30-39, 2004-2017 average in 2025 $
Gen Z uses the projected row value and millennials' income where a conversion needs income;
rows built from the budget have no Gen Z dollar value.
Writes report/analysis/dollar_equivalents.csv (id, gen, usd, basis).
"""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from pipeline.metrics import monthly_payment  # noqa: E402

D = ROOT / "data" / "derived"
L = lambda s: D / s / (D / s / "LATEST").read_text().strip()
w = pd.read_csv(L("annual") / "annual.csv").pivot(index="year", columns="series", values="value")
cells = pd.read_csv(L("report_card") / "cells.csv")
cells = cells[(cells.window == "full") & cells.full]
proj = pd.read_csv(L("projection") / "projection.csv").set_index("id")["projected"]
bud = pd.read_csv(ROOT / "report" / "analysis" / "budget_dollars.csv").set_index("line")
r26 = pd.read_csv(ROOT / "research" / "findings" / "R-26_table.csv")

GEN = {"boomer50": 1950, "boomer": 1960, "genx": 1970, "millennial": 1985, "genz": 1995}
WIN = {"boomer50": (1980, 1989), "boomer": (1990, 1999), "genx": (2000, 2009), "millennial": (2015, 2024)}
VSL = float(r26[(r26.measure == "dot_vsl") & (r26.year == 2025)].value.iloc[0]) * 1e6
cpi = w["CPIAUCSL"]
# 2025 has a missing month (shutdown), so the annual step drops it; use the published 2025 months
_raw = pd.read_csv(ROOT / "data" / "raw" / "fred_CPIAUCSL.csv", parse_dates=["date"])
cpi25 = float(_raw[_raw.date.dt.year == 2025].value.mean())
VOT = 0.5 * float(w["MEHOINUSA672N"].loc[2025]) / 2080              # DOT: 50% of hourly median household income
bal = r26[(r26.measure == "nyfed_cc_balance_per_capita") & (r26.age_band == "30-39")].set_index("year").value
BAL = float((bal * cpi25 / cpi.reindex(bal.index.astype(int))).mean())            # 2004-2017 average, 2025 $
eq = r26[(r26.measure == "scf_home_equity_median_owners")].value.mean()  # median equity among 30-39 owners, all surveys
ANN = monthly_payment(1.0, 0.06, 30) * 12
_r27 = pd.read_csv(ROOT / "research" / "findings" / "R-27_table.csv")
_wcc = _r27[_r27.measure == "oews_median_hourly_wage_childcare_workers_39-9011"].set_index("year").value
WAGE_CC = float(_wcc.loc[2024]) * cpi25 / float(cpi.loc[2024])   # 2024 median, in 2025 dollars                              # annual payment per dollar of stock
inc = {g: float(w["hh_income_25_44_real"].loc[a:b].mean()) for g, (a, b) in WIN.items()}
# Gen Z income: millennials' householder income grown by the projected change in real household income (W2)
inc["genz"] = inc["millennial"] * float(proj["W2"]) / float(
    cells[(cells.id == "W2") & (cells.cohort == 1985)].value.iloc[0])

BUDGET = {"H3": "Housing", "F2": "Childcare", "F1": "Childcare",
          "M1": "Health coverage", "E1": "Tuition and school fees", "E4": "Student loan payments", "E3": "Student loan payments"}


p20_m = float(w["hh_30_39_p20"].loc[2015:2024].mean())
p80_m = float(w["hh_30_39_p80"].loc[2015:2024].mean())


def val(rid, gen):
    if gen == "genz":
        return float(proj[rid]) if rid in proj.index and pd.notna(proj[rid]) else None
    x = cells[(cells.id == rid) & (cells.cohort == GEN[gen])]
    return float(x.value.iloc[0]) if len(x) else None


CONV = {
    "W2": (lambda v, g: v, "2025 dollars"),
    "W1": (lambda v, g: v * 52 * cpi25 / 100, "weekly earnings x 52, 1982-84 dollars to 2025"),
    # A-046: whole-budget shares valued at one income (millennials'), so income growth does not hide cost growth
    "B3": (lambda v, g: v / 100 * inc["millennial"], "share x millennials' householder income"),
    "L2": (lambda v, g: v / 100 * inc["millennial"], "share x millennials' householder income"),
    "B1": (lambda v, g: v / 100 * inc["millennial"], "share x millennials' householder income"),
    "B4": (lambda v, g: v / 100 * p20_m, "share x millennials' 20th-percentile household income, 30-39 (A-049)"),
    "B5": (lambda v, g: v / 100 * p80_m, "share x millennials' 80th-percentile household income, 30-39 (A-049)"),
    "H1": (lambda v, g: v / 100 * inc[g], "share x householder income"),
    "H6": (lambda v, g: v / 100 * inc[g], "share x householder income"),
    "H8": (lambda v, g: v * inc[g] * ANN, "price, as an annual payment over 30 years at 6%"),
    "H2": (lambda v, g: v / 12 * inc[g] * ANN, "down payment, as an annual payment over 30 years at 6%"),
    "R2": (lambda v, g: v / 100 * eq * ANN, "ownership x median owner equity, as an annual payment over 30 years at 6%"),
    "S5": (lambda v, g: v * ANN, "savings, as an annual payment over 30 years at 6%"),
    "M2": (lambda v, g: v / 1e5 * VSL, "death rate x DOT value of a statistical life, per person"),
    "T1": (lambda v, g: v * VOT, "commute hours x DOT value of travel time, per worker"),
    "T3": (lambda v, g: v * 52 * WAGE_CC, "hours x 52 x median childcare-worker wage (2024, in 2025 $)"),
    "C1": (lambda v, g: v / 100 * BAL, "rate x per-person card balance 30-39 (2004-17 average)"),
}
rows = []
for rid in set(BUDGET) | set(CONV):
    for gen in GEN:
        if rid in BUDGET:
            usd = float(bud.loc[BUDGET[rid], gen]) if gen in bud.columns else None
            basis = f"budget line: {BUDGET[rid]}"
        else:
            v = val(rid, gen)
            f, basis = CONV[rid]
            usd = f(v, gen) if v is not None else None
        rows.append({"id": rid, "gen": gen, "usd": None if usd is None else round(usd, 0), "basis": basis})
out = pd.DataFrame(rows).sort_values(["id", "gen"])
(ROOT / "report" / "analysis").mkdir(parents=True, exist_ok=True)
out.to_csv(ROOT / "report" / "analysis" / "dollar_equivalents.csv", index=False)
params = {"vsl": VSL, "value_of_time_per_hour": round(VOT, 2), "card_balance_2025usd": round(BAL, 0),
          "median_owner_equity_2025usd": round(eq, 0), "annuity_factor": round(ANN, 5)}
print(json.dumps(params))
print(out.pivot(index="id", columns="gen", values="usd")[["boomer50", "boomer", "genx", "millennial", "genz"]].to_string())
