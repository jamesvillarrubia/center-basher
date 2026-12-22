#!/usr/bin/env python3
"""R-27: unpaid household work of young parents (ATUS microdata) and OEWS replacement wages.

Run: /opt/homebrew/anaconda3/bin/python -I tools/research/r27_home_production.py
Downloads (via Wayback raw captures, because bls.gov returns 403 to scripts) into
data/raw/research/R-27/, then writes research/findings/R-27_table.csv and
data/raw/research/R-27/manifest.json (urls, sha256, failures).
Pre-2003 (Bianchi et al. via Pew) and BEA figures are recorded by hand in R-27.json with page cites; not here.
"""
import gzip, hashlib, io, json, re, sys, time, urllib.request, zipfile
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw/research/R-27"
OUT = ROOT / "research/findings/R-27_table.csv"
WB = "https://web.archive.org/web/{ts}id_/{url}"
RETRIEVED = time.strftime("%Y-%m-%d")
manifest = {"files": [], "failures": []}


def fetch(url, dest, ts="2025"):
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists() or dest.stat().st_size == 0:
        req = urllib.request.Request(WB.format(ts=ts, url=url), headers={"User-Agent": "Mozilla/5.0 research-client"})
        with urllib.request.urlopen(req, timeout=120) as r:
            data = r.read()
        if data[:2] == b"\x1f\x8b":
            data = gzip.decompress(data)
        dest.write_bytes(data)
    sha = hashlib.sha256(dest.read_bytes()).hexdigest()
    manifest["files"].append({"file": str(dest.relative_to(ROOT)), "url": url, "sha256": sha, "retrieved": RETRIEVED})
    return dest


# ---------------------------------------------------------------- ATUS
def atus():
    xdir = RAW / "x"
    for name in ("atussum", "atusresp"):
        z = fetch(f"https://www.bls.gov/tus/datafiles/{name}-0324.zip", RAW / f"{name}-0324.zip")
        zipfile.ZipFile(z).extractall(xdir)
    s = pd.read_csv(xdir / "atussum_0324.dat")
    keep = ["TUCASEID", "TUYEAR", "TEAGE", "TESEX", "TRYHHCHILD", "TRSPPRES", "TUFNWGTP"]
    hh = [c for c in s.columns if c.startswith("t02")]  # household activities (all of tier 02)
    cc = [c for c in s.columns if re.match(r"t030[123]\d\d$", c)]  # caring for/helping household children
    s["hh_min"] = s[hh].sum(axis=1)
    s["cc_min"] = s[cc].sum(axis=1)
    s["both_min"] = s.hh_min + s.cc_min
    base = (s.TRYHHCHILD >= 0)
    groups = {
        "parents_25_44_youngest_u6": base & s.TEAGE.between(25, 44) & (s.TRYHHCHILD <= 5),
        "partnered_parents_25_44_youngest_u6": base & s.TEAGE.between(25, 44) & (s.TRYHHCHILD <= 5) & s.TRSPPRES.isin([1, 2]),
        "parents_30_40_youngest_u6": base & s.TEAGE.between(30, 40) & (s.TRYHHCHILD <= 5),
        "parents_25_44_youngest_u18": base & s.TEAGE.between(25, 44),
        "married_spouse_present_all_ages_youngest_u6": base & (s.TRYHHCHILD <= 5) & (s.TRSPPRES == 1),
        "married_spouse_present_all_ages_youngest_u18": base & (s.TRSPPRES == 1),
    }
    desc = ("ATUS 2003-2024 atussum; weight TUFNWGTP; hours/week = mean minutes/day*7/60; household activities = "
            "sum of t02xxxx; childcare = sum of t0301xx+t0302xx+t0303xx (household children, primary activity)")
    rows = []
    for g, m in groups.items():
        for sexname, sx in (("fathers", 1), ("mothers", 2)):
            sub = s[m & (s.TESEX == sx)]
            for yr, d in sub.groupby("TUYEAR"):
                w = d.TUFNWGTP
                for meas, col in (("household_activities_hours_per_week", "hh_min"),
                                  ("childcare_hh_children_hours_per_week", "cc_min"),
                                  ("household_plus_childcare_hours_per_week", "both_min")):
                    rows.append(dict(year=int(yr), measure=meas, group=f"{g}|{sexname}",
                                     value=round((d[col] * w).sum() / w.sum() * 7 / 60, 3), unit="hours per week",
                                     n=len(d), source=desc))
    t = pd.DataFrame(rows)
    # couple sum (mother mean + father mean), partnered group only: approximation of per-household hours
    p = t[t.group.str.startswith("partnered_parents_25_44_youngest_u6")].copy()
    p["sex"] = p.group.str.split("|").str[1]
    piv = p.pivot_table(index=["year", "measure"], columns="sex", values="value").reset_index()
    cs = pd.DataFrame(dict(year=piv.year, measure=piv.measure.str.replace("_hours_per_week", "_couple_sum_hours_per_week"),
                           group="partnered_parents_25_44_youngest_u6|mother_mean_plus_father_mean",
                           value=(piv.mothers + piv.fathers).round(3), unit="hours per week", n=pd.NA,
                           source="derived: sum of weighted means for mothers and fathers (different respondents, not matched couples)"))
    return pd.concat([t, cs], ignore_index=True)


# ---------------------------------------------------------------- OEWS
def oews():
    rows = []
    socs = {"childcare_workers_39-9011": "399011", "maids_housekeeping_cleaners_37-2012": "372012"}
    for y in range(2003, 2024):
        for meas, soc in socs.items():
            urls = [f"https://www.bls.gov/oes/{y}/may/oes{soc}.htm"]
            ok = False
            for u in urls:
                try:
                    f = fetch(u, RAW / f"oes/{y}_{soc}.htm", ts=str(y + 1))
                    txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", f.read_text(errors="ignore")))
                    m = re.search(r"Hourly Wage \$ ?([\d,.]+) \$ ?([\d,.]+) \$ ?([\d,.]+) \$ ?([\d,.]+) \$ ?([\d,.]+)", txt)
                    if m:
                        rows.append(dict(year=y, measure=f"oews_median_hourly_wage_{meas}", group="national",
                                         value=float(m.group(3).replace(",", "")), unit="dollars per hour", n=pd.NA,
                                         source=u + " (Wayback raw capture)"))
                        ok = True
                        break
                    manifest["failures"].append(f"{y} {soc}: percentile row not parsed from {u}")
                except Exception as e:  # noqa: BLE001
                    manifest["failures"].append(f"{y} {soc}: {type(e).__name__} {u}")
    # May 2024: the per-occupation page capture has no wage table; use the national data file
    z = fetch("https://www.bls.gov/oes/special-requests/oesm24nat.zip", RAW / "oes24/oesm24nat.zip", ts="2026")
    zf = zipfile.ZipFile(z)
    name = [n for n in zf.namelist() if n.lower().endswith(".xlsx") and "nat" in n.lower()][0]
    x = pd.read_excel(io.BytesIO(zf.read(name)), dtype=str)
    x = x[x.O_GROUP == "detailed"] if "O_GROUP" in x else x
    for meas, soc in (("childcare_workers_39-9011", "39-9011"), ("maids_housekeeping_cleaners_37-2012", "37-2012")):
        v = x[x.OCC_CODE == soc].iloc[0]
        rows.append(dict(year=2024, measure=f"oews_median_hourly_wage_{meas}", group="national",
                         value=float(v["H_MEDIAN"]), unit="dollars per hour", n=pd.NA,
                         source="oesm24nat.zip " + name + " (Wayback raw capture)"))
    return pd.DataFrame(rows)


def check_vs_published():
    """Replicate BLS Table A-6A (2015-19, married mothers/fathers, own household child <18, employed full time)."""
    s = pd.read_csv(RAW / "x/atussum_0324.dat")
    s = s[s.TUYEAR.between(2015, 2019) & (s.TRSPPRES == 1) & (s.TRYHHCHILD >= 0) & (s.TRDPFTPT == 1)]
    hh = [c for c in s.columns if c.startswith("t02")]
    cc = [c for c in s.columns if re.match(r"t030[123]\d\d$", c)]
    out = {}
    for sx, lab in ((2, "married_mothers_ft"), (1, "married_fathers_ft")):
        d = s[s.TESEX == sx]
        w = d.TUFNWGTP
        out[lab] = {"household_activities_hours_per_day": round(float((d[hh].sum(axis=1) * w).sum() / w.sum() / 60), 2),
                    "caring_hh_children_hours_per_day": round(float((d[cc].sum(axis=1) * w).sum() / w.sum() / 60), 2),
                    "published_A6A": {"household_activities": 1.87 if sx == 2 else 1.23, "caring_hh_children": 1.37 if sx == 2 else 0.88}}
    manifest["check_vs_A6A_2015_19"] = out
    return out


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    df = pd.concat([atus(), oews()], ignore_index=True)
    df.to_csv(OUT, index=False)
    print(check_vs_published())
    (RAW / "manifest.json").write_text(json.dumps(manifest, indent=1))
    print(len(df), "rows ->", OUT)
    print("failures:", len(manifest["failures"]))
