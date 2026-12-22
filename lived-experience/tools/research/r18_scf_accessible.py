"""R-18: SCF accessible net worth by age of head, 1989-2025.

Reads the Fed's Summary Extract Public Data (Stata, real-dollar "rscfp" files,
already in 2025 dollars) from data/raw/research/R-18/, pools all five implicates
(WGT in the extract is already divided by 5), computes weighted medians, validates
under-35 median NETWORTH against SCF 2025 historical Table 4, writes
research/findings/R-18_table.csv.

Run: /opt/homebrew/anaconda3/bin/python tools/research/r18_scf_accessible.py
"""
import hashlib
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw/research/R-18"
T4 = ROOT / "data/raw/research/R-09/scf2025_tables_public_real_historical.xlsx"
OUT = ROOT / "research/findings/R-18_table.csv"
YEARS = [1989, 1992, 1995, 1998, 2001, 2004, 2007, 2010, 2013, 2016, 2019, 2022, 2025]
# CPI-U-RS (x100) for September of survey year, from bulletin.macro.txt (%LET CPIADJ=&CPIBASE/<value>)
CPI_SEPT = {1989: 1898, 1992: 2112, 1995: 2261, 1998: 2400, 2001: 2614, 2004: 2785, 2007: 3058,
            2010: 3204, 2013: 3438, 2016: 3548, 2019: 3775, 2022: 4376, 2025: 4789}
CPIBASE = CPI_SEPT[2025]  # the rscfp files use Sept 2025 as the base
BANDS = {"under35": lambda a: a < 35, "30-39": lambda a: (a >= 30) & (a <= 39),
         "35-44": lambda a: (a >= 35) & (a <= 44)}


def wmedian(x, w):
    x = np.asarray(x, float); w = np.asarray(w, float)
    o = np.argsort(x, kind="mergesort")
    x, w = x[o], w[o]
    cw = np.cumsum(w)
    return float(x[np.searchsorted(cw, 0.5 * cw[-1])])


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load(y):
    p = RAW / f"scfp{y}s.zip"
    with zipfile.ZipFile(p) as z:
        df = pd.read_stata(z.open(f"rscfp{y}.dta"), convert_categoricals=False)
    return df[["wgt", "age", "networth", "retqliq", "homeeq", "edn_inst"]].copy(), sha256(p)


def table4_under35():
    x = pd.read_excel(T4, sheet_name="Table 4", header=None)
    row = x[x[0].astype(str).str.strip() == "Less than 35"].iloc[0]
    return {y: float(row[1 + 2 * i]) for i, y in enumerate(YEARS)}


def main():
    t4 = table4_under35()
    rows, vals, sums = [], [], {}
    for y in YEARS:
        df, sha = load(y)
        sums[f"scfp{y}s.zip"] = sha
        df["acc"] = df.networth - df.retqliq - df.homeeq
        for b, f in BANDS.items():
            g = df[f(df.age)]
            w = g.wgt
            holders = g[g.edn_inst > 0]
            r = dict(year=y, age_band=b, n_rows=len(g), n_families_weighted=round(w.sum()),
                     cpi_u_rs_sept=CPI_SEPT[y], deflator_to_2025=round(CPIBASE / CPI_SEPT[y], 4),
                     median_networth_2025usd=round(wmedian(g.networth, w), 0),
                     median_accessible_nw_2025usd=round(wmedian(g.acc, w), 0),
                     pct_accessible_le0=round(100 * w[g.acc <= 0].sum() / w.sum(), 2),
                     pct_with_edu_debt=round(100 * holders.wgt.sum() / w.sum(), 2),
                     median_edu_debt_holders_2025usd=round(wmedian(holders.edn_inst, holders.wgt), 0))
            if b == "under35":
                c = r["median_networth_2025usd"] / 1000
                r["table4_median_k"] = t4[y]
                r["pct_diff_vs_table4"] = round(100 * (c - t4[y]) / t4[y], 2)
                vals.append((y, c, t4[y], r["pct_diff_vs_table4"]))
            rows.append(r)
    out = pd.DataFrame(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT, index=False)
    (RAW / "SHA256SUMS.txt").write_text("".join(f"{h}  {n}\n" for n, h in sums.items()))
    print("VALIDATION: weighted median NETWORTH, head under 35, thousands of 2025 dollars")
    print(f"{'year':>5} {'computed':>9} {'Table4':>8} {'%diff':>7}  flag")
    for y, c, t, d in vals:
        print(f"{y:>5} {c:9.2f} {t:8.2f} {d:7.2f}  {'FAIL>3%' if abs(d) > 3 else 'ok'}")
    pd.set_option("display.width", 250, "display.max_columns", 30)
    for b in BANDS:
        print(f"\nBAND {b}: medians in 2025 dollars")
        print(out[out.age_band == b][["year", "median_networth_2025usd", "median_accessible_nw_2025usd",
              "pct_accessible_le0", "pct_with_edu_debt", "median_edu_debt_holders_2025usd"]].to_string(index=False))
    print("\nCPI-U-RS Sept factors (to 2025$):", {y: round(CPIBASE / v, 4) for y, v in CPI_SEPT.items()})
    print("sha256:"); [print(" ", h, n) for n, h in sums.items()]
    print("wrote", OUT)
    return 1 if any(abs(v[3]) > 3 for v in vals) else 0


if __name__ == "__main__":
    sys.exit(main())
