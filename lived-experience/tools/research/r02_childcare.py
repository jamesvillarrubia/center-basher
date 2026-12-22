#!/usr/bin/env python
"""R-02 childcare price levels.

Reads files already in data/raw/research/R-02/ (downloads are skipped when
present; Census files are fetched with curl when missing, the DOL files must be
saved by hand because dol.gov blocks bare curl, see research/findings/R-02.md)
and writes research/findings/R-02_table.csv with columns
year, measure, value, unit, source.

Run: /opt/homebrew/anaconda3/bin/python tools/research/r02_childcare.py
"""
import csv
import hashlib
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw/research/R-02"
OUT = ROOT / "research/findings/R-02_table.csv"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 "
      "(KHTML, like Gecko) Version/17.0 Safari/605.1.15")
CENSUS = "https://www2.census.gov/topics/childcare/sipp/"
CENSUS_FILES = [
    "historical_table_childcare_costs_1985-2011.csv",
    "historical_table_childcare_costs_1985-2010.csv",
    "historical_table_childcare_costs_1985-2005.csv",
]
CENSUS_P70 = "https://www2.census.gov/library/publications/2013/demo/p70-135.pdf"
SIPP_SRC = "Census SIPP historical_table_childcare_costs_1985-2011.csv, Table C2"
NDCP_SRC = "DOL Women's Bureau NDCP2022.xlsx (county-level), computed by r02_childcare.py"


def fetch(url, dest):
    if dest.exists() and dest.stat().st_size > 0:
        return
    RAW.mkdir(parents=True, exist_ok=True)
    subprocess.run(["/usr/bin/curl", "-sL", "-A", UA, "-o", str(dest), url], check=True)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def num(s):
    s = str(s).replace(",", "").strip()
    try:
        return float(s)
    except ValueError:
        return None


def parse_sipp(path):
    """Return {(survey_label, year, group): dict} from the Census historical table."""
    rows = list(csv.reader(path.open(encoding="utf-8-sig")))
    out, cur = {}, None
    for r in rows:
        if not r or not r[0]:
            continue
        m = re.match(r"^(Winter|Spring|Fall) (\d{4})\d?\s*$", r[0].strip())
        if m:
            cur = (m.group(1), int(m.group(2)))
            grp = "all"
        elif r[0].startswith(".") and cur:
            grp = r[0].strip(". ").lower().replace(" ", "_")
        else:
            continue
        out[(cur[0], cur[1], grp)] = {
            "n_thousands": num(r[1]), "pct_paying": num(r[2]),
            "weekly_nominal": num(r[3]), "weekly_const2011": num(r[4]),
            "pct_income": num(r[5]) if len(r) > 5 else None,
        }
    return out


def ndcp_slim():
    slim = RAW / "ndcp_slim.csv"
    if not slim.exists():
        import openpyxl
        wb = openpyxl.load_workbook(RAW / "NDCP2022.xlsx", read_only=True)
        it = wb.worksheets[0].iter_rows(values_only=True)
        h = next(it)
        want = ["STATE_NAME", "COUNTY_FIPS_CODE", "STUDYYEAR", "MFI", "MFI_2022",
                "TOTALPOP", "MCINFANT", "MCInfant_flag", "MCTODDLER", "MCPRESCHOOL"]
        idx = [h.index(w) for w in want]
        with slim.open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(want)
            for r in it:
                w.writerow([r[i] for i in idx])
    return pd.read_csv(slim)


def wmedian(v, w):
    o = np.argsort(v.values)
    v, w = v.values[o], w.values[o]
    c = np.cumsum(w)
    return float(v[np.searchsorted(c, c[-1] / 2)])


def main():
    for f in CENSUS_FILES:
        fetch(CENSUS + f, RAW / f)
    fetch(CENSUS_P70, RAW / "p70-135.pdf")
    rows = []

    # ---- SIPP
    sipp = parse_sipp(RAW / CENSUS_FILES[0])
    for (season, yr, grp), d in sipp.items():
        tag = "" if grp == "all" else f"_{grp}"
        for key, meas, unit in [
            ("weekly_nominal", "sipp_weekly_payment_nominal", "dollars per week"),
            ("weekly_const2011", "sipp_weekly_payment_const2011", "2011 dollars per week"),
            ("pct_income", "sipp_pct_monthly_family_income", "percent"),
            ("pct_paying", "sipp_pct_mothers_making_payments", "percent"),
            ("n_thousands", "sipp_employed_mothers_n", "thousands"),
        ]:
            if d[key] is not None:
                rows.append((yr, meas + tag, d[key], unit, f"{SIPP_SRC}; survey {season} {yr}"))
    # 2010 and 2005 files: record differences against the 2011 file
    for f in CENSUS_FILES[1:]:
        other = parse_sipp(RAW / f)
        for k, d in other.items():
            base = sipp.get(k)
            if base and any(base[x] != d[x] for x in ("weekly_nominal", "weekly_const2011", "pct_income")):
                print("SIPP file difference", f, k, {x: (base[x], d[x]) for x in base if base[x] != d[x]})

    # ---- NDCP
    d = ndcp_slim()
    cols = [("MCINFANT", "infant"), ("MCTODDLER", "toddler"), ("MCPRESCHOOL", "preschool")]
    for yr, g in d.groupby("STUDYYEAR"):
        for col, name in cols:
            z = g[g[col].notna() & g.MFI.notna()]
            if z.empty:
                continue
            ann = z[col] * 52
            rows += [
                (yr, f"ndcp_center_{name}_median_annual_county_unweighted", round(ann.median(), 2), "dollars per year, nominal", NDCP_SRC),
                (yr, f"ndcp_center_{name}_median_annual_popweighted", round(wmedian(ann, z.TOTALPOP), 2), "dollars per year, nominal; weights = county TOTALPOP", NDCP_SRC),
                (yr, f"ndcp_center_{name}_pct_median_family_income_ratio_of_medians", round(ann.median() / z.MFI.median() * 100, 2), "percent; median price / median county MFI", NDCP_SRC),
                (yr, f"ndcp_center_{name}_pct_median_family_income_median_of_ratios", round((ann / z.MFI).median() * 100, 2), "percent; median of county price/MFI", NDCP_SRC),
                (yr, f"ndcp_center_{name}_counties_with_data", len(z), "counties", NDCP_SRC),
            ]
    # balanced panel: counties with an infant price in every year 2008-2022
    p = d[d.MCINFANT.notna() & d.MFI.notna()]
    have = p.groupby("COUNTY_FIPS_CODE").STUDYYEAR.nunique()
    bal = have[have == d.STUDYYEAR.nunique()].index
    for yr, g in p[p.COUNTY_FIPS_CODE.isin(bal)].groupby("STUDYYEAR"):
        ann = g.MCINFANT * 52
        rows.append((yr, "ndcp_center_infant_median_annual_balanced_panel", round(ann.median(), 2),
                     f"dollars per year, nominal; {len(bal)} counties with data every year", NDCP_SRC))
        rows.append((yr, "ndcp_center_infant_pct_family_income_balanced_panel",
                     round(ann.median() / g.MFI.median() * 100, 2), "percent; ratio of medians", NDCP_SRC))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["year", "measure", "value", "unit", "source"])
        w.writerows(sorted(rows, key=lambda r: (r[1], r[0])))
    print("wrote", OUT, len(rows), "rows")

    # ---- validations
    # 1. NDCP vs DOL Women's Bureau issue brief (Jan 2023), Table 1 and Figure 2: the
    #    highest county infant center-based median in 2018 is $24,440.
    y18 = d[(d.STUDYYEAR == 2018) & d.MCINFANT.notna()]
    mx = float((y18.MCINFANT * 52).max())
    print(f"VALIDATION NDCP: max county infant center 2018 = {mx:.0f}; DOL brief says 24440 ->", "MATCH" if round(mx) == 24440 else "MISMATCH")
    y18 = y18.assign(size=pd.cut(y18.TOTALPOP, [0, 99999, 499999, 999999, 1e12], labels=["small", "medium", "large", "very_large"]))
    for s, g in y18.groupby("size", observed=True):
        print(f"  2018 infant center county-size median {s}: n={len(g)} median={(g.MCINFANT*52).median():.0f} "
              "(DOL brief: small 7461, medium 10194, large 13420, very_large 15417)")
    # 2. SIPP 2011 vs Census report P70-135 text
    k = ("Spring", 2011, "all")
    print("VALIDATION SIPP 2011 table:", sipp[k])
    txt = subprocess.run(["pdftotext", str(RAW / "p70-135.pdf"), "-"], capture_output=True, text=True).stdout
    flat = " ".join(txt.split())
    print("  P70-135 text has '$143':", "$143" in flat, "| has 'around 7 percent':", "around 7 percent" in flat)
    print("sha256 NDCP2022.xlsx", sha(RAW / "NDCP2022.xlsx") if (RAW / "NDCP2022.xlsx").exists() else "missing")


if __name__ == "__main__":
    sys.exit(main())
