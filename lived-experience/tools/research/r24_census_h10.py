"""Census CPS ASEC historical table H-10: median household income by age of householder.

    /opt/homebrew/anaconda3/bin/python tools/research/r24_census_h10.py

Reads data/raw/research/R-24/h10ar.xlsx (downloaded with /usr/bin/curl from
www2.census.gov/programs-surveys/cps/tables/time-series/historical-income-households/h10ar.xlsx,
sha256 fe3041e6445323518e6919b02d82461c15777037391108d23420b094f17d1d53 on 2026-12-07)
and writes research/findings/R-24_table.csv (year, age_band, median_current, median_2025).
Where a year appears twice (method changes, e.g. 2013 and 2017), the first row
(Census's newer estimate) is kept.
"""
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
x = pd.read_excel(ROOT / "data" / "raw" / "research" / "R-24" / "h10ar.xlsx", header=None)
BANDS = {"25 to 34": "25-34", "35 to 44": "35-44"}
rows, band, seen = [], None, set()
for _, r in x.iterrows():
    label = str(r[0]).strip()
    hit = next((v for k, v in BANDS.items() if label.startswith(k)), None)
    if hit:
        band = hit
        continue
    if re.match(r"^\d+ (to|Years)|^(Under|65|75)", label) and not hit:
        band = None
        continue
    m = re.match(r"^(\d{4})", label)
    if band and m and (band, m.group(1)) not in seen:
        seen.add((band, m.group(1)))
        rows.append({"year": int(m.group(1)), "age_band": band,
                     "median_current": float(r[2]), "median_2025": float(r[3])})
out = pd.DataFrame(rows).sort_values(["age_band", "year"])
out.to_csv(ROOT / "research" / "findings" / "R-24_table.csv", index=False)
print(out.groupby("age_band").year.agg(["min", "max", "count"]))
print(out[out.year.isin([1990, 2005, 2024])])
