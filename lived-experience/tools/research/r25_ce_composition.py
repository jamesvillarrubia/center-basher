#!/usr/bin/env python3
"""R-25: BLS Consumer Expenditure Survey, composition of consumer unit.

Reads data/raw/research/R-25/cucomp/cucomp_<year>.(txt|xls|xlsx) and writes
research/findings/R-25_table.csv for the column "Husband and wife (married
couple) with children, oldest child under 6", 1984 to the latest year.

Files: 1984-2004 plain text (/cex/standard/<year>/cucomp.txt), 2005-2011 xls
(/cex/<year>/Standard/cucomp.xls), 2012-2025 xlsx (cu-composition-<year>.xlsx).

Run:  /opt/homebrew/anaconda3/bin/python tools/research/r25_ce_composition.py
Needs pandas, openpyxl, xlrd.

Every value is read from the BLS file; nothing is typed by hand.
share_of_income = item dollars / income before taxes (same column, same year).
share_of_expenditures = item dollars / average annual expenditures.
For 2012+ BLS prints a "Share" row (percent of total expenditures); the script
keeps it as bls_printed_share_of_exp for validation.
Count items (persons, earners, children) carry no share_of_income.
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
RAW = os.path.join(ROOT, "data", "raw", "research", "R-25", "cucomp")
OUT = os.path.join(ROOT, "research", "findings", "R-25_table.csv")

TXT_IDX = 3  # text files: 9 value columns; "oldest child under 6" is the 4th in every year

DOLLAR_ITEMS = {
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
COUNT_ITEMS = {
    "persons_per_unit": r"^(average number of )?(persons|people)( in (consumer|cons\.) unit)?$",
    "earners_per_unit": r"^earners$",
    "children_under_18_per_unit": r"^children under 18$",
    "age_of_reference_person": r"^age of (the )?reference person",
}
ITEMS = {**DOLLAR_ITEMS, **COUNT_ITEMS}
AFTER_EXP = set(DOLLAR_ITEMS) - {"income_before_taxes", "total_expenditures"}
VAL = re.compile(r"^\$?-?[\d,]*\.?\d+$")
NA = re.compile(r"^(-|\*|\(\w\)|[a-z]/|n\.a\.)$")


def norm(label):
    s = str(label).replace("\xa0", " ").replace("\n", " ")
    s = re.sub(r"\.{2,}.*$", "", s)  # dotted leader
    s = re.sub(r"\(\d\)\s*$", "", s.strip())  # footnote like (1)
    for _ in range(2):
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
    rows, pending = [], ""
    with open(path, encoding="latin-1") as fh:
        for line in fh:
            toks = line.replace("|", " ").split()
            vals = []
            while toks and (VAL.match(toks[-1]) or NA.match(toks[-1])):
                vals.append(toks.pop())
            vals.reverse()
            if len(vals) < 7 or not toks:
                pending = " ".join(toks) if (toks and not vals) else ""
                continue
            label = " ".join(toks)
            if pending and label[:1].islower():
                label = pending + " " + label
            pending = ""
            rows.append((label, [num(v) for v in vals], None))
    return rows


def under6_col(df):
    """Column number whose header rows (0-5) say 'oldest child under 6'."""
    for c in range(1, df.shape[1]):
        txt = " ".join(str(df.iloc[r, c]) for r in range(0, 6))
        if re.search(r"oldest\s+child\s+under\s*6", txt.replace("\n", " "), re.I):
            return c
    raise ValueError("under-6 column not found")


def parse_sheet(path):
    df = pd.read_excel(path, header=None)
    sheet = pd.ExcelFile(path).sheet_names[0]
    c = under6_col(df)
    col0 = df[0].astype(str).str.strip().tolist()
    rows = []
    for i, lab in enumerate(col0[:-1]):
        if col0[i + 1] == "Mean":
            val = num(df.iloc[i + 1, c])
            share = None
            for j in range(i + 2, min(i + 5, len(col0))):
                if col0[j] == "Share":
                    share = num(df.iloc[j, c])
                    break
            rows.append((lab, [val], share))
        else:
            val = num(df.iloc[i, c])
            if val is not None:
                rows.append((lab, [val], None))
    header = " ".join(str(df.iloc[r, c]) for r in range(2, 6) if str(df.iloc[r, c]) != "nan")
    return rows, sheet, re.sub(r"\s+", " ", header), c


def pick(rows, idx):
    found, exp_seen = {}, False
    for lab, vals, share in rows:
        n = norm(lab)
        v = vals[idx] if idx < len(vals) else None
        for item, pat in ITEMS.items():
            if item in found or not re.match(pat, n):
                continue
            if item in AFTER_EXP and not exp_seen:
                continue
            found[item] = (lab.strip(), v, share)
        if "total_expenditures" in found:
            exp_seen = True
    return found


def main():
    table, meta = [], {}
    for path in sorted(glob.glob(os.path.join(RAW, "cucomp_*.*"))):
        base = os.path.basename(path)
        m = re.match(r"cucomp_(\d{4})\.(txt|xls|xlsx)$", base)
        if not m:
            continue
        year, ext = int(m.group(1)), m.group(2)
        sheet, header = "", ""
        if ext == "txt":
            rows, idx = parse_txt(path), TXT_IDX
        else:
            rows, sheet, header, c = parse_sheet(path)
            idx = 0
        found = pick(rows, idx)
        age = found.get("age_of_reference_person", (None, None, None))[1]
        kids = found.get("children_under_18_per_unit", (None, None, None))[1]
        ok = (age is None or 27 <= age <= 36) and (kids is None or 1.0 <= kids <= 2.0)
        meta[base] = {"year": year, "sheet": sheet, "header": header, "sanity_ok": ok,
                      "age": age, "kids": kids, "missing": sorted(set(ITEMS) - set(found))}
        inc = found.get("income_before_taxes", (None, None, None))[1]
        exp = found.get("total_expenditures", (None, None, None))[1]
        hv = lambda k: found.get(k, (None, None, None))[1]
        other = housing_other_ex_childcare(hv("housing"), hv("shelter"), hv("utilities"), hv("personal_services"))
        if other is not None:  # derived, A-047
            found["housing_other_ex_childcare"] = ("Housing - shelter - utilities - personal services", other, None)
            DOLLAR_ITEMS.setdefault("housing_other_ex_childcare", None)
        for item, (lab, d, share) in found.items():
            if d is None:
                continue
            is_dollar = item in DOLLAR_ITEMS
            table.append({
                "year": year, "item": item, "dollars": d,
                "share_of_income": round(d / inc, 5) if (is_dollar and inc and item != "income_before_taxes") else "",
                "share_of_expenditures": round(d / exp, 5) if (is_dollar and exp and item != "income_before_taxes") else "",
                "bls_printed_share_of_exp": share if share is not None else "",
                "source_label": lab, "source_file": base, "sheet": sheet,
            })
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    cols = ["year", "item", "dollars", "share_of_income", "share_of_expenditures",
            "bls_printed_share_of_exp", "source_label", "source_file", "sheet"]
    with open(OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(sorted(table, key=lambda r: (r["year"], r["item"])))
    print(f"files parsed: {len(meta)}  rows written: {len(table)}  -> {OUT}")
    print("sanity failures:", [k for k, v in meta.items() if not v["sanity_ok"]] or "none")
    print("missing items:", json.dumps({k: v["missing"] for k, v in meta.items() if v["missing"]})[:1800])
    print("headers:", json.dumps({k: v["header"] for k, v in meta.items() if v["header"]})[:700])
    # validation: printed share vs computed, for the latest year with printed shares
    dev = [abs(float(r["bls_printed_share_of_exp"]) - 100 * float(r["share_of_expenditures"]))
           for r in table if r["bls_printed_share_of_exp"] != "" and r["share_of_expenditures"] != ""]
    if dev:
        print(f"printed-share cells compared: {len(dev)}  max gap (pts): {max(dev):.3f}")
    for r in table:
        if r["year"] == 2023 and r["item"] == "housing":
            print("2023 housing:", r["dollars"], "share_of_exp", r["share_of_expenditures"],
                  "printed", r["bls_printed_share_of_exp"], "share_of_income", r["share_of_income"])


if __name__ == "__main__":
    sys.exit(main())
