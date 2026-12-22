#!/opt/homebrew/anaconda3/bin/python
"""R-07 follow-up: CDC WONDER D158 (UCD 2018-2024, Single Race), national, ages 25-54
(ten-year groups 25-34, 35-44, 45-54), age-adjusted rate per 100,000 by year.
Run: /opt/homebrew/anaconda3/bin/python tools/research/r07_wonder_d158.py
Writes request/response under data/raw/research/R-07/d158/ and research/findings/R-07_d158.csv.
WONDER requires >= 15 s between API requests.
"""
import csv, hashlib, re, sys, time
from pathlib import Path
from xml.sax.saxutils import escape
import requests

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw/research/R-07/d158"
OUT = ROOT / "research/findings/R-07_d158.csv"
URL = "https://wonder.cdc.gov/controller/datarequest/D158"
D = "D158"
CAUSES = {
    "allcause": ("wonder_d158_aar_25_54_allcause", None),
    "drug_overdose": ("wonder_d158_aar_25_54_drug_overdose",
        ["X40", "X41", "X42", "X43", "X44", "X60", "X61", "X62", "X63", "X64", "X85",
         "Y10", "Y11", "Y12", "Y13", "Y14"]),
    "suicide": ("wonder_d158_aar_25_54_suicide", ["X60-X84", "Y87.0", "U03"]),
}


def p(name, *values):
    vals = "".join(f"<value>{escape(v)}</value>" for v in values) or "<value></value>"
    return f"<parameter><name>{escape(name)}</name>{vals}</parameter>"


def build(title, codes):
    us = "*All* (The United States)"
    ps = [p("accept_datause_restrictions", "true"), p("B_1", f"{D}.V1-level1")]
    ps += [p(f"B_{i}", "*None*") for i in (2, 3, 4, 5)]
    ps += [p(f"M_{i}", f"{D}.M{i}") for i in (1, 2, 3)]
    allv = codes or ["*All*"]
    ps += [p(f"F_{D}.V1", "*All*"), p(f"F_{D}.V2", *allv), p(f"F_{D}.V25", "*All*")]
    for v in (9, 10, 27, 30, 31):
        ps += [p(f"F_{D}.V{v}", "*All*"), p(f"I_{D}.V{v}", us)]
    ps += [p(f"I_{D}.V1", "*All*"), p(f"I_{D}.V2", *allv), p(f"I_{D}.V25", "*All*")]
    for v in (1, 2, 9, 10, 25, 27, 30, 31):
        ps.append(p(f"O_V{v}_fmode", "freg"))
    ps += [p("O_aar", "aar_std"), p("O_aar_pop", "0000"), p("O_age", f"{D}.V5"),
           p("O_javascript", "on"), p("O_location", f"{D}.V9"), p("O_precision", "2"),
           p("O_race", f"{D}.V42"), p("O_rate_per", "100000"), p("O_show_totals", "false"),
           p("O_timeout", "300"), p("O_title", title), p("O_ucd", f"{D}.V2"),
           p("O_urban", f"{D}.V19")]
    for v in (11, 12, 17, 18, 19, 20, 21, 22, 23, 24, 4, 42, 43, 44, 45, 51, 52, 7):
        ps.append(p(f"V_{D}.V{v}", "*All*"))
    ps += [p(f"V_{D}.V5", "25-34", "35-44", "45-54"), p(f"V_{D}.V6", "00"),
           p(f"V_{D}.V1", ""), p(f"V_{D}.V2", *(codes or [""])), p(f"V_{D}.V25", "")]
    for v in (9, 10, 27, 30, 31):
        ps.append(p(f"V_{D}.V{v}", ""))
    ps += [p("action-Send", "Send"), p("stage", "request")]
    return "<request-parameters>\n" + "\n".join(ps) + "\n</request-parameters>\n"


def num(s):
    s = s.replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None


def parse(xml):
    rows = []
    for r in re.findall(r"<r>(.*?)</r>", xml, re.S):
        cells = re.findall(r'<c (?:l|v)="([^"]*)"', r)
        if len(cells) >= 5 and re.fullmatch(r"\d{4}", cells[0].strip()):
            rows.append(cells[:5])
    return rows


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    out = []
    for i, (key, (measure, codes)) in enumerate(CAUSES.items()):
        xml = build(f"R-07 D158 {key}", codes)
        (RAW / f"{key}.xml").write_text(xml)
        if i:
            time.sleep(16)
        resp = requests.post(URL, data={"request_xml": xml, "accept_datause_restrictions": "true"},
                             timeout=300)
        (RAW / f"{key}.resp.xml").write_text(resp.text)
        rows = parse(resp.text)
        if not rows:
            msgs = re.findall(r"<message>(.*?)</message>", resp.text, re.S)
            print(f"{key}: no rows; HTTP {resp.status_code}; messages: {msgs[:3]}", file=sys.stderr)
            continue
        for y, deaths, pop, crude, aar in rows:
            out.append([measure, y.strip(), deaths.replace(",", ""), pop.replace(",", ""), crude, aar])
        print(f"{key}: {len(rows)} rows ({rows[0][0]}-{rows[-1][0]}), sha256 "
              f"{hashlib.sha256(resp.content).hexdigest()[:12]}")
    with OUT.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["measure", "year", "deaths", "population", "crude_rate", "age_adjusted_rate"])
        w.writerows(out)
    print(f"wrote {len(out)} rows to {OUT}")


if __name__ == "__main__":
    main()
