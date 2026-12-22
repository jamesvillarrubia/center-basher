#!/usr/bin/env python3
"""R-28: share of workers aged 30-39 in a family-supporting job (A-048), CPS ASEC 1980-2025 via IPUMS.

Reads data/raw/research/R-28/cps_asec_1980_2025.csv.gz (IPUMS CPS extract: YEAR, ASECWT, AGE, INCWAGE,
WKSWORK1, UHRSWORKLY, CLASSWLY, INCLUGH, PENSION, GRPCOVLY, GRPOWNLY) and writes
research/findings/R-28_table.csv, one row per income year (ASEC year minus 1) and measure.

Run:  /opt/homebrew/anaconda3/bin/python tools/research/r28_good_jobs.py

Universe: people 30-39 who worked for wages or salary last year (CLASSWLY 20-28) with positive wage income.
A job is family-supporting when it is full-year (50+ weeks), full-time (35+ usual hours), pays at least the
line in 2025 dollars, includes the employer's group health plan, and includes a retirement plan at work
(pipeline.metrics.family_supporting_job). Wages go to 2025 dollars with the Census H-10 ratio of real to
nominal householder income for the same year, the deflator the report uses for income.

Two lines (A-048): the 1990s middle wage (weighted median wage of full-year full-time workers 30-39,
income years 1990-1999) and a flat 50,000 dollars for sensitivity.
"""
import csv
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)
from pipeline.metrics import family_supporting_job  # noqa: E402,F401  (rule documented there; vectorised below)

RAW = os.path.join(ROOT, "data", "raw", "research", "R-29", "cps_asec_r29.csv.gz")  # R-29 extract carries HFLAG for the 2014 split
OUT = os.path.join(ROOT, "research", "findings", "R-28_table.csv")


def deflator():
    nom = {int(r["date"][:4]): float(r["value"]) for r in csv.DictReader(open(os.path.join(ROOT, "data/raw/tbl_hh_income_25_44.csv")))}
    real = {int(r["date"][:4]): float(r["value"]) for r in csv.DictReader(open(os.path.join(ROOT, "data/raw/tbl_hh_income_25_44_real.csv")))}
    return {y: real[y] / nom[y] for y in nom if y in real}


def wmedian(v, w):
    o = np.argsort(v)
    v, w = v[o], w[o]
    c = np.cumsum(w)
    return float(v[np.searchsorted(c, c[-1] / 2)])


def main():
    cols = ["YEAR", "ASECWT", "HFLAG", "AGE", "INCWAGE", "WKSWORK1", "UHRSWORKLY", "CLASSWLY", "INCLUGH", "PENSION", "GRPOWNLY"]
    df = pd.read_csv(RAW, usecols=lambda c: c in cols)
    df = df[(df.AGE.between(30, 39)) & (df.CLASSWLY.between(20, 28)) & (df.INCWAGE > 0) & (df.INCWAGE < 99999998)
            & (df.ASECWT > 0)].copy()
    df["inc_year"] = df.YEAR - 1
    dfl = deflator()
    df = df[df.inc_year.isin(dfl)]
    df["wage25"] = df.INCWAGE * df.inc_year.map(dfl)
    df["ftfy"] = (df.WKSWORK1 >= 50) & (df.UHRSWORKLY.between(35, 168))
    # Benefit flags; codes checked against the extract's DDI in the R-28 notes
    # Own employer's group health plan: INCLUGH (1979-2017 income years; 1987 redesign leaves NIU for people
    # with no group coverage, read as no), GRPOWNLY from 2018 (identical to INCLUGH where both exist, 1995-2017).
    df["health"] = np.where(df.inc_year <= 2017, df.INCLUGH == 2, df.GRPOWNLY == 2)
    df["retire"] = df.PENSION == 3
    # 2014 ASEC (income year 2013) ran the old and redesigned questionnaires side by side (HFLAG); the redesign
    # lowers reported retirement-plan inclusion. Later years are scaled by the old/new ratio measured in 2013.
    df["redesign"] = (df.inc_year > 2013) | ((df.inc_year == 2013) & (df.HFLAG == 1))
    base = df[df.ftfy & df.inc_year.between(1990, 1999)]
    lines = {"line_1990s_median": wmedian(base.wage25.to_numpy(), base.ASECWT.to_numpy()), "line_50k": 50000.0}
    def shares(g):
        w = g.ASECWT
        rec = {"share_ftfy": (w * g.ftfy).sum() / w.sum(), "share_employer_health": (w * g.health).sum() / w.sum(),
               "share_retirement_plan": (w * g.retire).sum() / w.sum()}
        for name, line in lines.items():
            rec[f"share_ftfy_over_{name}"] = (w * (g.ftfy & (g.wage25 >= line))).sum() / w.sum()
            rec[f"share_good_{name}"] = (w * (g.ftfy & (g.wage25 >= line) & g.health & g.retire)).sum() / w.sum()
        return rec

    split = df[df.inc_year == 2013]
    old_q, new_q = shares(split[~split.redesign]), shares(split[split.redesign])
    adj = {k: old_q[k] / new_q[k] for k in old_q if k in ("share_retirement_plan",) or k.startswith("share_good_")}
    print("2014 ASEC split, old/new questionnaire ratios:", {k: round(v, 3) for k, v in adj.items()})
    rows = []
    for y, g in df.groupby("inc_year"):
        if y == 2013:
            g = g[~g.redesign]
        rec = {"inc_year": int(y), "n": int(len(g)), **shares(g)}
        if y > 2013:
            for k, a in adj.items():
                rec[k + "_raw"] = rec[k]
                rec[k] = rec[k] * a
        rows.append(rec)
    out = pd.DataFrame(rows)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.to_csv(OUT, index=False, float_format="%.5f")
    print("lines (2025 dollars):", {k: round(v) for k, v in lines.items()})
    print(out.round(3).to_string(index=False))


if __name__ == "__main__":
    sys.exit(main())
