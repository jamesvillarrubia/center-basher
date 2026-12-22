"""Cohort redesign and R-18 merge (2026-12-07), decided by the author in this session:

- Grade birth cohorts over ages 30-39, plus a matched ages 30-34 window,
  against the 1960 and 1970 cohorts (replaces single baseline years).
- A subject needs two graded rows for a letter (MISTAKES.md 2026-12-07).
- S1 (all-ages debt service) and S3 (net worth incl. retirement and home equity)
  become context rows; accessible net worth from SCF microdata (R-18) replaces S3.

Review of R-18 before merge: the script tools/research/r18_scf_accessible.py was
rerun by the parent session and produced a byte-identical R-18_table.csv; its
under-35 median NETWORTH matches SCF Table 4 within 0.02% for all 13 surveys.
Run once; refuses to run twice.
"""
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
REG = ROOT / "assumptions" / "register.yaml"
MARK = "cohort redesign + R-18"
TODAY = "2026-12-07"

EDITS = {
    "A-006": {
        "title": "Birth cohorts graded over their 30s",
        "statement": "The card grades birth cohorts (1960, 1965, ... 1995) on each row's average over the calendar years the cohort was 30 to 39, and over ages 30 to 34 as a matched window that younger cohorts have completed; reference cohorts are 1960 (late boomers, 30s in 1990-1999) and 1970 (Gen X, 30s in 2000-2009).",
        "rationale": "A single baseline year carries that year's conditions (the 30-year mortgage rate averaged 10.1% in 1990 and 8.1% over 1990-1999). The author asked on 2026-12-07 for grades that reflect the years people are working and raising young children.",
        "parameter": {"cohorts": [1960, 1965, 1970, 1975, 1980, 1985, 1990, 1995], "references": [1960, 1970],
                      "windows": {"full": [30, 39], "matched": [30, 34]}},
        "constraint": "Each cohort is represented by its first birth year. Rows marked cohort_native (P1) average the five birth years C to C+4 instead of calendar years. The 1995 cohort has one observed year of its 30s (2025) and is shown, not graded.",
        "implications": "Cyclical rows (mortgage rates, delinquency) are smoothed across a decade. Cohorts whose 30s are not finished are graded only on the matched window.",
    },
    "A-008": {
        "statement": "A subject's grade is the rounded mean on a 4-point scale (A=4 to F=0) of its graded rows that have a full window for both cohorts compared; a subject with fewer than two such rows prints 'incomplete'.",
        "parameter": {"method": "mean_points", "min_rows": 2},
    },
    "A-019": {
        "title": "Window coverage rule",
        "statement": "A window value is graded only when it covers every year of the window (after interpolation for sparse surveys, A-026); a partial window prints its coverage and gets no grade.",
        "rationale": "A mean over part of a decade compares different conditions across cohorts.",
        "parameter": {"min_coverage": 1.0},
        "constraint": "The card prints k/n beside every partial value.",
        "implications": "Rows that start late (KFF 1999, NY Fed 2000) cannot grade the 1960 cohort.",
    },
    "A-022": {
        "title": "Mobility is a cohort-native row",
        "statement": "P1 is indexed by birth year; a cohort's value is the mean over its five birth years (C to C+4), measured at about age 30 by Chetty et al.",
        "parameter": {"cohort_span": 5},
        "constraint": "Data end with the 1984 birth cohort, so P1 grades cohorts through 1980.",
        "implications": "P1 cannot grade the 1985 or 1990 cohorts.",
    },
    "A-014": {
        "statement": "The Fed household debt service ratio covers all households; it is shown as context and not graded, because young families' ratio is unknown.",
    },
    "A-024": {
        "statement": "SCF median net worth of families headed by someone under 35 includes retirement accounts and home equity, which young families cannot spend; it is shown as context, and accessible net worth (A-027) is graded instead.",
    },
}

NEW = [
    {
        "id": "A-026", "title": "Linear interpolation for sparse surveys",
        "statement": "Rows built on surveys that skip years (decennial census commute, triennial SCF, ACS 2020 gap) are filled linearly between observed years before window averages; no value is extrapolated past the first or last observation.",
        "rationale": "Without it, a decade window over a triennial survey would average three or four points and fail the coverage rule.",
        "parameter": None, "sources_for": [], "sources_against": [
            {"cite": "Linear fill misses within-gap swings (e.g. the 2008 crash between SCF 2007 and 2010)", "verified": True}],
        "constraint": "Only rows flagged interpolate: true in indicators.yaml are filled.",
        "implications": "Smooths T1, S5, E3 within each decade.", "status": "active", "confidence": "medium",
        "research": [],
    },
    {
        "id": "A-027", "title": "Accessible net worth",
        "statement": "Accessible net worth is SCF NETWORTH minus retirement accounts (RETQLIQ) and home equity (HOMEEQ), weighted median over families with a head aged 30 to 39, in 2025 dollars.",
        "rationale": "The author asked on 2026-12-07 whether the net-worth gain sat in retirement money young families cannot use. Retirement-account holding among under-35 families rose from 32% (1992) to 49% (2025) (SCF Table 6).",
        "parameter": None, "sources_for": [], "sources_against": [],
        "constraint": "Computed by tools/research/r18_scf_accessible.py; total net worth from the same code matches SCF Table 4 within 0.02%.",
        "implications": "Vehicles and business equity stay in; debts, including education loans, are subtracted.",
        "status": "active", "confidence": "medium", "research": ["R-18"],
    },
]


def main() -> None:
    reg = yaml.safe_load(REG.read_text())
    by_id = {a["id"]: a for a in reg["assumptions"]}
    if any(MARK in h.get("change", "") for a in reg["assumptions"] for h in a.get("history", [])):
        raise SystemExit("already merged")
    for aid, fields in EDITS.items():
        by_id[aid].update(fields)
        by_id[aid].setdefault("history", []).insert(0, {"date": TODAY, "change": MARK})
    for a in NEW:
        a["history"] = [{"date": TODAY, "change": f"created; {MARK}"}]
        reg["assumptions"].append(a)
        by_id[a["id"]] = a
    d = json.loads((ROOT / "research" / "findings" / "R-18.json").read_text())
    for u in d.get("register_updates", []):
        aid = "A-027" if u["assumption"] == "NEW" else u["assumption"]
        p = u["proposed"]
        cite = p.get("cite") if isinstance(p, dict) else str(p)
        ver = bool(p.get("verified")) if isinstance(p, dict) else False
        if u["field"] in ("sources_for", "sources_against"):
            by_id[aid].setdefault(u["field"], []).append({"cite": f"{cite} [R-18]", "verified": ver})
        else:
            by_id[aid]["constraint"] = f"{by_id[aid]['constraint']} Research R-18: {cite}"
    REG.write_text(
        REG.read_text().split("assumptions:\n", 1)[0]
        + yaml.safe_dump({"assumptions": reg["assumptions"]}, sort_keys=False, allow_unicode=True, width=1000)
    )
    print(f"register now holds {len(reg['assumptions'])} assumptions")


if __name__ == "__main__":
    main()
