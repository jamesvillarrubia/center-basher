#!/usr/bin/env python3
"""R-23: earners and work hours in families with young children.

Downloads (skipped when present) via r23_download.py, parses every file under
data/raw/research/R-23/, writes research/findings/R-23_table.csv.
Run: /opt/homebrew/anaconda3/bin/python tools/research/r23_earners.py
"""
import csv, html, json, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r23_download as dl  # noqa: E402
import openpyxl  # noqa: E402

RAW, ROOT = dl.RAW, dl.ROOT
OUT = ROOT / "research/findings/R-23_table.csv"
ROWS = []  # (year, measure, group, value, unit, source)


def F(x):
    return float(x) if isinstance(x, (int, float)) else None


def add(year, measure, group, value, unit, source):
    if value is None:
        return
    ROWS.append((year, measure, group, value, unit, source))


def num(tok):
    tok = tok.strip().replace(",", "")
    if re.fullmatch(r"-?\d+(\.\d+)?", tok):
        return float(tok)
    return None


def clean(x):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]*>", "", x))).strip()


# ---------- BLS Women's databook 2022 (tables embedded in the page) ----------
def html_table(s, tid):
    t = re.search(r'<table[^>]*id="%s".*?</table>' % re.escape(tid), s, re.S).group(0)
    return [[clean(c) for c in re.findall(r"<t[hd].*?</t[hd]>", r, re.S)]
            for r in re.findall(r"<tr.*?</tr>", t, re.S)]


def parse_databook():
    s = (RAW / "womens_databook_2022_home.html").read_text(encoding="utf8", errors="ignore")
    src = "BLS Women in the labor force: a databook (2022 ed.), "
    sect = None
    for r in html_table(s, "wd_table72021.html"):
        if len(r) == 2 and r[0].startswith("With"):
            sect = r[0]
        elif sect and len(r) == 6 and re.fullmatch(r"\d{4}", r[0]):
            y = int(r[0])
            add(y, "women_lf_participation_rate", sect, num(r[2]), "percent of women in group", src + "Table 7")
            add(y, "women_civilian_labor_force", sect, num(r[1]), "thousands", src + "Table 7")
            add(y, "women_employed", sect, num(r[3]), "thousands", src + "Table 7")
            add(y, "women_unemployment_rate", sect, num(r[5]), "percent of labor force", src + "Table 7")
    cols = ["total_pct", "no_earners", "one_earner_total", "one_earner_husband_only", "one_earner_wife_only",
            "one_earner_other_member", "two_plus_earners_total", "two_plus_husband_and_wife",
            "two_plus_husband_and_other", "two_plus_wife_and_other", "two_plus_neither_spouse"]
    for r in html_table(s, "wd_table24b2021.html"):
        if len(r) == 12 and re.fullmatch(r"\d{4}", r[0]):
            for c, v in zip(cols[1:], r[2:]):
                add(int(r[0]), "married_couple_families_by_earners_" + c, "all opposite-sex married-couple families",
                    num(v), "percent of married-couple families", src + "Table 24B")
    for r in html_table(s, "wd_table252021.html"):
        if len(r) == 2 and re.fullmatch(r"\d{4}", r[0]):
            add(int(r[0]), "wife_earnings_share_of_family_income_median", "wives with earnings in married-couple families",
                num(r[1]), "median percent", src + "Table 25")


# ---------- BLS Employment Characteristics of Families (archived releases) ----------
def famee_lines(s, title_re):
    """Return [(label, [numbers])] for the table whose title matches title_re."""
    tn = re.match(r"Table (\d+)", title_re.replace("\\", "")).group(1)
    start = None
    for m in re.finditer(title_re, s):
        if re.search(r"WITH OWN CHILDREN|Characteristic", s[m.start(): m.start() + 4000]):
            start = m.start()
            break
    if start is None:
        return []
    body = s[start:]
    nxt = re.search(r"Table (?!%s\b)\d+\.\s" % tn, body[20:])
    body = body[: nxt.start() + 20] if nxt else body
    if not re.search(r"\.{4,}", body[:6000]):
        out = []
        for r in re.findall(r"<tr.*?</tr>", body, re.S | re.I):
            c = [clean(x) for x in re.findall(r"<t[hd].*?</t[hd]>", r, re.S | re.I)]
            if c:
                out.append((c[0], [num(x) if num(x) is not None else x for x in c[1:]]))
        return out
    out = []
    for line in html.unescape(re.sub(r"<[^>]*>", "", body)).splitlines():
        line = line.rstrip()
        if not line.strip():
            continue
        toks = line.split()
        if toks and re.fullmatch(r"\d{4}", toks[0]) and "Change" in toks:
            toks = [t for t in toks if t != "Change"]
        vals = []
        while toks and (num(toks[-1]) is not None or toks[-1] in ("-", "(2)", "(3)")):
            t = toks.pop()
            vals.insert(0, num(t) if num(t) is not None else t)
        label = re.sub(r"\.{2,}.*", "", " ".join(toks)).strip()
        out.append((label, vals))
    return out


def norm_label(l):
    l = re.sub(r"\(\d\)", "", l).strip(" .:").lower()
    return re.sub(r"\s+", " ", l)


def parse_famee_t04(path):
    s = path.read_text(encoding="latin1")
    lines = famee_lines(s, r"Table 4\.\s+Families with own children")
    years = None
    sect, ftype, pending = None, None, ""
    src = f"BLS Employment Characteristics of Families, Table 4 ({path.name})"
    meas = {"total": "total", "parent(s) employed": "parents_employed", "no parent employed": "no_parent_employed",
            "mother employed": "mother_employed", "both parents employed": "both_parents_employed",
            "mother employed, not father": "mother_employed_not_father",
            "father employed, not mother": "father_employed_not_mother",
            "only one parent employed": "only_one_parent_employed", "neither parent employed": "neither_parent_employed",
            "mother not employed": "mother_not_employed", "father employed": "father_employed",
            "father not employed": "father_not_employed"}
    for label, vals in lines:
        nl = norm_label(label)
        nums_ = [v for v in vals if isinstance(v, float)]
        if not nums_ and not years and False:
            continue
        cand = ([float(nl)] if re.fullmatch(r"\d{4}", nl) else []) + nums_
        if (nl == "" or re.fullmatch(r"\d{4}", nl)) and len(cand) in (2, 4) and all(1990 <= v <= 2030 for v in cand):
            years = [int(cand[0]), int(cand[1])]
            continue
        if not nums_:
            if nl.startswith("with own children") or pending:
                pending = (pending + " " + nl).strip()
                if "years" in pending and (pending.endswith("years") or "none younger" in pending):
                    sect, pending = pending, ""
                    ftype = None
                if "none younger" in pending:
                    sect, pending = pending, ""
                    ftype = None
                continue
            if "married" in nl and "couple" in nl:
                ftype = "opposite_sex_married_couple" if nl.startswith("opposite") else "married_couple"
                continue
            if nl.startswith("families maintained by"):
                ftype = "maintained_by_mother" if ("mother" in nl or "women" in nl) else "maintained_by_father"
                continue
            continue
        if years is None or sect is None:
            continue
        if "married" in nl and "couple" in nl:  # pre-2020 pre-format: label row carries the total
            ftype = "opposite_sex_married_couple" if nl.startswith("opposite") else "married_couple"
            key = "total"
        elif nl.startswith("families maintained by"):
            ftype = "maintained_by_mother" if ("mother" in nl or "women" in nl) else "maintained_by_father"
            key = "total"
        elif nl.startswith("total") and ftype is None:
            key = "total"
            ft = "all_families"
        else:
            key = meas.get(nl)
        if key is None:
            continue
        ft = ftype or "all_families"
        if nl.startswith("total families"):
            ft, key = "all_families", "total"
        if len(nums_) == 5:  # 1995-96 release carries a "Change" column
            nums_ = nums_[:2] + nums_[3:]
        if len(nums_) < 4:
            continue
        grp = f"{re.sub('with own children ', 'own children ', sect)} | {ft}"
        for i, y in enumerate(years):
            add(y, f"famee_t04_{key}_thousands", grp, nums_[i], "thousands of families", src)
            add(y, f"famee_t04_{key}_pct", grp, nums_[2 + i], "percent distribution", src)


def parse_famee_t05(path):
    s = path.read_text(encoding="latin1")
    lines = famee_lines(s, r"Table 5\.\s+Employment status of the population")
    src = f"BLS Employment Characteristics of Families, Table 5 ({path.name})"
    fields = {"civilian noninstitutional population": "population_thousands", "civilian labor force": "labor_force_thousands",
              "participation rate": "lf_participation_rate_pct", "employed": "employed_thousands",
              "full-time workers": "full_time_thousands", "part-time workers": "part_time_thousands",
              "employment-population ratio": "employment_population_ratio_pct", "unemployed": "unemployed_thousands",
              "unemployment rate": "unemployment_rate_pct"}
    years, sect, sub, pending = None, None, "all marital statuses", ""
    for label, vals in lines:
        nl = norm_label(label)
        cand = [x for x in ([label] + list(vals)) if re.fullmatch(r"\d{4}(\.0)?", str(x).strip())]
        if cand and nl in ("characteristic", "") or (cand and re.fullmatch(r"\d{4}", nl)):
            ys = [int(float(x)) for x in cand if 1990 <= float(x) <= 2030]
            if len(ys) == 2:
                years = ys
                continue
        nums_ = [v for v in vals if isinstance(v, float)]
        if not nums_:
            if re.match(r"with (no )?own children", nl) or pending:
                pending = (pending + " " + nl).strip()
                if "none younger" in pending or (pending.endswith("years") and pending.startswith("with")):
                    sect, pending, sub = pending, "", "all marital statuses"
                continue
            if sect and ("married" in nl or "marital" in nl):
                sub = nl
            continue
        key = fields.get(re.sub(r"\(\d\)", "", nl).strip())
        if key and years and sect and len(nums_) == 6:
            for yi, y in enumerate(years):
                for si, sex in enumerate(["total", "men", "women"]):
                    add(y, f"famee_t05_{key}", f"{sect} | {sub} | {sex}", nums_[yi * 3 + si],
                        "percent" if "pct" in key else "thousands", src)


# ---------- Census historical income tables ----------
def parse_census():
    def sheet(fn):
        ws = openpyxl.load_workbook(RAW / fn, read_only=True).worksheets[0]
        return list(ws.iter_rows(values_only=True))

    def yr(c):
        if isinstance(c, (int, float)):
            return int(c), ""
        m = re.match(r"(\d{4})(?: \((\d+)\))?", str(c or ""))
        return (int(m.group(1)), m.group(2) or "") if m else (None, "")

    rows = sheet("f10ar.xlsx")
    sec = []
    for r in rows:
        v = [c for c in r if c is not None]
        if len(v) == 1 and isinstance(v[0], str) and len(v[0]) < 80:
            sec = ([v[0]] if v[0] in ("All Families", "Married-Couple Families", "Female Householder, No Spouse Present",
                                       "Male Householder, No Spouse Present") else sec[:1] + [v[0]])
            continue
        y, fn_ = yr(r[0])
        if y and sec and sec[0] == "Married-Couple Families" and len(sec) > 1 and sec[1] == "One or More Children Under 18 Years Old" and len(v) >= 6:
            g = "married-couple families with 1+ children under 18" + (f" [fn {fn_}]" if fn_ else "")
            src = "Census CPS ASEC Table F-10 (f10ar.xlsx)"
            add(y, "census_f10_families_thousands", g, F(r[1]), "thousands", src)
            add(y, "census_f10_median_income_current", g, F(r[2]), "current dollars", src)
            add(y, "census_f10_median_income_2025usd", g, F(r[3]), "2025 dollars", src)
    rows = sheet("f12ar.xlsx")
    sec = None
    for r in rows:
        v = [c for c in r if c is not None]
        if len(v) == 1 and isinstance(v[0], str) and v[0].endswith(("Earners", "Earner", "Families", "More")):
            sec = v[0]
            continue
        y, fn_ = yr(r[0])
        if y and sec and len(v) >= 6:
            g = f"all families, {sec.lower()}" + (f" [fn {fn_}]" if fn_ else "")
            src = "Census CPS ASEC Table F-12 (f12ar.xlsx)"
            add(y, "census_f12_families_thousands", g, F(r[1]), "thousands", src)
            add(y, "census_f12_median_income_current", g, F(r[2]), "current dollars", src)
            add(y, "census_f12_median_income_2025usd", g, F(r[3]), "2025 dollars", src)
    for r in sheet("f22.xlsx"):
        y, fn_ = yr(r[0])
        if y and isinstance(r[1], (int, float)) and len(r) >= 5 and isinstance(r[4], (int, float)):
            g = "opposite-sex married-couple families" + (f" [fn {fn_}]" if fn_ else "")
            src = "Census CPS ASEC Table F-22 (f22.xlsx)"
            add(y, "census_f22_married_couple_families_thousands", g, F(r[1]), "thousands", src)
            add(y, "census_f22_both_spouses_with_earnings_thousands", g, F(r[2]), "thousands", src)
            add(y, "census_f22_wife_earns_more_thousands", g, F(r[3]), "thousands", src)
            add(y, "census_f22_wife_earns_more_pct", g, F(r[4]), "percent of married-couple families", src)


# ---------- Brookings (Sawhill & Guyot 2020) text values ----------
def parse_brookings():
    txt = subprocess.run(["/usr/local/bin/pdftotext", "-layout", str(RAW / "brookings_time_squeeze_2020.pdf"), "-"],
                         capture_output=True).stdout.decode("utf8", "ignore")
    flat = re.sub(r"\s+", " ", txt)
    src = "Brookings, The Middle-Class Time Squeeze (2020), p.17-18 text"
    m = re.search(r"worked a combined ([\d,]+) hours annually in (\d{4}), an increase of more than (\d+) hours", flat)
    if m:
        add(int(m.group(2)), "combined_annual_hours_married_couple_with_children", "middle-class, prime-age, all couples (dual+single earner)",
            num(m.group(1)), "hours per year", src)
        add(int(m.group(2)), "combined_hours_increase_since_1975_lower_bound", "middle-class married couples with children",
            num(m.group(3)), "hours (text says 'more than')", src)
    m = re.search(r"dual-earner couples alone, the average couple worked nearly ([\d,]+) hours per year in (\d{4})", flat)
    if m:
        add(int(m.group(2)), "combined_annual_hours_dual_earner_couple_with_children_upper_bound", "middle-class dual-earner couples",
            num(m.group(1)), "hours per year ('nearly')", src)
    m = re.search(r"dual earners rose from about half to (\d+)% over four decades", flat)
    if m:
        add(2018, "dual_earner_share_middle_class_couples_with_children", "middle-class prime-age married couples with children",
            num(m.group(1)), "percent (text; 1975 start 'about half')", src)


def main():
    dl.download_all()
    parse_databook()
    for p in sorted(RAW.glob("famee_t04_*.html")):
        parse_famee_t04(p)
    for p in sorted(RAW.glob("famee_t05_*.html")):
        parse_famee_t05(p)
    parse_census()
    parse_brookings()
    # de-duplicate identical records, keep conflicting ones (different source) visible
    seen, out = set(), []
    for r in ROWS:
        k = (r[0], r[1], r[2], r[3], r[4])
        if k not in seen:
            seen.add(k)
            out.append(r)
    out.sort(key=lambda r: (r[1], r[2], r[0], r[5]))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["year", "measure", "group", "value", "unit", "source"])
        w.writerows(out)
    print(len(out), "rows ->", OUT)


if __name__ == "__main__":
    main()
