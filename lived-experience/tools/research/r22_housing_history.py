#!/opt/homebrew/anaconda3/bin/python
"""R-22: housing cost paid and homeownership by age of householder, 1982-2024.

Run: /opt/homebrew/anaconda3/bin/python tools/research/r22_housing_history.py [--stage hvs|ahs|pums2000|validate|all] [--keep-zips]

Stages (every stage skips downloads and extracts that already exist under data/raw/research/R-22/)
  hvs       Census CPS/HVS historical Table 12 (households by 5-year age band, total and owner, 1982-) and
            Table 19 (quarterly homeownership rate, under 35 and 35-44, 1994-). Parsed from the xlsx files.
  ahs       American Housing Survey national public-use files, 1985-2023 (odd years). Reads only the needed
            columns, writes compact/ahs_<year>.parquet (occupied units only), records the zip sha256 in
            compact/manifest.json, deletes the zip unless --keep-zips.
  pums2000  Census 2000 5% PUMS, one state file at a time (REVISEDPUMS5_<fips>.TXT): keeps householders
            (RELATE 01) joined to their housing record, writes compact/pums2000_<fips>.parquet, deletes the txt.
  validate  AHS published-table checks and HVS vs ACS (R-20) overlap; writes validation.json.
  all       every stage, then writes research/findings/R-22_table.csv.

Variables used (housing cost is monthly cost x 12, income is annual household income, tenure weights are household weights)
  AHS 1985-1995  file ahs<year>n.csv   TENURE, AGE1, ZINC2, ZSMHC, WEIGHT
  AHS 1997-1999  household.csv + person.csv (householder = REL '01' or '02', AGE)   TENURE, ZINC2, ZSMHC, WEIGHT
  AHS 2001-2013  household.csv   TENURE, HHAGE, ZINC2, ZSMHC, WGT90GEO (the only household weight in these files)
  AHS 2015-2023  household.csv   TENURE, HHAGE, HINCP, TOTHCAMT, WEIGHT
  PUMS 2000      H record: TENURE, SMOC, GRENT, HINC, HWEIGHT; P record RELATE 01: AGE

Cost sample: owners (tenure owned) and renters (tenure rented for cash) with cost > 0 and income > 0.
Burdened: cost share >= 30 percent; severe: >= 50 percent. Medians are weighted.
"""
import threading, argparse, hashlib, json, subprocess, sys, zipfile, re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw/research/R-22"
COMPACT = RAW / "compact"
ZIPS = RAW / "zips"
OUT = ROOT / "research/findings/R-22_table.csv"
MANIFEST = COMPACT / "manifest.json"
CURL = "/usr/bin/curl"
LOCK = threading.Lock()
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Safari/605.1.15"
AHS_BASE = "https://www2.census.gov/programs-surveys/ahs"
HVS_BASE = "https://www.census.gov/housing/hvs/data"
PUMS_BASE = "https://www2.census.gov/census_2000/datasets/PUMS/FivePercent"

AHS_FILES = {  # year -> (zip name, version)
    1985: "v2.0", 1987: "v2.0", 1989: "v2.0", 1991: "v2.0", 1993: "v2.0", 1995: "v2.1", 1997: "v2.0",
    1999: "v2.0", 2001: "v2.0", 2003: "v2.0", 2005: "v2.0", 2007: "v2.0", 2009: "v2.0", 2011: "v3.0",
    2013: "v2.0", 2015: "v3.1", 2017: "v3.1", 2019: "v1.1", 2021: "v1.0", 2023: "v1.1",
}
FIPS = {"Alabama": "01", "Alaska": "02", "Arizona": "04", "Arkansas": "05", "California": "06", "Colorado": "08",
        "Connecticut": "09", "Delaware": "10", "District_of_Columbia": "11", "Florida": "12", "Georgia": "13",
        "Hawaii": "15", "Idaho": "16", "Illinois": "17", "Indiana": "18", "Iowa": "19", "Kansas": "20",
        "Kentucky": "21", "Louisiana": "22", "Maine": "23", "Maryland": "24", "Massachusetts": "25",
        "Michigan": "26", "Minnesota": "27", "Mississippi": "28", "Missouri": "29", "Montana": "30",
        "Nebraska": "31", "Nevada": "32", "New_Hampshire": "33", "New_Jersey": "34", "New_Mexico": "35",
        "New_York": "36", "North_Carolina": "37", "North_Dakota": "38", "Ohio": "39", "Oklahoma": "40",
        "Oregon": "41", "Pennsylvania": "42", "Rhode_Island": "44", "South_Carolina": "45", "South_Dakota": "46",
        "Tennessee": "47", "Texas": "48", "Utah": "49", "Vermont": "50", "Virginia": "51", "Washington": "53",
        "West_Virginia": "54", "Wisconsin": "55", "Wyoming": "56"}

BANDS = {"30-39": (30, 39), "25-34": (25, 34), "under-35": (0, 34), "35-44": (35, 44)}
SOURCES = {
    "hvs12": "Census CPS/HVS Table 12 (annual household estimates by age of householder)",
    "hvs19": "Census CPS/HVS Table 19 (quarterly homeownership rate by age; annual = mean of 4 quarters)",
    "ahs": "American Housing Survey national public-use file",
    "pums2000": "Census 2000 5% PUMS",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def curl(url, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([CURL, "-sS", "-f", "-L", "-A", UA, "-o", str(dest), url], check=True)


def load_manifest():
    return json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}


def save_manifest(m):
    COMPACT.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(m, indent=1, sort_keys=True))


# ------------------------------------------------------------------ weighted statistics
def wmedian(x, w):
    x = np.asarray(x, float); w = np.asarray(w, float)
    if len(x) == 0 or w.sum() <= 0:
        return np.nan
    o = np.argsort(x, kind="stable")
    cw = np.cumsum(w[o])
    return float(x[o][np.searchsorted(cw, 0.5 * cw[-1])])


def measures(df, source, year, band, cost_note=""):
    """df columns: tenure_grp (own/rent/other), cost (monthly), income (annual), weight. Returns rows."""
    rows = []
    def add(m, v, n):
        rows.append({"year": year, "measure": m, "age_band": band, "value": v, "source": source, "n": int(n)})
    occ = df
    if len(occ) == 0:
        return rows
    w = occ.weight.to_numpy()
    own = (occ.tenure_grp == "own").to_numpy()
    add("share_owner_occupied", w[own].sum() / w.sum(), len(occ))
    c = occ[(occ.tenure_grp.isin(["own", "rent"])) & (occ.cost > 0) & (occ.income > 0)].copy()
    c["share"] = c.cost * 12 / c.income
    for name, sub in (("owners", c[c.tenure_grp == "own"]), ("renters", c[c.tenure_grp == "rent"]),
                      ("all_tenures", c)):
        if len(sub) == 0:
            continue
        sw = sub.weight.to_numpy()
        add(f"median_housing_cost_share_{name}", wmedian(sub.share, sw), len(sub))
        add(f"median_monthly_housing_cost_{name}", wmedian(sub.cost, sw), len(sub))
        add(f"median_household_income_{name}", wmedian(sub.income, sw), len(sub))
        add(f"share_cost_burdened_30plus_{name}", sw[(sub.share >= 0.30).to_numpy()].sum() / sw.sum(), len(sub))
        add(f"share_severely_burdened_50plus_{name}", sw[(sub.share >= 0.50).to_numpy()].sum() / sw.sum(), len(sub))
    add("weighted_households_in_band", w.sum(), len(occ))
    return rows


def all_bands(df, source, year):
    rows = []
    for band, (lo, hi) in BANDS.items():
        sub = df[(df.age >= lo) & (df.age <= hi)]
        rows += measures(sub, source, year, band)
    return rows


# ------------------------------------------------------------------ HVS
def stage_hvs():
    for name in ("histtab12", "histtab19"):
        f = RAW / f"{name}.xlsx"
        if not f.exists():
            curl(f"{HVS_BASE}/{name}.xlsx", f)
    # Table 12
    t = pd.read_excel(RAW / "histtab12.xlsx", header=None)
    lab = t[0].astype(str).str.replace(r"[.…]+", "", regex=True).str.strip()
    starts = [i for i in range(len(t)) if lab.iloc[i] == "Age of Householder"]
    starts.append(len(t))
    keep = {"Less than 25 years": "lt25", "25 to 29 years": "25-29", "30 to 34 years": "30-34",
            "35 to 39 years": "35-39", "40 to 44 years": "40-44", "Less than 35 years": "under-35",
            "35 to 44 years": "35-44", "United States, total": "total"}
    rows = []
    for a, b in zip(starts[:-1], starts[1:]):
        hdr = t.iloc[a]
        for c in range(1, t.shape[1], 2):
            m = re.match(r"^(19|20)\d\d", str(hdr[c]).strip())
            if not m:
                continue
            year = int(str(hdr[c]).strip()[:4])
            sub = t.iloc[a + 1:b]
            if str(sub.iloc[1, c + 1]).strip() != "Owner" and "Owner" not in sub.iloc[:3, c + 1].astype(str).tolist():
                raise RuntimeError(f"unexpected Table 12 layout at row {a}, col {c}")
            for i in range(a + 1, b):
                k = keep.get(lab.iloc[i])
                if k and pd.notna(t.iat[i, c]) and pd.notna(t.iat[i, c + 1]):
                    rows.append((year, k, float(t.iat[i, c]), float(t.iat[i, c + 1])))
    d = pd.DataFrame(rows, columns=["year", "grp", "total", "owner"])
    d = d.drop_duplicates(["year", "grp"], keep="last")
    p = d.pivot(index="year", columns="grp", values=["total", "owner"])
    out = []
    for y in p.index:
        def g(kind, k): return p[(kind, k)].get(y, np.nan)
        for band, ks in (("30-39", ["30-34", "35-39"]), ("under-35", ["under-35"]), ("35-44", ["35-44"]),
                         ("25-34", ["25-29", "30-34"])):
            tot = sum(g("total", k) for k in ks); own = sum(g("owner", k) for k in ks)
            if band == "under-35" and np.isnan(tot):
                tot = sum(g("total", k) for k in ["lt25", "25-29", "30-34"]); own = sum(g("owner", k) for k in ["lt25", "25-29", "30-34"])
            if np.isnan(tot) or tot == 0:
                continue
            out.append({"year": int(y), "measure": "share_owner_occupied", "age_band": band, "value": own / tot,
                        "source": "hvs12", "n": int(round(tot))})
    # Table 19: annual mean of quarters
    t19 = pd.read_excel(RAW / "histtab19.xlsx", header=None)
    year = None; q = {}
    for i in range(len(t19)):
        a = str(t19.iat[i, 0]).strip()
        mm = re.fullmatch(r"((?:19|20)\d\d)(?:\.0|r)?", a)  # "2002r" = revised based on the 2000 Census
        if mm:
            year = int(mm.group(1)); q[year] = []
        elif year and re.match(r"^[1-4](st|nd|rd|th)", a) and pd.notna(t19.iat[i, 2]):
            q[year].append((float(t19.iat[i, 2]), float(t19.iat[i, 3])))
    for y, v in q.items():
        if len(v) == 4:
            arr = np.array(v)
            out.append({"year": y, "measure": "share_owner_occupied", "age_band": "under-35",
                        "value": arr[:, 0].mean() / 100, "source": "hvs19", "n": 4})
            out.append({"year": y, "measure": "share_owner_occupied", "age_band": "35-44",
                        "value": arr[:, 1].mean() / 100, "source": "hvs19", "n": 4})
    df = pd.DataFrame(out).sort_values(["source", "age_band", "year"])
    COMPACT.mkdir(parents=True, exist_ok=True)
    df.to_parquet(COMPACT / "hvs.parquet")
    return df


# ------------------------------------------------------------------ AHS
def strip_q(s):
    return s.astype(str).str.strip().str.strip("'").str.strip()


def ahs_url(year):
    v = AHS_FILES[year]
    return f"{AHS_BASE}/{year}/AHS%20{year}%20National%20PUF%20{v}%20CSV.zip"


def ahs_extract(year, zpath):
    z = zipfile.ZipFile(zpath)
    names = z.namelist()
    if year <= 1995:
        fname = [n for n in names if n.lower().endswith(".csv")][0]
        cols = {"tenure": "TENURE", "age": "AGE1", "income": "ZINC2", "cost": "ZSMHC", "weight": "WEIGHT"}
        used = "TENURE, AGE1, ZINC2, ZSMHC, WEIGHT"
    elif year <= 1999:
        fname = "household.csv"; cols = {"tenure": "TENURE", "income": "ZINC2", "cost": "ZSMHC", "weight": "WEIGHT"}
        used = "household: TENURE, ZINC2, ZSMHC, WEIGHT; person: REL, AGE (householder REL 01 or 02)"
    elif year <= 2013:
        fname = "household.csv"
        cols = {"tenure": "TENURE", "age": "HHAGE", "income": "ZINC2", "cost": "ZSMHC", "weight": "WGT90GEO"}
        used = "TENURE, HHAGE, ZINC2, ZSMHC, WGT90GEO"
    else:
        fname = "household.csv"
        cols = {"tenure": "TENURE", "age": "HHAGE", "income": "HINCP", "cost": "TOTHCAMT", "weight": "WEIGHT"}
        used = "TENURE, HHAGE, HINCP, TOTHCAMT, WEIGHT"
    want = ["CONTROL"] + list(cols.values())
    with z.open(fname) as f:
        d = pd.read_csv(f, usecols=want, dtype=str, na_values=["."])
    out = pd.DataFrame({"control": strip_q(d.CONTROL)})
    for k, c in cols.items():
        out[k] = strip_q(d[c]) if k == "tenure" else pd.to_numeric(d[c], errors="coerce")
    if year in (1997, 1999):
        with z.open("person.csv") as f:
            p = pd.read_csv(f, usecols=["CONTROL", "REL", "AGE"], dtype=str)
        p = p[strip_q(p.REL).isin(["01", "02"])]  # 1997-99 codes: 01 householder with spouse present, 02 householder otherwise (spouse is 20)
        p = pd.DataFrame({"control": strip_q(p.CONTROL), "age": pd.to_numeric(p.AGE, errors="coerce")})
        out = out.merge(p.drop_duplicates("control"), on="control", how="left")
    out = out[out.tenure.isin(["1", "2", "3"]) & (out.weight > 0) & (out.age >= 15)]
    out["tenure_grp"] = out.tenure.map({"1": "own", "2": "rent", "3": "other"})
    # negative codes (-6, -9) are not-applicable / missing, not values
    for c in ("income", "cost"):
        out.loc[out[c] < 0, c] = np.nan
    out["income"] = out.income.fillna(0); out["cost"] = out.cost.fillna(0)
    return out[["tenure_grp", "age", "income", "cost", "weight"]].reset_index(drop=True), used


def stage_ahs(keep_zips=False, years=None):
    man = load_manifest()
    COMPACT.mkdir(parents=True, exist_ok=True)
    for year in sorted(AHS_FILES):
        if years and year not in years:
            continue
        cp = COMPACT / f"ahs_{year}.parquet"
        if cp.exists():
            continue
        z = ZIPS / f"ahs_{year}.zip"
        if not z.exists():
            curl(ahs_url(year), z)
        d, used = ahs_extract(year, z)
        d.to_parquet(cp)
        man[f"ahs_{year}"] = {"url": ahs_url(year).replace("%20", " "), "zip_sha256": sha256(z), "variables": used,
                              "zip_bytes": z.stat().st_size, "occupied_records": int(len(d)),
                              "weighted_occupied_households": float(d.weight.sum())}
        save_manifest(man)
        if not keep_zips:
            z.unlink()
        print("ahs", year, len(d), round(d.weight.sum() / 1e6, 2), "M weighted hh", flush=True)


def ahs_rows():
    rows = []
    for year in sorted(AHS_FILES):
        cp = COMPACT / f"ahs_{year}.parquet"
        if cp.exists():
            rows += all_bands(pd.read_parquet(cp), "ahs", year)
    return rows


# ------------------------------------------------------------------ PUMS 2000
def pums_state(name):
    fips = FIPS[name]
    cp = COMPACT / f"pums2000_{fips}.parquet"
    if cp.exists():
        return fips
    txt = RAW / "pums2000" / f"REVISEDPUMS5_{fips}.TXT"
    url = f"{PUMS_BASE}/{name}/REVISEDPUMS5_{fips}.TXT"
    curl(url, txt)
    sha = sha256(txt)
    s = pd.read_csv(txt, header=None, names=["l"], sep="\x1f", dtype=str, quoting=3, engine="c")["l"]
    rt = s.str[0]
    H = s[rt == "H"]; P = s[rt == "P"]
    h = pd.DataFrame({"serial": H.str[1:8], "weight": pd.to_numeric(H.str[101:105]),
                      "persons": pd.to_numeric(H.str[105:107]), "unittype": H.str[107:108],
                      "tenure": H.str[112:113], "smoc": pd.to_numeric(H.str[227:232]),
                      "grent": pd.to_numeric(H.str[236:240]), "hinc": pd.to_numeric(H.str[250:258])})
    p = P[P.str[16:18] == "01"]
    p = pd.DataFrame({"serial": p.str[1:8], "age": pd.to_numeric(p.str[24:26], errors="coerce")})
    m = h.merge(p.drop_duplicates("serial"), on="serial", how="inner")
    m = m[(m.unittype == "0") & m.tenure.isin(["1", "2", "3", "4"]) & (m.weight > 0)]
    m["tenure_grp"] = m.tenure.map({"1": "own", "2": "own", "3": "rent", "4": "other"})
    m["cost"] = np.where(m.tenure_grp == "own", m.smoc, np.where(m.tenure_grp == "rent", m.grent, 0))
    m["income"] = m.hinc
    m["fips"] = fips
    m[["fips", "tenure_grp", "age", "income", "cost", "weight"]].to_parquet(cp)
    with LOCK:
      man = load_manifest()
      man[f"pums2000_{fips}"] = {"url": url, "txt_sha256": sha, "txt_bytes": txt.stat().st_size,
                               "householders": int(len(m)), "weighted_households": float(m.weight.sum())}
      save_manifest(man)
    txt.unlink()
    return fips


def stage_pums(workers=3):
    COMPACT.mkdir(parents=True, exist_ok=True)
    # manifest writes race between threads; serialise by running download+parse in threads, manifest after
    todo = [n for n in FIPS if not (COMPACT / f"pums2000_{FIPS[n]}.parquet").exists()]
    with ThreadPoolExecutor(workers) as ex:
        for n, _ in zip(todo, ex.map(pums_state, todo)):
            print("pums2000", n, flush=True)


def pums_rows():
    fs = sorted(COMPACT.glob("pums2000_*.parquet"))
    if len(fs) < 51:
        print(f"WARNING: only {len(fs)} of 51 PUMS state extracts", file=sys.stderr)
    df = pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)
    return all_bands(df, "pums2000", 2000), len(fs)


# ------------------------------------------------------------------ validation
def stage_validate(table):
    res = {}
    # 1. AHS vs published AHS table: weighted occupied, owner-occupied (thousands) and median monthly housing cost
    for year, fn, url in ((2005, "AHS_2005_National_Tables.xls", f"{AHS_BASE}/2005/tables/AHS_2005_National_Tables.xls"),
                          (2013, "AHS_2013_National_Tables_v1.2.xls", f"{AHS_BASE}/2013/AHS_2013_National_Tables_v1.2.xls")):
        f = RAW / "published" / fn
        if not f.exists():
            curl(url, f)
        res[f"published_table_{year}"] = {"file": str(f.relative_to(ROOT)), "sha256": sha256(f), "url": url}
    # published values read from the tables (thousands of occupied units; 2005 also median monthly housing cost)
    t05 = pd.read_excel(RAW / "published/AHS_2005_National_Tables.xls", sheet_name="2-13", header=None)
    tot05 = t05[t05[0].astype(str).str.strip() == "Total"].iloc[0, 1:4].astype(float).tolist()
    med05 = t05[t05[0].astype(str).str.startswith("Median (excludes no cash rent)")].iloc[0, 1:4].astype(float).tolist()
    t13 = pd.read_excel(RAW / "published/AHS_2013_National_Tables_v1.2.xls", sheet_name="C-01-AO", header=None)
    tot13 = t13[t13[0].astype(str).str.strip() == "Total"].iloc[0, 1:4].astype(float).tolist()
    pub = {2005: {"table": "AHS 2005 Table 2-13 (sheet 2-13)", "occupied_owner_renter_thousands": tot05,
                  "median_monthly_housing_cost_all_owner_renter": med05,
                  "owner_median_monthly_cost_incl_all_mortgages_and_maintenance": float(
                      t05[t05[0].astype(str).str.startswith("Monthly costs including all mortgages")].iloc[0, 1])},
           2013: {"table": "AHS 2013 Table C-01-AO (sheet C-01-AO)", "occupied_owner_renter_thousands": tot13}}
    for year in (2005, 2013):
        d = pd.read_parquet(COMPACT / f"ahs_{year}.parquet")
        w = d.weight
        c = d[(d.tenure_grp.isin(["own", "rent"])) & (d.cost > 0)]
        comp = {"occupied_owner_renter_thousands": [float(w.sum() / 1e3), float(w[d.tenure_grp == "own"].sum() / 1e3),
                                                    float(w[d.tenure_grp != "own"].sum() / 1e3)]}  # renter incl. no cash rent, as published
        if year == 2005:
            comp["median_monthly_housing_cost_all_owner_renter"] = [
                wmedian(c.cost, c.weight), wmedian(c[c.tenure_grp == "own"].cost, c[c.tenure_grp == "own"].weight),
                wmedian(c[c.tenure_grp == "rent"].cost, c[c.tenure_grp == "rent"].weight)]
        res[f"ahs_vs_published_{year}"] = {"published": pub[year], "computed": comp}
    # 2. Table 19 / Table 12 vs ACS owner share 30-39 (R-20_table.csv)
    r20 = pd.read_csv(ROOT / "research/findings/R-20_table.csv")
    acs = r20[(r20.measure == "share_owner_occupied") & (r20.age_band == "30-39")]
    acs = acs[acs.year.between(2005, 2024)].set_index("year").value
    hv = table[(table.source == "hvs12") & (table.age_band == "30-39")].set_index("year").value
    ov = pd.DataFrame({"acs_30_39": acs, "hvs12_30_39": hv}).dropna()
    ov["diff_pp"] = (ov.hvs12_30_39 - ov.acs_30_39) * 100
    res["hvs12_vs_acs_30_39"] = ov.round(4).reset_index().to_dict("records")
    t19 = table[(table.source == "hvs19") & (table.age_band == "under-35")].set_index("year").value
    t12u = table[(table.source == "hvs12") & (table.age_band == "under-35")].set_index("year").value
    ov2 = pd.DataFrame({"hvs19_under35": t19, "hvs12_under35": t12u}).dropna()
    ov2["diff_pp"] = (ov2.hvs19_under35 - ov2.hvs12_under35) * 100
    res["hvs19_vs_hvs12_under35"] = ov2.round(4).reset_index().to_dict("records")
    # 3. AHS vs ACS (R-20) overlap, 30-39
    ahs = table[table.source == "ahs"]
    rows = []
    for meas in ("share_owner_occupied", "median_housing_cost_share_owners", "median_housing_cost_share_renters",
                 "median_housing_cost_share_all_tenures", "share_cost_burdened_30plus_owners"):
        a = r20[(r20.measure == meas) & (r20.age_band == "30-39")].set_index("year").value
        b = ahs[(ahs.measure == meas) & (ahs.age_band == "30-39")].set_index("year").value
        for y in sorted(set(a.index) & set(b.index)):
            rows.append({"measure": meas, "year": int(y), "acs": float(a[y]), "ahs": float(b[y]),
                         "diff_pp": float((b[y] - a[y]) * 100)})
    res["ahs_vs_acs_30_39"] = rows
    (COMPACT / "validation.json").write_text(json.dumps(res, indent=1, default=float))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="all", choices=["hvs", "ahs", "pums2000", "validate", "all"])
    ap.add_argument("--keep-zips", action="store_true")
    ap.add_argument("--years", default="")
    a = ap.parse_args()
    yrs = [int(x) for x in a.years.split(",") if x]
    st = a.stage
    if st in ("hvs", "all"):
        stage_hvs()
    if st in ("ahs", "all"):
        stage_ahs(a.keep_zips, yrs)
    if st in ("pums2000", "all"):
        stage_pums()
    if st == "all":
        hv = pd.read_parquet(COMPACT / "hvs.parquet")
        pr, nstates = pums_rows()
        table = pd.concat([hv, pd.DataFrame(ahs_rows()), pd.DataFrame(pr)], ignore_index=True)
        table = table[["year", "measure", "age_band", "value", "source", "n"]].sort_values(
            ["source", "measure", "age_band", "year"])
        OUT.parent.mkdir(parents=True, exist_ok=True)
        table.to_csv(OUT, index=False)
        print("wrote", OUT, len(table), "rows; pums states", nstates)
        stage_validate(table)
    elif st == "validate":
        table = pd.read_csv(OUT)
        stage_validate(table)


if __name__ == "__main__":
    main()
