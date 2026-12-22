"""Export the latest pipeline results for the Claude artifact (dashboard).

    /opt/homebrew/anaconda3/bin/python tools/export_artifact.py

Writes report/artifact/series.json (yearly values, 1990 on) and
report/artifact/changes.json (cohort averages over ages 30-39 and the change
for people born 1985 vs 1960 and 1970). Each file is {rows, meta}; meta carries
this script's own text and the pipeline hashes it read, so the numbers trace
back to a run.
"""
import json
import math
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
DERIVED = ROOT / "data" / "derived"
OUT = ROOT / "report" / "artifact"
ROWS = ["B3", "L2", "B4", "B5", "B1", "W1", "W2", "H8", "H3", "R2", "R1", "H1", "H2", "H6", "F2", "F1", "R3", "R4", "R5", "R6", "E1", "E3", "E4", "M1", "M2", "T1", "T3", "C1", "S4", "S5", "S6", "P1", "J1", "L1"]
SHORT = {
    "B4": "The same basket at the 20th income percentile, householders 30-39",
    "B5": "The same basket at the 80th income percentile, householders 30-39",
    "J1": "Workers 30-39 in a family-supporting job",
    "S6": "Families 30-39 with negative net worth",
    "R5": "Median age at first marriage, women",
    "R6": "Mother's mean age at first birth",
    "T3": "Unpaid housework and childcare, couple with a child under 6 (hours/week)",
    "L2": "Share of income left after the young family's basket",
    "H8": "Median house price, in years of householder income",
    "E4": "Student loan payments, households 30-39 that carry debt (estimated)",
    "B3": "A young family's basket: 1990s amounts at today's prices, plus student loan payments",
    "R3": "Couples with a child under 6, both parents working",
    "R4": "Mothers of children under 6 in the labor force",
    "F1": "Day care price relative to pay (same index as F2)",
    "B2": "What families actually spent on the same four items",
    "F2": "Childcare payments, share of family income (modeled from 1990s level)",
    "B1": "An average household's 1990s basket (no childcare), at today's prices",
    "H6": "Housing cost actually paid, householders 30-39",
    "H7": "Housing spending, households 25-44",
    "R1": "Adults 25-34 living with parents",
    "R2": "Householders 30-39 who own",
    "C1": "Credit-card interest rate",
    "W1": "Real full-time weekly earnings",
    "W2": "Real median household income",
    "H1": "Mortgage payment, share of income",
    "H2": "Down payment, months of income",
    "H3": "Rent relative to pay",
    "F1": "Day care price relative to pay",
    "E1": "Sticker tuition relative to pay",
    "E3": "Families 30-39 with education debt",
    "M1": "Worker's family premium, share of pay",
    "M2": "Death rate, ages 25-54 (excluding 2020-22)",
    "T1": "Commute hours per year",
    "S4": "Credit-card delinquency, ages 30-39",
    "S5": "Savings outside retirement and home equity, 30-39",
    "P1": "Out-earned their parents by about 30",
    "L1": "TV price relative to pay",
}
GENS = [(1950, "boomer50"), (1960, "boomer"), (1970, "genx"), (1985, "millennial"), (1995, "genz")]


def latest(step: str) -> Path:
    return DERIVED / step / (DERIVED / step / "LATEST").read_text().strip()


def clean(v):
    return None if v is None or (isinstance(v, float) and math.isnan(v)) else round(float(v), 3)


def main() -> None:
    cfg = {i["id"]: i for i in yaml.safe_load((ROOT / "config" / "indicators.yaml").read_text())["indicators"]}
    ind_dir, card_dir = latest("indicators"), latest("report_card")
    data = pd.read_csv(ind_dir / "indicators.csv")
    cells = pd.read_csv(card_dir / "cells.csv")
    grades = pd.read_csv(card_dir / "grades.csv")
    proj_dir = latest("projection")
    proj = pd.read_csv(proj_dir / "projection.csv")
    meta = [
        {"label": "export_artifact.py", "value": Path(__file__).read_text(), "type": "code", "lang": "python"},
        {"label": "Input", "value": f"pipeline indicators {ind_dir.name}, report_card {card_dir.name}, projection {proj_dir.name}"},
    ]

    series = []
    for rid in ROWS:
        c = cfg[rid]
        for r in data[(data.indicator == rid) & (data.year >= 1990)].itertuples():
            series.append({"id": rid, "label": SHORT[rid], "subject": c["subject"], "unit": c["unit"],
                           "year": int(r.year), "value": clean(r.value)})

    changes = []
    for rid in ROWS:
        c = cfg[rid]
        row = {"id": rid, "label": SHORT[rid], "subject": c["subject"], "unit": c["unit"],
               "higher_is_worse": bool(c["higher_is_worse"]), "role": c.get("role", "context"),
               "note": c.get("note", "")}
        for co in (1960, 1970, 1985):
            x = cells[(cells.id == rid) & (cells.cohort == co) & (cells.window == "full")].iloc[0]
            row[f"avg_{co}"] = clean(x.value) if bool(x.full) else None
        # Generation table: born 1960/1970/1985 over ages 30-39; Gen Z (born 1995)
        # has only age 30 (2025) so far, shown as a partial value, never as an average.
        base = next((co for co in (1960, 1970) if row[f"avg_{co}"] is not None), None)
        row["baseline"] = base
        for co, gen in GENS:
            x = cells[(cells.id == rid) & (cells.cohort == co) & (cells.window == "full")].iloc[0]
            v = clean(x.value)
            if gen == "genz":
                # Gen Z: the A-028 projection; the observed age-30 value (2025) is kept as genz_obs.
                row["genz_obs"] = v
                pr = proj[proj.id == rid]
                v = clean(pr.iloc[0].projected) if len(pr) else None
            row[f"{gen}_value"] = v
            row[f"{gen}_years"] = f"{int(x.covered)} of {int(x.years)}"
            row[f"{gen}_full"] = bool(x.full)
            b = row[f"avg_{base}"] if base else None
            if v is None or b is None or co < base:
                row[f"{gen}_chg"] = None
            else:
                chg = (v - b) / b * 100
                row[f"{gen}_chg"] = round(chg if c["higher_is_worse"] else -chg, 2)
            # plain change in the value itself, for rows that are shown but not graded
            row[f"{gen}_raw"] = None if v is None or b is None or co < base else round((v - b) / b * 100, 2)
        # A-028: flag a projection the observed 2025 value already contradicts
        m, pz, ob = row.get("millennial_value"), row.get("genz_value"), row.get("genz_obs")
        row["genz_contradicted"] = bool(m and pz is not None and ob is not None and (pz - m) * (ob - m) < 0)
        for ref in (1960, 1970):
            g = grades[(grades.id == rid) & (grades.cohort == 1985) & (grades.window == "full") & (grades.reference == ref)]
            row[f"worse_vs_{ref}"] = clean(g.iloc[0].worse_pct) if len(g) else None
        changes.append(row)

    contrib = pd.read_csv(ROOT / "report" / "analysis" / "basket_contributions.csv")
    # Budget weight per row (author, 2026-12-07): the young-family basket's 1990s share of income
    # for the budget item each row belongs to; pay and the baskets are the whole budget.
    w3 = {}
    for r in contrib[contrib.basket == "B3"].itertuples():  # housing parts (A-047) sum to one housing weight
        if r.item != "total":
            k = r.item.split(" (")[0].split(":")[0]
            w3[k] = w3.get(k, 0.0) + float(r.weight_pct_of_income_1990s)
    ITEM = {"H8": "housing", "H1": "housing", "H2": "housing", "H3": "housing", "H6": "housing", "H7": "housing", "R1": "housing", "R2": "housing",
            "T1": "transportation", "F1": "childcare", "F2": "childcare", "R3": "childcare", "R4": "childcare",
            "M1": "health care", "E1": "education", "E3": "education"}
    for row in changes:
        if row["id"] in ("W1", "W2", "B1", "B2", "B3", "L2", "B4", "B5"):
            row["budget_item"], row["budget_weight"] = "whole budget", 100.0
        elif row["id"] in ITEM:
            row["budget_item"] = ITEM[row["id"]]
            row["budget_weight"] = round(w3.get(ITEM[row["id"]], 0.0), 1)
        else:
            row["budget_item"], row["budget_weight"] = None, None
        if row["id"] in ("E3", "E4"):  # student debt: weight = estimated payment share for holders, millennials' 30s
            e4 = cells[(cells.id == "E4") & (cells.cohort == 1985) & (cells.window == "full")]
            row["budget_item"] = "student loan payments"
            row["budget_weight"] = round(float(e4.iloc[0].value), 1) if len(e4) else None
    # amount bought (quantity index, 1990s = 100) for 25-44 households, from basket_decomposition.csv
    dec = pd.read_csv(ROOT / "report" / "analysis" / "basket_decomposition.csv")
    qty = {r.item: r.quantity_idx for r in dec[dec.window.str.startswith("born 1985")].itertuples()}
    QMAP = {"housing: rent (rent CPI)": "housing", "health care": "health_care", "transportation (CPI)": "transportation",
            "education (tuition CPI)": "education"}
    contrib["amount_bought_1985_vs_1990s"] = [qty.get(QMAP.get(i)) if b == "B1" else None
                                              for i, b in zip(contrib["item"], contrib["basket"])]
    contrib = [{k: (None if isinstance(v, float) and math.isnan(v) else v) for k, v in r.items()}
               for r in contrib.to_dict("records")]
    contrib.sort(key=lambda r: 0 if r.get("basket") == "B3" else 1)  # young-family basket first
    # Category letters per generation (author, 2026-12-07): each graded row is graded per generation against
    # the average of that row's observed generations (born 1960, 1970, 1985; the Gen Z projection is
    # excluded from the average), with A-007 thresholds; the category letter is the mean of its rows'
    # letters (A-008), so every category counts once whatever its row count and every generation gets a letter.
    import sys
    sys.path.insert(0, str(ROOT))
    from pipeline.metrics import grade as letter, subject_grade
    reg = {a["id"]: a for a in yaml.safe_load((ROOT / "assumptions" / "register.yaml").read_text())["assumptions"]}
    thresholds = reg["A-007"]["parameter"]

    def gen_value(r, gen):
        v = r.get(f"{gen}_value")
        return v if v is not None and (gen == "genz" or r.get(f"{gen}_full")) else None

    cats = []
    for subj in dict.fromkeys(r["subject"] for r in changes):
        roles = ("condition", "outcome")
        rows = [r for r in changes if r["subject"] == subj and r["role"] in roles and r["id"] not in ("B1",)]
        for r in rows:
            obs = [gen_value(r, g) for _, g in GENS if g != "genz"]  # measured generations, incl. born 1950
            obs = [v for v in obs if v is not None]
            r["row_mean"] = sum(obs) / len(obs) if len(obs) >= 2 else None
        for co, gen in GENS:
            letters = []
            for r in rows:
                v, m = gen_value(r, gen), r["row_mean"]
                if v is not None and m:
                    letters.append(letter((v - m) / m * 100, r["higher_is_worse"], thresholds))
            cats.append({"subject": subj, "gen": gen, "letter": subject_grade(letters) if rows else None,
                         "n_rows": len(letters)})
        for r in rows:
            r.pop("row_mean", None)
    # Young family's budget in 2025 dollars (tools/analysis/budget_dollars.py), one row per line
    bd = pd.read_csv(ROOT / "report" / "analysis" / "budget_dollars.csv")
    GOOD_UP = {"Income", "Left after the same basket"}
    budget = [{"line": r.line, "good_when_higher": r.line in GOOD_UP, "boomer50": r.boomer50, "boomer": r.boomer,
               "genx": r.genx, "millennial": r.millennial} for r in bd.itertuples()]
    # Dollar equivalents (tools/analysis/dollar_equivalents.py, A-043) for one color scale across the table
    de = pd.read_csv(ROOT / "report" / "analysis" / "dollar_equivalents.csv")
    for row in changes:
        sub = de[de.id == row["id"]]
        for co, gen in GENS:
            x = sub[sub.gen == gen]
            row[f"{gen}_usd"] = None if x.empty or pd.isna(x.usd.iloc[0]) else float(x.usd.iloc[0])
        row["usd_basis"] = None if sub.empty else sub.basis.iloc[0]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "budget.json").write_text(json.dumps({"rows": budget, "meta": meta}, indent=0))
    (OUT / "categories.json").write_text(json.dumps({"rows": cats, "meta": meta}, indent=0))
    (OUT / "contributions.json").write_text(json.dumps({"rows": contrib, "meta": meta}, indent=0))
    (OUT / "series.json").write_text(json.dumps({"rows": series, "meta": meta}, indent=0))
    (OUT / "changes.json").write_text(json.dumps({"rows": changes, "meta": meta}, indent=0))
    print(f"series {len(series)} rows, changes {len(changes)} rows -> {OUT.relative_to(ROOT)}")
    for r in changes:
        print(r["id"], r["avg_1970"], r["avg_1985"], r["worse_vs_1970"])


if __name__ == "__main__":
    main()
