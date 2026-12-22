#!/usr/bin/env python3
"""R-33: gather the R-28, R-29 and R-31 findings the report card reads into one long table.

    /opt/homebrew/anaconda3/bin/python tools/research/r33_card_inputs.py

Writes research/findings/R-33_table.csv (year, measure, value). CPS rows use the income year;
SCF rows use the survey year; marriage and birth ages use the calendar year.
"""
import os

import pandas as pd

F = os.path.join(os.path.dirname(__file__), "..", "..", "research", "findings")
rows = []
g = pd.read_csv(os.path.join(F, "R-28_table.csv"))
for col in ("share_good_line_1990s_median", "share_good_line_50k", "share_employer_health", "share_retirement_plan"):
    rows += [{"year": int(y), "measure": col, "value": round(v * 100, 3)} for y, v in zip(g.inc_year, g[col])]
s = pd.read_csv(os.path.join(F, "R-29_income_spread.csv"))
for col in ("p20", "p50", "p80"):
    rows += [{"year": int(y), "measure": f"hh_30_39_{col}", "value": float(v)} for y, v in zip(s.inc_year, s[col])]
for name, measure in (("R-31_scf_negative_networth_age30_39.csv", "scf_negative_networth_30_39"),
                      ("R-31_median_age_first_marriage_women.csv", "first_marriage_age_women"),
                      ("R-31_median_age_first_marriage_men.csv", "first_marriage_age_men"),
                      ("R-31_mean_age_mother_first_birth.csv", "first_birth_age_mother")):
    t = pd.read_csv(os.path.join(F, name))
    t = t.groupby("year", as_index=False).value.last()  # MS-2 repeats 2011 and 2021; the later row is the revised one
    rows += [{"year": int(y), "measure": measure, "value": float(v)} for y, v in zip(t.year, t.value)]
pd.DataFrame(rows).to_csv(os.path.join(F, "R-33_table.csv"), index=False)
print("rows", len(rows))
