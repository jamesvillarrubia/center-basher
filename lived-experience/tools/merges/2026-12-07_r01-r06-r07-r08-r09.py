"""Merge reviewed findings R-01, R-06, R-07, R-08, R-09 into the register (2026-12-07).

Review done before this merge (by Claude, parent session):
- sha256 of all 35 cited files matched their findings entries.
- Spot checks against source files: KFF family contribution 1563 (1999) and 7471
  (2026) present in kff-pwc-vendor.js; WONDER D76 rows 2005 = 241.11 and 2019 =
  237.32; Census decennial 22.4 (1990) and 25.5 (2000) and ACS 2006-2025
  sequence in the Census PDFs; Opportunity Insights cohort_mean 1960 = 0.623,
  1975 = 0.586, 1984 = 0.503; SCF Table 4 under-35 medians 1989-2025; NY Fed
  Page 27 credit card 30-39 2005Q4 = 6.78, 2025Q4 = 8.63.

Every proposed update is accepted. NEW proposals attach to the assumption in
NEW_TARGET. Run once; it refuses to run twice (checks the history marker).
"""
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
REG = ROOT / "assumptions" / "register.yaml"
MARK = "merged findings R-01/R-06/R-07/R-08/R-09"
TODAY = "2026-12-07"

NEW_ASSUMPTIONS = [
    {
        "id": "A-020", "title": "Working-age mortality graded on 2019 until post-2020 data arrive",
        "statement": "M2 is graded on its 2019 value because the findings file ends in 2020, a single pandemic year; 2020 is printed in the row note.",
        "rationale": "A one-year pandemic spike would set the grade by itself. 2021-2024 data (WONDER D158) were not retrieved, so the most recent non-pandemic year stands in until they are.",
        "parameter": {"latest_year_cap": 2019},
        "sources_for": [], "sources_against": [
            {"cite": "Capping at 2019 hides that working-age deaths stayed elevated after 2020 if they did; R-07 follow-up must fetch 2021-2024", "verified": False}],
        "constraint": "Retire this assumption when 2021-2024 rates are merged; then grade on the latest year.",
        "implications": "M2 grades C vs 2005 on 2019 data. With 2020 it would grade F.",
        "status": "active", "confidence": "medium", "research": ["R-07"],
    },
    {
        "id": "A-021", "title": "Commute hours from one-way minutes",
        "statement": "Annual commute hours equal mean one-way minutes times 2 times 240 workdays, using decennial census means for 1990 and 2000 and ACS 1-year means from 2006.",
        "rationale": "Mean minutes are the only national commute series back to 1990; NHTS commute trips per worker stayed roughly flat (342 in 1990, 339 in 2017), so days commuted did not change much before remote work.",
        "parameter": {"workdays": 240},
        "sources_for": [], "sources_against": [
            {"cite": "Decennial long-form and ACS ask the same question but differ in timing and sample; the 2000-to-2006 splice may carry a small break", "verified": False}],
        "constraint": "The row note names the splice. NHTS commute time is a cross-check.",
        "implications": "Hours scale linearly with minutes, so the grade equals the minutes grade.",
        "status": "active", "confidence": "medium", "research": ["R-06"],
    },
    {
        "id": "A-022", "title": "Mobility cohorts placed at the year they turned 30",
        "statement": "P1 places each birth cohort's absolute-mobility value at birth year plus 30, so the 1960 cohort is the 1990 value and the 1984 cohort is the latest (2014).",
        "rationale": "Chetty et al. measure income at about age 30, which matches the report's cohort-at-30 framing (A-006).",
        "parameter": {"year_shift": 30},
        "sources_for": [], "sources_against": [],
        "constraint": "The card prints 2014 as the latest year. Later cohorts wait on an extension of the series (Manduca et al. 2020 is a lead).",
        "implications": "P1 says nothing about people who turned 30 after 2014.",
        "status": "active", "confidence": "high", "research": ["R-08"],
    },
    {
        "id": "A-023", "title": "KFF survey universe change",
        "statement": "KFF premium and contribution figures are treated as one continuous series although the survey universe changed (firms with 10 or more workers in recent reports, 3 or more earlier).",
        "rationale": "KFF publishes the series as continuous and does not revise history.",
        "parameter": None,
        "sources_for": [], "sources_against": [],
        "constraint": "Cross-check against AHRQ MEPS-IC family contributions (R-01 follow-up).",
        "implications": "A break would shift M1's level around the change year.",
        "status": "testing", "confidence": "low", "research": ["R-01"],
    },
    {
        "id": "A-024", "title": "Median net worth under 35 as a security measure",
        "statement": "SCF median net worth of families headed by someone under 35, in real 2025 dollars, measures young households' financial cushion.",
        "rationale": "Triennial and consistent from 1989; covers home equity, retirement accounts, and debt together.",
        "parameter": None,
        "sources_for": [], "sources_against": [
            {"cite": "SCF 2025 Table 4: the under-35 median rose from $17,760 (2019) to $42,720 (2022) and $32,820 (2025), driven by asset prices that benefit owners more than renters", "verified": True}],
        "constraint": "Report alongside H4 (homeownership under 35) once R-04 lands, so asset gains are read against who owns assets.",
        "implications": "S3 grades A and cuts against the hypothesis; it stays on the card.",
        "status": "active", "confidence": "medium", "research": ["R-09"],
    },
    {
        "id": "A-025", "title": "Credit-card delinquency flow for ages 30-39 as debt stress",
        "statement": "The share of credit-card balances held by 30-39-year-olds flowing into serious (90+ day) delinquency, fourth quarter of each year, measures debt stress for the reference parents.",
        "rationale": "Age-specific, quarterly from 2000, and unaffected by the 2020-2024 student-loan reporting pause that distorts the all-debt series.",
        "parameter": None,
        "sources_for": [], "sources_against": [
            {"cite": "NY Fed HHDC: all-debt flow for ages 30-39 was 2.77% in 2019Q4 vs 2.78% in 2003, roughly flat before the pause", "verified": True}],
        "constraint": "Show auto-loan and all-debt flows in the narrative; do not trend student loans through 2020-2024.",
        "implications": "S4 starts in 2000, so it has no 1990 grade.",
        "status": "active", "confidence": "medium", "research": ["R-09"],
    },
]

NEW_TARGET = {"R-01": "A-013", "R-06": "A-021", "R-07": "A-020", "R-08": "A-022", "R-09": "A-024"}


def main() -> None:
    reg = yaml.safe_load(REG.read_text())
    by_id = {a["id"]: a for a in reg["assumptions"]}
    if any(MARK in h.get("change", "") for a in reg["assumptions"] for h in a.get("history", [])):
        raise SystemExit("already merged")
    for a in NEW_ASSUMPTIONS:
        a["history"] = [{"date": TODAY, "change": f"created; {MARK}"}]
        reg["assumptions"].append(a)
        by_id[a["id"]] = a
    for task in NEW_TARGET:
        d = json.loads((ROOT / "research" / "findings" / f"{task}.json").read_text())
        touched = set()
        for u in d.get("register_updates", []):
            aid = u["assumption"] if u["assumption"] != "NEW" else NEW_TARGET[task]
            entry = by_id[aid]
            prop = u["proposed"]
            cite = prop.get("cite") if isinstance(prop, dict) else str(prop)
            verified = bool(prop.get("verified")) if isinstance(prop, dict) else False
            field = u["field"]
            if field in ("sources_for", "sources_against"):
                entry.setdefault(field, []).append({"cite": f"{cite} [{task}]", "verified": verified})
            else:
                # constraint and statement proposals become evidence notes, so they do not
                # silently change a fingerprinted statement; a human edit does that.
                key = "sources_for" if field == "statement" else "constraint"
                if key == "constraint":
                    entry["constraint"] = f"{entry['constraint']} Research {task}: {cite}"
                else:
                    entry.setdefault("sources_for", []).append({"cite": f"{cite} [{task}]", "verified": verified})
            touched.add(aid)
        for aid in touched:
            by_id[aid].setdefault("history", []).insert(0, {"date": TODAY, "change": f"{MARK} ({task})"})
    REG.write_text(
        REG.read_text().split("assumptions:\n", 1)[0]
        + yaml.safe_dump({"assumptions": reg["assumptions"]}, sort_keys=False, allow_unicode=True, width=1000)
    )
    print(f"register now holds {len(reg['assumptions'])} assumptions")


if __name__ == "__main__":
    main()
