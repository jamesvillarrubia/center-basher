#!/usr/bin/env python
"""R-21: credit conditions and credit access for young adults.

Run: /opt/homebrew/anaconda3/bin/python tools/research/r21_credit.py
(Optionally with -I.) Reads only saved files; writes research/findings/R-21_table.csv.

Inputs (all under data/raw/research/):
  R-21/TERMCBCCALLNS.csv, R-21/TERMCBCCINTNS.csv   FRED copies of Fed G.19
  R-21/frbny-sce-credit-access-data.xlsx           NY Fed SCE Credit Access Survey
  R-09/shed_<year>.zip                             SHED public microdata, 2013-2025

Output columns: year, period, measure, age_band, value, unit, universe, source

SHED measures are weighted shares using the `weight` column. Applicant universe
is respondents with a non-missing A1a (turned down) answer, the same set that
answered "yes" to the 12-month credit application question (A0 from 2014; the
equivalent S12/S13B screener in 2013). "Refused" answers are dropped.
"""
import re
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
R21 = ROOT / "data/raw/research/R-21"
R09 = ROOT / "data/raw/research/R-09"
OUT = ROOT / "research/findings/R-21_table.csv"

rows = []


def add(year, period, measure, band, value, unit, universe, source):
    if value is None or pd.isna(value):
        return
    rows.append(dict(year=int(year), period=period, measure=measure, age_band=band,
                     value=round(float(value), 4), unit=unit, universe=universe, source=source))


# ---- 1. Fed G.19 (via FRED), annual average of the quarterly observations ----
for sid, name in [("TERMCBCCALLNS", "g19_card_rate_all_accounts"),
                  ("TERMCBCCINTNS", "g19_card_rate_accounts_assessed_interest")]:
    d = pd.read_csv(R21 / f"{sid}.csv")
    d.columns = ["date", "v"]
    d["v"] = pd.to_numeric(d["v"], errors="coerce")
    d = d.dropna()
    d["year"] = d["date"].str[:4].astype(int)
    g = d.groupby("year")["v"].agg(["mean", "count"])
    for y, r in g.iterrows():
        add(y, f"avg of {int(r['count'])} quarterly obs", name, "all", r["mean"],
            "percent APR", "commercial bank credit card plans",
            f"FRED {sid} (Fed G.19), not seasonally adjusted")

# ---- 2. NY Fed SCE Credit Access Survey ----
sce = R21 / "frbny-sce-credit-access-data.xlsx"
demo = pd.read_excel(sce, sheet_name="demographics", header=1)
over = pd.read_excel(sce, sheet_name="overall", header=1)
age_map = {"less_eq_40": "40 and under", "between_40_59": "40-59", "over_60": "60+"}
a = demo[demo["group"] == "age"].copy()
a["band"] = a["category"].map(age_map)
o = over[over["group"] == "all"].copy()
o["band"] = "all"
for df in (a, o):
    for _, r in df.iterrows():
        p = str(int(r["date"]))
        y = int(p[:4])
        src = "NY Fed SCE Credit Access Survey, frbny-sce-credit-access-data.xlsx"
        add(y, p, "sce_rejection_rate_per_applicant", r["band"],
            r["Rejectedfromoneormoresourcesofcredit_givenapplied"], "percent",
            "applied for any credit, past 12 months", src)
        add(y, p, "sce_discouraged_rate", r["band"], r["Discouraged"], "percent",
            "all respondents", src)
        add(y, p, "sce_applied_and_rejected", r["band"], r["Applied_Rejected"], "percent",
            "all respondents", src)
        add(y, p, "sce_applied_any_credit", r["band"],
            r["Appliedforoneormoretypesofcredit"], "percent", "all respondents", src)

# ---- 3. SHED public microdata ----
def band4(s):
    s = str(s)
    for k, v in [("18", "18-29"), ("30", "30-44"), ("45", "45-59"), ("60", "60+")]:
        if s.startswith(k):
            return v
    return None


def yes_no(s):
    s = s.astype(str).str.strip().str.lower()
    return s.map({"yes": 1.0, "no": 0.0})  # Refused / nan -> NaN


def wmean(x, w):
    m = x.notna() & w.notna()
    return (x[m] * w[m]).sum() / w[m].sum() if w[m].sum() > 0 else float("nan")


for y in range(2013, 2026):
    z = zipfile.ZipFile(R09 / f"shed_{y}.zip")
    d = pd.read_csv(z.open(z.namelist()[0]), encoding="latin1", low_memory=False)
    d.columns = [c.strip() for c in d.columns]
    col = {c.lower(): c for c in d.columns}

    def get(*names):
        for n in names:
            if n.lower() in col:
                return d[col[n.lower()]]
        return None

    w = pd.to_numeric(get("weight"), errors="coerce")
    band = get("ppagect4").map(band4)
    age = pd.to_numeric(get("ppage"), errors="coerce")
    den = yes_no(get("A1a", "A1_a"))
    less = yes_no(get("A1b", "A1_b"))
    putoff = yes_no(get("A1c", "A1_c"))
    appl = den.notna() | less.notna()  # asked the follow-ups => applied
    either = ((den == 1) | (less == 1)).astype(float).where(den.notna() & less.notna())
    src = f"SHED {y} public microdata (shed_{y}.zip), weight"
    groups = {"all": pd.Series(True, index=d.index)}
    for b in ["18-29", "30-44", "45-59", "60+"]:
        groups[b] = band == b
    groups["30-39"] = (age >= 30) & (age <= 39)
    for g, mask in groups.items():
        m = mask & appl
        add(y, "annual", "shed_denied_share_of_applicants", g, 100 * wmean(den[m], w[m]),
            "percent", "applied for credit, past 12 months", src)
        add(y, "annual", "shed_approved_for_less_share_of_applicants", g,
            100 * wmean(less[m], w[m]), "percent", "applied for credit, past 12 months", src)
        add(y, "annual", "shed_denied_or_approved_for_less_share_of_applicants", g,
            100 * wmean(either[m], w[m]), "percent", "applied for credit, past 12 months", src)
        add(y, "annual", "shed_put_off_applying_share_of_applicants", g,
            100 * wmean(putoff[m], w[m]), "percent", "applied for credit, past 12 months", src)
        # share of all adults in the group who applied (weighted)
        ap = appl.astype(float)
        add(y, "annual", "shed_applied_share_of_adults", g, 100 * wmean(ap[mask], w[mask]),
            "percent", "all adults in age band", src)
        add(y, "annual", "shed_denied_share_of_adults", g,
            100 * wmean((den == 1).astype(float)[mask], w[mask]), "percent",
            "all adults in age band (non-applicants count as not denied)", src)
        add(y, "annual", "shed_n_applicants_unweighted", g, int((m).sum()), "count",
            "applied for credit, past 12 months", src)

out = pd.DataFrame(rows).sort_values(["measure", "age_band", "year", "period"])
OUT.parent.mkdir(parents=True, exist_ok=True)
out.to_csv(OUT, index=False)
print(f"wrote {OUT} rows={len(out)}")
