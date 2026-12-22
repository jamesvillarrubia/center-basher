"""R-26: dollar-value inputs for non-spending measures.

Builds research/findings/R-26_table.csv from files already on disk:
  1. NY Fed Household Debt Statistics by Age (2004-17), sheets cc and pop: credit card
     balance and CCP population, ages 30-39 (and other bands), year-end, nominal dollars.
  2. NY Fed HHDC 2026Q3 report workbook (R-09), 'Page 21 Data': 2026Q3 credit card
     balance by age (trillions, nominal). No population by age in that workbook.
  3. SCF Summary Extract Public Data real-dollar files (R-18 downloads): for heads aged
     30-39, share owning a home (HOUSES>0) and median/mean HOMEEQ among owners, 2025 dollars.
  4. DOT VSL table (page capture in data/raw/research/R-26/).
Validation: weighted median NETWORTH for heads under 35 is recomputed for all 13 surveys and
compared with R-18_table.csv and SCF 2025 Table 4 (real). Exit code 1 on a >0.1% mismatch.

Run: /opt/homebrew/anaconda3/bin/python tools/research/r26_dollar_values.py
"""
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
R26 = ROOT / "data/raw/research/R-26"
R18 = ROOT / "data/raw/research/R-18"
R09 = ROOT / "data/raw/research/R-09"
OUT = ROOT / "research/findings/R-26_table.csv"
YEARS = [1989, 1992, 1995, 1998, 2001, 2004, 2007, 2010, 2013, 2016, 2019, 2022, 2025]


def wmedian(x, w):
    x = np.asarray(x, float); w = np.asarray(w, float)
    o = np.argsort(x, kind="mergesort")
    x, w = x[o], w[o]
    cw = np.cumsum(w)
    return float(x[np.searchsorted(cw, 0.5 * cw[-1])])


def load_scf(y):
    with zipfile.ZipFile(R18 / f"scfp{y}s.zip") as z:
        df = pd.read_stata(z.open(f"rscfp{y}.dta"), convert_categoricals=False)
    return df[["wgt", "age", "networth", "houses", "homeeq"]].copy()


def scf_rows():
    rows, checks = [], []
    r18 = pd.read_csv(ROOT / "research/findings/R-18_table.csv")
    t4 = pd.read_excel(R09 / "scf2025_tables_public_real_historical.xlsx", sheet_name="Table 4", header=None)
    t4row = t4[t4[0].astype(str).str.strip() == "Less than 35"].iloc[0]
    for i, y in enumerate(YEARS):
        df = load_scf(y)
        src = f"SCF Summary Extract rscfp{y}.dta (2025 dollars)"
        g = df[(df.age >= 30) & (df.age <= 39)]
        own = g[g.houses > 0]
        rows += [
            (y, "scf_home_owner_share", "30-39", round(100 * own.wgt.sum() / g.wgt.sum(), 2), "percent of families", src),
            (y, "scf_home_equity_median_owners", "30-39", round(wmedian(own.homeeq, own.wgt), 0), "2025 dollars", src),
            (y, "scf_home_equity_mean_owners", "30-39", round(float(np.average(own.homeeq, weights=own.wgt)), 0), "2025 dollars", src),
            (y, "scf_home_equity_mean_all_families", "30-39", round(float(np.average(g.homeeq, weights=g.wgt)), 0), "2025 dollars", src),
            (y, "scf_families_30_39_weighted", "30-39", round(float(g.wgt.sum())), "families", src),
        ]
        u = df[df.age < 35]
        mine = wmedian(u.networth, u.wgt)
        prior = float(r18[(r18.year == y) & (r18.age_band == "under35")].median_networth_2025usd.iloc[0])
        tab4 = float(t4row[1 + 2 * i]) * 1000
        checks.append((y, mine, prior, tab4))
    return rows, checks


def nyfed_rows():
    rows = []
    x = pd.ExcelFile(R26 / "nyfed_report_by_age.xls")
    cc = pd.read_excel(x, "cc", header=3).iloc[:14]
    pop = pd.read_excel(x, "pop", header=3).iloc[:14]
    for bands in ("age 30-39",):
        for (_, a), (_, b) in zip(cc.iterrows(), pop.iterrows()):
            y = int(a["year"])
            bal = float(a[bands]) * 1e9
            n = float(b[bands]) * 1e3
            s = "NY Fed Household Debt Statistics by Age (2004-17), report_by_age.xls sheets cc/pop, Dec 31"
            lab = bands.replace("age ", "")
            rows += [
                (y, "nyfed_cc_balance_total", lab, round(bal / 1e9, 3), "billions of nominal dollars", s),
                (y, "nyfed_cc_ccp_population", lab, round(n / 1e3), "thousands of people with a credit report", s),
                (y, "nyfed_cc_balance_per_capita", lab, round(bal / n, 0), "nominal dollars per person with a credit report (all people, not borrowers)", s),
            ]
    p21 = pd.read_excel(R09 / "HHD_C_Report_2026Q3.xlsx", sheet_name="Page 21 Data", header=None)
    r = p21[p21[0].astype(str).str.strip() == "Credit Card"].iloc[0]
    rows.append((2026, "nyfed_cc_balance_total_2026Q3", "30-39", round(float(r[2]) * 1000, 3), "billions of nominal dollars (2026Q3 only)",
                 "NY Fed HHDC 2026Q3 report workbook, Page 21 Data"))
    return rows


def vsl_rows():
    txt = (R26 / "dot_vsl_page_capture_2026-12-07.txt").read_text()
    rows = []
    for m in re.finditer(r"^(\d+\.\d) (20\d\d)$", txt, re.M):
        rows.append((int(m.group(2)), "dot_vsl", "all", float(m.group(1)), "millions of dollars, base year = year column",
                     "DOT VSL guidance page, Current and Prior Year VSL table"))
    return rows


def main():
    scf, checks = scf_rows()
    rows = nyfed_rows() + scf + vsl_rows()
    out = pd.DataFrame(rows, columns=["year", "measure", "age_band", "value", "unit", "source"]).sort_values(["measure", "year"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT, index=False)
    print("VALIDATION: weighted median NETWORTH, head under 35, 2025 dollars")
    print(f"{'year':>5} {'computed':>12} {'R-18 csv':>12} {'Table4 x1000':>13} {'%vsR18':>8} {'%vsT4':>7}")
    bad = False
    for y, mine, prior, t4 in checks:
        d18 = 100 * (mine - prior) / prior; d4 = 100 * (mine - t4) / t4
        bad |= abs(d18) > 0.1 or abs(d4) > 0.1
        print(f"{y:>5} {mine:12.0f} {prior:12.0f} {t4:13.0f} {d18:8.3f} {d4:7.3f}")
    pd.set_option("display.width", 200)
    piv = out[out.measure.str.startswith("scf_") & (out.measure != "scf_families_30_39_weighted")].pivot(index="year", columns="measure", values="value")
    print("\nSCF heads 30-39:\n", piv.to_string())
    pc = out[out.measure.isin(["nyfed_cc_balance_total", "nyfed_cc_balance_per_capita"])].pivot(index="year", columns="measure", values="value")
    print("\nNY Fed cc, 30-39:\n", pc.to_string())
    print("\nrows:", len(out), "wrote", OUT)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
