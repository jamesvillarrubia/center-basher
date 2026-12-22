#!/usr/bin/env python3
"""R-29: income spread, pay by education, and credential creep, CPS ASEC 1980-2025 via IPUMS.

Reads data/raw/research/R-29/cps_asec_r29.csv.gz and writes three tables to research/findings/:

  R-29_income_spread.csv   household income at the 20th, 50th and 80th percentiles, householders 30-39,
                           2025 dollars, per income year (thread 12: does the squeeze differ by income?)
  R-29_pay_by_education.csv median wage of full-year full-time workers 25-34 by education, 2025 dollars
                           (thread 9)
  R-29_credentials.csv      (a) share of bachelor's holders 25-34 working in occupations where under half of
                           workers 25-64 held a bachelor's in 1980-1989 ("non-degree occupations"), and
                           (b) bachelor's share inside a fixed 1980s occupation mix (thread 8)

Run:  /opt/homebrew/anaconda3/bin/python tools/research/r29_spread_and_credentials.py

Income year = ASEC year - 1. Dollars go to 2025 with the Census H-10 real/nominal ratio (see r28).
For the 2014 ASEC (income year 2013) only the traditional-questionnaire file (HFLAG != 1) is used.
EDUC: 110+ bachelor's or more; 80-109 some college or associate; under 80 high school or less.
"""
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "research"))
from r28_good_jobs import deflator, wmedian  # noqa: E402

RAW = os.path.join(ROOT, "data", "raw", "research", "R-29", "cps_asec_r29.csv.gz")
FIND = os.path.join(ROOT, "research", "findings")


def wquant(v, w, q):
    o = np.argsort(v)
    v, w = v[o], w[o]
    c = np.cumsum(w)
    return float(v[np.searchsorted(c, q * c[-1])])


def main():
    cols = ["YEAR", "ASECWT", "HFLAG", "AGE", "RELATE", "HHINCOME", "INCWAGE", "EDUC", "OCC1990", "WKSWORK1",
            "UHRSWORKLY", "CLASSWLY"]
    df = pd.read_csv(RAW, usecols=lambda c: c in cols)
    df = df[(df.ASECWT > 0) & ~((df.YEAR == 2014) & (df.HFLAG == 1))].copy()
    df["inc_year"] = df.YEAR - 1
    dfl = deflator()
    df = df[df.inc_year.isin(dfl)]
    df["f"] = df.inc_year.map(dfl)
    df["ed"] = np.select([df.EDUC >= 110, df.EDUC >= 80], ["bachelors_plus", "some_college"], "hs_or_less")
    df["ba"] = df.EDUC >= 110

    # 12. Household income spread, householders 30-39
    hh = df[(df.RELATE == 101) & df.AGE.between(30, 39) & (df.HHINCOME < 99999998)]
    spread = []
    for y, g in hh.groupby("inc_year"):
        v, w = (g.HHINCOME * g.f).to_numpy(), g.ASECWT.to_numpy()
        spread.append({"inc_year": int(y), **{f"p{q}": round(wquant(v, w, q / 100)) for q in (20, 50, 80)}})
    pd.DataFrame(spread).to_csv(os.path.join(FIND, "R-29_income_spread.csv"), index=False)

    # 9. Pay by education, full-year full-time wage and salary workers 25-34
    wk = df[df.AGE.between(25, 34) & df.CLASSWLY.between(20, 28) & (df.INCWAGE > 0) & (df.INCWAGE < 99999998)
            & (df.WKSWORK1 >= 50) & df.UHRSWORKLY.between(35, 168)]
    pay = []
    for (y, e), g in wk.groupby(["inc_year", "ed"]):
        pay.append({"inc_year": int(y), "education": e, "median_wage": round(wmedian((g.INCWAGE * g.f).to_numpy(), g.ASECWT.to_numpy())),
                    "share_of_workers": None})
    pay = pd.DataFrame(pay)
    tot = wk.groupby("inc_year").ASECWT.sum()
    sh = wk.groupby(["inc_year", "ed"]).ASECWT.sum() / tot
    pay["share_of_workers"] = [round(float(sh.loc[(y, e)]), 4) for y, e in zip(pay.inc_year, pay.education)]
    pay.to_csv(os.path.join(FIND, "R-29_pay_by_education.csv"), index=False)

    # 8. Credentials. Occupation BA share in 1980-89 among workers 25-64 (OCC1990 is a harmonised scheme).
    emp = df[df.AGE.between(25, 64) & (df.OCC1990 > 0) & (df.OCC1990 < 991) & (df.INCWAGE > 0) & (df.INCWAGE < 99999998)]
    base = emp[emp.inc_year.between(1980, 1989)]
    occ_ba = (base.ASECWT * base.ba).groupby(base.OCC1990).sum() / base.groupby("OCC1990").ASECWT.sum()
    occ_mix = base.groupby("OCC1990").ASECWT.sum() / base.ASECWT.sum()
    nondeg = set(occ_ba[occ_ba < 0.5].index)
    cred = []
    for y, g in emp.groupby("inc_year"):
        young_ba = g[g.AGE.between(25, 34) & g.ba & g.OCC1990.isin(occ_ba.index)]
        in_nondeg = (young_ba.ASECWT * young_ba.OCC1990.isin(nondeg)).sum() / young_ba.ASECWT.sum()
        g_ba = (g.ASECWT * g.ba).groupby(g.OCC1990).sum() / g.groupby("OCC1990").ASECWT.sum()
        fixed_mix = float((g_ba.reindex(occ_mix.index).fillna(0) * occ_mix).sum())
        cred.append({"inc_year": int(y), "ba_25_34_in_nondegree_occ": round(float(in_nondeg), 4),
                     "ba_share_fixed_1980s_occ_mix": round(fixed_mix, 4)})
    pd.DataFrame(cred).to_csv(os.path.join(FIND, "R-29_credentials.csv"), index=False)
    print("non-degree occupations (1980s BA share under 50%):", len(nondeg), "of", len(occ_ba))
    for f in ("R-29_income_spread.csv", "R-29_pay_by_education.csv", "R-29_credentials.csv"):
        print("wrote", f)


if __name__ == "__main__":
    sys.exit(main())
