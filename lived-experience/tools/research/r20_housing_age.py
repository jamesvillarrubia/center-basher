#!/opt/homebrew/anaconda3/bin/python
"""R-20: housing cost, crowding and living-with-parents for households headed by 30-39 year olds.

Run: /opt/homebrew/anaconda3/bin/python tools/research/r20_housing_age.py [--stage pums|cps|ahs|validate|all] [--years 2005,2008,...]

Stages
  pums      for each year: download ACS 1-year PUMS household (and, when the household file lacks
            householder age, person) zips from www2.census.gov with /usr/bin/curl, read only the needed
            columns, write a compact parquet to data/raw/research/R-20/compact/pums_<year>.parquet,
            record the sha256 of each zip in compact/manifest.json, then delete the zips.
  cps       parse CPS table AD-1 / AD-3 (25-34) workbooks (downloaded to data/raw/research/R-20/cps/).
  ahs       AHS national PUF unit-size bands (2015-2023).
  validate  compare the computed 2023 renter cost-burden share with ACS B25070 / B25072 (Census API).
  all       run every stage and write research/findings/R-20_table.csv.

Definitions (all weighted with WGTP, occupied housing units only, NP > 0):
  cost sample   owners (TEN 1-2, SMOCP > 0) and renters (TEN 3, GRNTP > 0) with HINCP > 0
  housing cost  SMOCP (owners) or GRNTP (renters) x 12 x ADJHSG, divided by HINCP x ADJINC
                (2005-2007 files carry a single ADJUST factor, applied to income only; see notes)
  burdened      cost share >= 30 percent ; severe: cost share >= 50 percent (same cut as ACS GRAPI)
  crowding      NP / RMSP (rooms; 2005-2010 files top-code rooms at 9) ; over 1.0 = crowded
  bedrooms      NP / max(BDSP, 1)  (BDSP = 0 is a studio, counted as one bedroom)
"""
import argparse, hashlib, json, subprocess, sys, zipfile
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw/research/R-20"
COMPACT = RAW / "compact"
ZIPS = RAW / "zips"
CPS = RAW / "cps"
OUT = ROOT / "research/findings/R-20_table.csv"
BASE = "https://www2.census.gov/programs-surveys/acs/data/pums"
CURL = "/usr/bin/curl"
YEARS = [2005, 2008, 2010, 2013, 2016, 2019, 2021, 2023, 2024]

RENAME = {"RMS": "RMSP", "BDS": "BDSP"}
H_WANT = ["SERIALNO", "WGTP", "NP", "TEN", "RMS", "RMSP", "BDS", "BDSP", "HINCP", "SMOCP", "GRNTP",
          "GRPIP", "HUPAC", "ADJUST", "ADJINC", "ADJHSG", "HHLDRAGEP"]
P_WANT = ["SERIALNO", "SPORDER", "REL", "RELP", "RELSHIPP", "AGEP"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def url_for(year, kind):  # kind: h or p
    d = f"{BASE}/{year}/" if year <= 2006 else f"{BASE}/{year}/1-Year/"
    return f"{d}csv_{kind}us.zip"


def fetch(year, kind):
    dest = ZIPS / f"{year}_{kind}.zip"
    if not dest.exists():
        ZIPS.mkdir(parents=True, exist_ok=True)
        subprocess.run([CURL, "-sS", "-f", "-o", str(dest), url_for(year, kind)], check=True)
    return dest


def members(zpath):
    with zipfile.ZipFile(zpath) as z:
        return [n for n in z.namelist() if n.lower().endswith(".csv")]


def read_zip(zpath, want, chunksize=400_000):
    """Yield DataFrames holding only the wanted columns that exist in the file."""
    with zipfile.ZipFile(zpath) as z:
        for name in [n for n in z.namelist() if n.lower().endswith(".csv")]:
            wantset = set(want)
            with z.open(name) as f:
                for ch in pd.read_csv(f, usecols=lambda c: c.upper() in wantset, chunksize=chunksize,
                                      dtype={"SERIALNO": str, "serialno": str}):
                    ch.columns = [c.upper() for c in ch.columns]
                    yield ch


def build_year(year):
    out = COMPACT / f"pums_{year}.parquet"
    if out.exists():
        return
    COMPACT.mkdir(parents=True, exist_ok=True)
    manifest_p = COMPACT / "manifest.json"
    manifest = json.loads(manifest_p.read_text()) if manifest_p.exists() else {}
    hz = fetch(year, "h")
    manifest[f"{year}_h"] = {"url": url_for(year, "h"), "sha256": sha256(hz), "bytes": hz.stat().st_size}
    hh = pd.concat([c for c in read_zip(hz, H_WANT)], ignore_index=True).rename(columns=RENAME)
    hh = hh[(hh["WGTP"] > 0) & (hh["NP"] > 0)].copy()
    if "HHLDRAGEP" in hh.columns:
        hh["hhage"] = hh["HHLDRAGEP"]
        hh = hh.drop(columns=["HHLDRAGEP"])
    else:
        pz = fetch(year, "p")
        manifest[f"{year}_p"] = {"url": url_for(year, "p"), "sha256": sha256(pz), "bytes": pz.stat().st_size}
        parts = []
        for ch in read_zip(pz, P_WANT):
            if "RELSHIPP" in ch.columns:
                ref = ch["RELSHIPP"].eq(20)
            else:
                ref = ch["RELP" if "RELP" in ch.columns else "REL"].eq(0)
            parts.append(ch.loc[ref, ["SERIALNO", "AGEP"]])
        ref = pd.concat(parts, ignore_index=True).drop_duplicates("SERIALNO")
        hh = hh.merge(ref.rename(columns={"AGEP": "hhage"}), on="SERIALNO", how="left")
        pz.unlink()
    hz.unlink()
    hh["year"] = year
    if "ADJUST" in hh.columns:  # 2005-2007: one factor; income only (housing left as reported)
        hh["adjinc"] = hh["ADJUST"] / 1e6
        hh["adjhsg"] = 1.0
        hh["adjhsg_alt"] = hh["ADJUST"] / 1e6  # sensitivity: factor applied to housing too
    else:
        hh["adjinc"] = hh["ADJINC"].astype(float) / 1e6
        hh["adjhsg"] = hh["ADJHSG"].astype(float) / 1e6
        hh["adjhsg_alt"] = hh["adjhsg"]
    keep = ["year", "SERIALNO", "WGTP", "NP", "TEN", "RMSP", "BDSP", "HINCP", "SMOCP", "GRNTP", "GRPIP",
            "HUPAC", "hhage", "adjinc", "adjhsg", "adjhsg_alt"]
    hh = hh[[c for c in keep if c in hh.columns]].drop(columns=["SERIALNO"])
    hh.to_parquet(out, index=False)
    manifest_p.write_text(json.dumps(manifest, indent=1))
    print(f"[pums] {year}: {len(hh):,} occupied households -> {out.name}", flush=True)


def wmedian(v, w):
    v = np.asarray(v, dtype=float)
    w = np.asarray(w, dtype=float)
    o = np.argsort(v, kind="mergesort")
    v, w = v[o], w[o]
    c = np.cumsum(w)
    return float(v[np.searchsorted(c, c[-1] / 2.0)])


def wshare(mask, w):
    w = np.asarray(w, dtype=float)
    return float(w[np.asarray(mask)].sum() / w.sum())


BANDS = {"30-39": (30, 39), "25-34": (25, 34), "35-44": (35, 44)}


def measures(df, year, adj_alt=False, raw_income=False):
    rows = []
    adjh = df["adjhsg_alt"] if adj_alt else df["adjhsg"]
    sets = {b: df[(df["hhage"] >= lo) & (df["hhage"] <= hi)] for b, (lo, hi) in BANDS.items()}
    sub = sets["30-39"]
    sets["30-39_children"] = sub[sub["HUPAC"].isin([1, 2, 3])] if "HUPAC" in sub else sub.iloc[0:0]
    sets["all_ages"] = df
    for band, d in sets.items():
        if len(d) == 0:
            continue
        # crowding: all occupied units
        ppr = d["NP"] / d["RMSP"]
        ppb = d["NP"] / d["BDSP"].clip(lower=1)
        n = len(d)
        rows += [
            (year, "persons_per_room_median", band, wmedian(ppr, d["WGTP"]), n),
            (year, "share_over_1_person_per_room", band, wshare(ppr > 1.0, d["WGTP"]), n),
            (year, "persons_per_bedroom_median", band, wmedian(ppb, d["WGTP"]), n),
            (year, "share_over_2_persons_per_bedroom", band, wshare(ppb > 2.0, d["WGTP"]), n),
            (year, "rooms_median", band, wmedian(d["RMSP"], d["WGTP"]), n),
            (year, "persons_per_household_mean", band, float(np.average(d["NP"], weights=d["WGTP"])), n),
        ]
        own = d["TEN"].isin([1, 2]) & (d["SMOCP"] > 0)
        rent = d["TEN"].eq(3) & (d["GRNTP"] > 0)
        cost = np.where(own, d["SMOCP"], np.where(rent, d["GRNTP"], np.nan)) * 12 * adjh.loc[d.index]
        inc = d["HINCP"] * (1.0 if raw_income else d["adjinc"])
        ok = (own | rent) & (d["HINCP"] > 0)
        share = (cost / inc)[ok]
        w = d.loc[ok, "WGTP"]
        groups = {"all_tenures": ok, "owners": ok & own, "renters": ok & rent}
        for gname, gm in groups.items():
            s = (cost / inc)[gm]
            ww = d.loc[gm, "WGTP"]
            if len(s) == 0:
                continue
            rows += [
                (year, f"median_housing_cost_share_{gname}", band, wmedian(s, ww), int(gm.sum())),
                (year, f"share_cost_burdened_30plus_{gname}", band, wshare(s >= 0.30, ww), int(gm.sum())),
                (year, f"share_severely_burdened_50plus_{gname}", band, wshare(s >= 0.50, ww), int(gm.sum())),
            ]
        rows.append((year, "share_owner_occupied", band, wshare(d["TEN"].isin([1, 2]), d["WGTP"]), n))
    return rows


def stage_pums(years):
    rows = []
    for y in years:
        build_year(y)
        df = pd.read_parquet(COMPACT / f"pums_{y}.parquet")
        rows += measures(df, y)
        # Census published-table convention (GRAPI / SMOCAPI): income not inflation-adjusted
        rows += [(r[0], r[1] + "__unadjusted_income", r[2], r[3], r[4])
                 for r in measures(df, y, raw_income=True) if "housing_cost_share" in r[1] or "burdened" in r[1]]
        if y <= 2007:
            rows += [(r[0], r[1] + "__housing_adjusted_by_ADJUST", r[2], r[3], r[4])
                     for r in measures(df, y, adj_alt=True) if "housing_cost_share" in r[1] or "burdened" in r[1]]
    return rows


def stage_validate(years):
    """Compare computed renter shares with published ACS 2023 1-year B25070 (all ages) and B25072 (25-34).
    Source: Census table-based summary file, www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF
    (the data.census.gov API now requires a key). Row 0100000US is the nation."""
    y = 2023 if 2023 in years else max(years)
    base = f"https://www2.census.gov/programs-surveys/acs/summary_file/{y}/table-based-SF/data/1YRData"
    T = RAW / "acs_tables"
    T.mkdir(parents=True, exist_ok=True)
    rows = []

    def us_row(tab):
        f = T / f"acsdt1y{y}-{tab}.dat"
        if not f.exists():
            subprocess.run([CURL, "-sS", "-f", "-o", str(f), f"{base}/acsdt1y{y}-{tab}.dat"], check=True)
        t = pd.read_csv(f, sep="|", dtype={"GEO_ID": str})
        return t[t["GEO_ID"] == "0100000US"].iloc[0]

    r70 = us_row("b25070")
    e = lambda r, tab, i: float(r[f"{tab.upper()}_E{i:03d}"])
    univ = e(r70, "b25070", 1) - e(r70, "b25070", 11)
    pub_30 = sum(e(r70, "b25070", i) for i in (7, 8, 9, 10)) / univ
    pub_50 = e(r70, "b25070", 10) / univ
    r72 = us_row("b25072")
    # Layout inferred from sums (no shell downloaded): per age group a total row then six rows
    # (<20, 20-24.9, 25-29.9, 30-34.9, 35+, not computed). E002 = 15-24 total, E009 = 25-34 total.
    assert abs(e(r72, "b25072", 2) - sum(e(r72, "b25072", i) for i in range(3, 9))) < 1, "B25072 layout changed"
    assert abs(e(r72, "b25072", 9) - sum(e(r72, "b25072", i) for i in range(10, 16))) < 1, "B25072 layout changed"
    tot = e(r72, "b25072", 9) - e(r72, "b25072", 15)
    pub72_30 = sum(e(r72, "b25072", i) for i in (13, 14)) / tot
    df = pd.read_parquet(COMPACT / f"pums_{y}.parquet")
    r = df[df["TEN"].eq(3) & df["GRPIP"].between(1, 101)]
    mine_grpip = wshare(r["GRPIP"] >= 30, r["WGTP"])
    r25 = r[(r["hhage"] >= 25) & (r["hhage"] <= 34)]
    mine25_grpip = wshare(r25["GRPIP"] >= 30, r25["WGTP"])
    ok = df["TEN"].eq(3) & (df["GRNTP"] > 0) & (df["HINCP"] > 0)
    c = (df["GRNTP"] * 12 * df["adjhsg"] / (df["HINCP"] * df["adjinc"]))[ok]
    mine_calc = wshare(c >= 0.30, df.loc[ok, "WGTP"])
    rows += [
        (y, "validation_published_B25070_renter_30plus_all_ages", "all_ages", pub_30, int(univ)),
        (y, "validation_pums_GRPIP_renter_30plus_all_ages", "all_ages", mine_grpip, len(r)),
        (y, "validation_pums_computed_renter_30plus_all_ages", "all_ages", mine_calc, int(ok.sum())),
        (y, "validation_published_B25070_renter_50plus_all_ages", "all_ages", pub_50, int(univ)),
        (y, "validation_published_B25072_renter_30plus_25-34", "25-34", pub72_30, int(tot)),
        (y, "validation_pums_GRPIP_renter_30plus_25-34", "25-34", mine25_grpip, len(r25)),
    ]
    return rows


AD1_URL = "https://www2.census.gov/programs-surveys/demo/tables/families/time-series/adults/ad1.xls"


def stage_cps():
    """CPS table AD-1: young adults 18-34 living at home. Men and women are summed, so the value is
    (men child of householder + women child of householder) / (men total + women total).
    Row labels carry flags: r = revised population controls, s = 2014 redesign, t = 2025/2026 vintage break,
    'Census' = decennial census row."""
    f = CPS / "ad1.xls"
    if not f.exists():
        CPS.mkdir(parents=True, exist_ok=True)
        subprocess.run([CURL, "-sS", "-f", "-o", str(f), AD1_URL], check=True)
    x = pd.read_excel(f, header=None)
    rows, band = [], None
    for _, r in x.iterrows():
        s = str(r[0]).strip()
        if s.startswith(".") and not s.startswith(".."):
            band = s.lstrip(".").replace(" years", "").replace(" to ", "-")
        elif s.startswith("..") and band:
            lab = s.lstrip(".")
            census = "Census" in lab
            year = int(lab[:4])
            flag = lab[4:].strip().replace("Census", "").strip()
            try:
                mt, mc, wt, wc = (float(r[i]) for i in (1, 2, 5, 6))
            except ValueError:
                continue  # 'N' = not available
            name = "cps_ad1_share_child_of_householder"
            if census:
                name += "_decennial_census"
            elif flag:
                name += {"r": "_revised_pop_controls", "s": "_2014_redesign", "t": "_vintage_break"}.get(flag, "_" + flag)
            rows.append((year, name, band, (mc + wc) / (mt + wt), int(round((mt + wt) * 1000))))
    return rows


AHS = RAW / "ahs"
AHS_FILES = {2015: "v3.1", 2017: "v3.1", 2019: "v1.1", 2021: "v1.0", 2023: "v1.1"}


def stage_ahs():
    """AHS national PUF (flat CSV). The PUF carries unit size only as a band (UNITSIZE 1-9: <500, 500-749,
    750-999, 1000-1499, 1500-1999, 2000-2499, 2500-2999, 3000-3999, 4000+ sq ft; -9 = not reported), so a
    continuous median square footage cannot be computed. Output: weighted share in each band among households
    with a reported size, the median band code, the share reporting, and median rooms / bedrooms."""
    AHS.mkdir(parents=True, exist_ok=True)
    rows = []
    for y, ver in AHS_FILES.items():
        z = AHS / f"ahs_{y}_national_flat.zip"
        if not z.exists():
            subprocess.run([CURL, "-sS", "-f", "-o", str(z),
                            f"https://www2.census.gov/programs-surveys/ahs/{y}/AHS%20{y}%20National%20PUF%20{ver}%20Flat%20CSV.zip"],
                           check=True)
        d = pd.read_csv(z, usecols=["WEIGHT", "HHAGE", "HHMOVE", "UNITSIZE", "TOTROOMS", "BEDROOMS"], dtype=str)
        d = d.apply(lambda c: c.str.strip("'"))
        for c in d.columns:
            d[c] = pd.to_numeric(d[c], errors="coerce")
        d = d[d["HHAGE"] > 0]
        sets = {"30-39": d[d["HHAGE"].between(30, 39)],
                "30-39_recent_mover_5yr": d[d["HHAGE"].between(30, 39) & (d["HHMOVE"] >= y - 4)],
                "all_ages": d}
        for band, g in sets.items():
            n = len(g)
            rep = g[g["UNITSIZE"].between(1, 9)]
            rows.append((y, "ahs_unitsize_share_reporting", band, wshare(g["UNITSIZE"].between(1, 9), g["WEIGHT"]), n))
            if len(rep):
                rows.append((y, "ahs_unitsize_median_band_code", band, wmedian(rep["UNITSIZE"], rep["WEIGHT"]), len(rep)))
                for k in range(1, 10):
                    rows.append((y, f"ahs_unitsize_share_band{k}", band, wshare(rep["UNITSIZE"] == k, rep["WEIGHT"]), len(rep)))
            rows.append((y, "ahs_rooms_median", band, wmedian(g["TOTROOMS"].dropna(), g.loc[g["TOTROOMS"].notna(), "WEIGHT"]), n))
            rows.append((y, "ahs_bedrooms_median", band, wmedian(g["BEDROOMS"].dropna(), g.loc[g["BEDROOMS"].notna(), "WEIGHT"]), n))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="all")
    ap.add_argument("--years", default=",".join(map(str, YEARS)))
    a = ap.parse_args()
    years = [int(x) for x in a.years.split(",")]
    rows = []
    if a.stage in ("pums", "all"):
        rows += stage_pums(years)
    if a.stage in ("cps", "all"):
        rows += stage_cps()
    if a.stage in ("ahs", "all"):
        rows += stage_ahs()
    if a.stage in ("validate", "all"):
        rows += stage_validate(years)
    if a.stage == "pums":
        return
    OUT.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows, columns=["year", "measure", "age_band", "value", "n_households"]).to_csv(OUT, index=False)
    print(f"wrote {OUT} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
