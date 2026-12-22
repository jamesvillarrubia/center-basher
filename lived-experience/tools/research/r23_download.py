#!/usr/bin/env python3
"""R-23 downloads (idempotent). Imported by r23_earners.py."""
import json, re, subprocess, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw/research/R-23"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
CURL = "/usr/bin/curl"
CENSUS = "https://www2.census.gov/programs-surveys/cps/tables/time-series/historical-income-families"
CENSUS_FILES = ["f10ar", "f12ar", "f22"]
BROOKINGS = "https://www.brookings.edu/wp-content/uploads/2020/08/The-Middle-Class-Time-Squeeze_08.18.2020.pdf"
DATABOOK = "https://web.archive.org/web/20250101id_/https://www.bls.gov/opub/reports/womens-databook/2022/home.htm"
# bls.gov returns 403 to curl; the Wayback Machine copies of the same pages are used instead.
FAMEE_TABLES = ["t04", "t05"]
FAMEE_YEARS = range(2000, 2027)
FAMEE_T05_LATEST = ["20251220", "20231127"]


def fetch(url, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([CURL, "-sL", "--compressed", "-A", UA, "-o", str(out), "-w",
                        "%{http_code} %{url_effective}", url], capture_output=True, text=True)
    code, _, eff = r.stdout.partition(" ")
    if code != "200":
        out.unlink(missing_ok=True)
        return None
    return eff


def download_all():
    for f in CENSUS_FILES:
        p = RAW / f"{f}.xlsx"
        if not p.exists():
            fetch(f"{CENSUS}/{f}.xlsx", p)
    p = RAW / "brookings_time_squeeze_2020.pdf"
    if not p.exists():
        fetch(BROOKINGS, p)
    p = RAW / "womens_databook_2022_home.html"
    if not p.exists():
        fetch(DATABOOK, p)
    p = RAW / "famee_t04_19980120020805.html"  # 1995-96 release (stats.bls.gov host, Wayback copy)
    if not p.exists():
        fetch("https://web.archive.org/web/19980120020805id_/http://stats.bls.gov:80/news.release/famee.t04.htm", p)
    mp = RAW / "famee_manifest.json"
    man = json.loads(mp.read_text()) if mp.exists() else {}
    for ts in FAMEE_T05_LATEST:
        key = f"t05_{ts}"
        if key not in man or not (RAW / man[key]).exists():
            tmp = RAW / "_tmp_t05.html"
            eff = fetch(f"https://web.archive.org/web/{ts}id_/https://www.bls.gov/news.release/famee.t05.htm", tmp)
            m2 = re.search(r"/web/(\d{14})id_/", eff or "")
            if m2:
                name = f"famee_t05_{m2.group(1)}.html"
                tmp.rename(RAW / name)
                man[key] = name
                mp.write_text(json.dumps(man, indent=1, sort_keys=True))
    for t in FAMEE_TABLES:
        for y in FAMEE_YEARS:
            key = f"{t}_{y}"
            if key in man and (RAW / man[key]).exists():
                continue
            tmp = RAW / f"_tmp_{key}.html"
            eff = fetch(f"https://web.archive.org/web/{y}1215id_/https://www.bls.gov/news.release/famee.{t}.htm", tmp)
            if not eff:
                continue
            m = re.search(r"/web/(\d{14})id_/", eff)
            if not m:
                tmp.unlink(missing_ok=True)
                continue
            name = f"famee_{t}_{m.group(1)}.html"
            tmp.rename(RAW / name)
            man[key] = name
            mp.write_text(json.dumps(man, indent=1, sort_keys=True))
            time.sleep(0.5)


if __name__ == "__main__":
    download_all()
