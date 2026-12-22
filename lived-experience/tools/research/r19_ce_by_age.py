#!/usr/bin/env python3
"""R-19: BLS Consumer Expenditure Survey, spending by age of reference person.

Reads the downloaded workbooks/text tables in data/raw/research/R-19/age/
(age_<year>.txt 1984-2004, .xls 2005-2011, .xlsx 2012-2025) and writes
research/findings/R-19_table.csv with one row per year x age band x item.

Run:  /opt/homebrew/anaconda3/bin/python tools/research/r19_ce_by_age.py
Needs pandas, openpyxl, xlrd.

Every dollar value is read from the BLS file; nothing is typed by hand.
share_of_income = item dollars / income before taxes (same age band, same year).
share_of_expenditures = item dollars / average annual expenditures.
In the 2012+ workbooks BLS also prints a "Share" row (percent of total
expenditures); the script keeps it as bls_printed_share_of_exp for validation.
"""
import csv
import glob
import json
import os
import re
import sys
import warnings

import pandas as pd

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from pipeline.metrics import housing_other_ex_childcare  # noqa: E402

warnings.filterwarnings("ignore")

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW = os.path.join(ROOT, "data", "raw", "research", "R-19", "age")
OUT = os.path.join(ROOT, "research", "findings", "R-19_table.csv")

BANDS = {"25-34": 2, "35-44": 3}  # index in [All, Under 25, 25-34, 35-44, ...]

# item -> regex on normalized label. Order matters only for first-match rules.
ITEMS = {
    "income_before_taxes": r"^income before taxes",
    "total_expenditures": r"^average annual expenditures",
    "food_at_home": r"^food at home",
    "housing": r"^housing$",
    "shelter": r"^shelter$",
    "utilities": r"^utilities",
    "household_operations": r"^household operations",
    "personal_services": r"^personal services",  # babysitting and day care; overlaps the SIPP childcare line
    "housekeeping_supplies": r"^housekeeping supplies",
    "household_furnishings": r"^household furnishings and equipment",
    "health_care": r"^health ?care$",
    "health_insurance": r"^health insurance$",
    "transportation": r"^transportation$",
    "vehicle_purchases": r"^vehicle purchases",
    "gasoline_and_motor_oil": r"^gasoline",
    "vehicle_insurance": r"^vehicle insurance$",
    "education": r"^education$",
    "personal_insurance_and_pensions": r"^personal insurance and pensions",
    "pensions_and_social_security": r"^pensions and social security",
}
AFTER_EXP = set(ITEMS) - {"income_before_taxes", "total_expenditures"}
VAL = re.compile(r"^\$?-?[\d,]*\.?\d+$")
NA = re.compile(r"^(-|\*|\(\w\)|[a-z]/)$")


def norm(label):
    s = str(label).replace("\xa0", " ")
    s = re.sub(r"\.{2,}.*$", "", s)  # dotted leader
    s = re.sub(r"\s+[0-9a-z]/\s*$", "", s.strip())  # footnote marker
    s = re.sub(r"\s+[0-9a-z]/\s*$", "", s.strip())
    return re.sub(r"\s+", " ", s).strip().lower()


def num(tok):
    if tok is None:
        return None
    if isinstance(tok, (int, float)):
        return None if pd.isna(tok) else float(tok)
    t = str(tok).strip()
    if VAL.match(t):
        return float(t.replace("$", "").replace(",", ""))
    return None


def parse_txt(path):
    """Return list of (label, values) from a fixed-width BLS text table."""
    rows = []
    pending = ""
    with open(path, encoding="latin-1") as fh:
        for line in fh:
            toks = line.replace("|", " ").split()
            vals = []
            while toks and (VAL.match(toks[-1]) or NA.match(toks[-1])):
                vals.append(toks.pop())
            vals.reverse()
            # a trailing leader like "......" is not a value; label tokens remain
            if len(vals) < 7 or not toks:
                pending = " ".join(toks) if (toks and not vals) else ""
                continue
            label = " ".join(toks)
            if pending and label[:1].islower():  # label wrapped over two lines
                label = pending + " " + label
            pending = ""
            rows.append((label, [num(v) for v in vals]))
    return rows


def parse_xls(path):
    df = pd.read_excel(path, header=None)
    sheet = pd.ExcelFile(path).sheet_names[0]
    rows = []
    for _, r in df.iterrows():
        if pd.isna(r[0]):
            continue
        vals = [num(v) for v in r.iloc[1:10].tolist()]
        if sum(v is not None for v in vals) >= 5:
            rows.append((str(r[0]), vals, None))
    return rows, sheet


def parse_xlsx(path):
    """Workbooks with Mean / Share / SE / RSE sub-rows under each item label."""
    df = pd.read_excel(path, header=None)
    sheet = pd.ExcelFile(path).sheet_names[0]
    col0 = df[0].astype(str).str.strip().tolist()
    rows = []
    for i, lab in enumerate(col0[:-1]):
        if col0[i + 1] == "Mean":
            vals = [num(v) for v in df.iloc[i + 1, 1:10].tolist()]
            share = None
            for j in range(i + 2, min(i + 5, len(col0))):
                if col0[j] == "Share":
                    share = [num(v) for v in df.iloc[j, 1:10].tolist()]
                    break
            rows.append((lab, vals, share))
        else:  # value printed on the label row itself (e.g. age of reference person)
            vals = [num(v) for v in df.iloc[i, 1:10].tolist()]
            if sum(v is not None for v in vals) >= 5:
                rows.append((lab, vals, None))
    return rows, sheet


def pick(rows, label_rows_start_after_exp=True):
    """Select first row per item (expenditure items only after the expenditures row)."""
    found = {}
    exp_seen = False
    for lab, vals, share in rows:
        n = norm(lab)
        for item, pat in ITEMS.items():
            if item in found or not re.match(pat, n):
                continue
            if item in AFTER_EXP and not exp_seen:
                continue
            found[item] = (lab.strip(), vals, share)
        if "total_expenditures" in found:
            exp_seen = True
    return found


def main():
    files = sorted(glob.glob(os.path.join(RAW, "age_*.*")))
    table, meta = [], {}
    for path in files:
        base = os.path.basename(path)
        m = re.match(r"age_(\d{4})\.(txt|xls|xlsx)$", base)
        if not m:
            continue
        year, ext = int(m.group(1)), m.group(2)
        sheet = None
        if ext == "txt":
            rows = [(l, v, None) for l, v in parse_txt(path)]
        elif ext == "xls":
            rows, sheet = parse_xls(path)
        else:
            rows, sheet = parse_xlsx(path)
        found = pick(rows)
        # sanity: age of reference person row must show ~30 and ~40 for the two bands
        age_row = next((v for l, v, _ in rows if norm(l).startswith("age of")), None)
        age_ok = bool(age_row) and 28 <= (age_row[2] or 0) <= 32 and 38 <= (age_row[3] or 0) <= 42
        meta[base] = {"year": year, "sheet": sheet, "age_row_ok": age_ok,
                      "items_found": sorted(found), "missing": sorted(set(ITEMS) - set(found))}
        if "income_before_taxes" not in found:
            continue
        keys = ("housing", "shelter", "utilities", "personal_services")
        if all(k in found for k in keys):  # derived, A-047
            other = [housing_other_ex_childcare(*(found[k][1][i] for k in keys)) for i in range(len(found["housing"][1]))]
            found["housing_other_ex_childcare"] = ("Housing - shelter - utilities - personal services", other, None)
        for band, idx in BANDS.items():
            inc = found["income_before_taxes"][1][idx]
            exp = found.get("total_expenditures", (None, [None] * 9, None))[1][idx]
            for item, (lab, vals, share) in found.items():
                d = vals[idx]
                if d is None:
                    continue
                table.append({
                    "year": year, "age_band": band, "item": item, "dollars": d,
                    "share_of_income": round(d / inc, 5) if inc else "",
                    "share_of_expenditures": round(d / exp, 5) if exp else "",
                    "bls_printed_share_of_exp": share[idx] if share else "",
                    "source_label": lab, "source_file": base, "sheet": sheet or "",
                })
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    cols = ["year", "age_band", "item", "dollars", "share_of_income",
            "share_of_expenditures", "bls_printed_share_of_exp",
            "source_label", "source_file", "sheet"]
    with open(OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(sorted(table, key=lambda r: (r["year"], r["age_band"], r["item"])))
    bad = [k for k, v in meta.items() if not v["age_row_ok"]]
    print(f"files parsed: {len(meta)}  rows written: {len(table)}  -> {OUT}")
    print("age-row sanity failures:", bad or "none")
    short = {k: v["missing"] for k, v in meta.items() if v["missing"]}
    print("files with missing items:", json.dumps(short)[:1500])


if __name__ == "__main__":
    sys.exit(main())
