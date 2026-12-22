"""Fixes from the adversarial review (Sonnet reviewer, 2026-12-07) plus R-02 childcare.

Review findings addressed here (numbers refer to the review's ranked list):
 #1/#4/#9 counts: change within +/-5% reads "about the same" and is not counted (A-033)
 #3 M2 graded without 2020-2022; pandemic years stay in the yearly chart (A-034)
 #4/#5/#6 B1: denominator = median income of householders 25-44 (Census H-10),
     prices and income rebased to the 1990-1999 mean like the weights; B2 shows
     the realized share of the same four items beside it (A-029)
 #7 H1 graded again, like H2 (both cover buyers only)
 R-02: childcare anchored to the 1990s SIPP level and moved by CPI day care vs
     householder income (A-035)
Not addressed here (open): net-price tuition (E2), real card rate, per-adult income.
Run once; refuses to run twice.
"""
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
TODAY = "2026-12-07"
MARK = "adversarial review fixes"

dag_p = ROOT / "pipeline" / "dag.yaml"
dag = dag_p.read_text()
if "tbl:hh_income_25_44" in dag:
    raise SystemExit("already merged")
src = """  tbl:hh_income_25_44: {fetcher: findings_table, task: R-24, value_col: median_current, filters: {age_band: [25-34, 35-44]}, note: "Census H-10 median household income, householders 25-34 and 35-44 (mean of the two), current dollars"}
  tbl:sipp_childcare_pct: {fetcher: findings_table, task: R-02, filters: {measure: sipp_pct_monthly_family_income}, note: "SIPP: child care payments as percent of monthly family income, families with employed mothers who pay"}
  tbl:ndcp_infant_pct: {fetcher: findings_table, task: R-02, filters: {measure: ndcp_center_infant_pct_family_income_balanced_panel}, note: "DOL NDCP: center infant care price as percent of median family income, balanced county panel"}

steps:"""
dag = dag.replace("\nsteps:", "\n" + src, 1)
dag = dag.replace("      - tbl:card_rate\n    assumptions: [A-005]",
                  "      - tbl:card_rate\n      - tbl:hh_income_25_44\n      - tbl:sipp_childcare_pct\n      - tbl:ndcp_infant_pct\n    assumptions: [A-005]")
dag = dag.replace("A-029, A-030, A-031, A-032]", "A-029, A-030, A-031, A-032, A-034, A-035]", 1)
dag = dag.replace("    assumptions: [A-006, A-007, A-008, A-019, A-022, A-026]", "    assumptions: [A-006, A-007, A-008, A-019, A-022, A-026, A-033]")
dag_p.write_text(dag)

ind_p = ROOT / "config" / "indicators.yaml"
raw = ind_p.read_text()
head = raw.split("indicators:\n", 1)[0]
inds = yaml.safe_load(raw)["indicators"]
by = {i["id"]: i for i in inds}

b1 = by["B1"]
b1["label"] = "The 1990s basket of housing, health care, transportation and education, share of householder income"
b1["formula"]["income"] = "hh_income_25_44"
b1["formula"]["rebase"] = "base_mean"
b1["sources"] = [s for s in b1["sources"] if s != "fred:MEHOINUSA646N"] + ["tbl:hh_income_25_44"]
b1["note"] = ("Fixed quantities: the amounts households headed by 25-44-year-olds bought in 1990-1999 (CE), priced "
              "with each item's CPI and divided by median income of householders 25-44 (Census H-10), both relative to "
              "1990-1999. It answers 'what would the 1990s basket cost now'; B2 shows what families actually spent. "
              "Leaves out childcare, food and the employer share of premiums; the CPIs adjust for quality (A-029).")
b2 = {"id": "B2", "subject": "Required basket", "role": "response", "kind": "context", "basket": "required",
      "label": "What households actually spent on the same four items, share of income",
      "unit": "percent of income", "higher_is_worse": True, "step": "indicators", "status": "computed",
      "note": "BLS CE, households headed by 25-44-year-olds. Falls when families buy less (less housing, less education) or prices fall (cars).",
      "formula": {"type": "sum", "series": ["ce_housing_share", "ce_health_share", "ce_transport_share", "ce_education_share"]},
      "sources": ["tbl:ce_housing_share", "tbl:ce_health_share", "tbl:ce_transport_share", "tbl:ce_education_share"],
      "assumptions": ["A-029", "A-032"]}
by["H1"]["role"] = "condition"
by["H1"]["kind"] = "graded"
by["H1"]["note"] = "Graded like H2: both describe what a buyer faces, and both leave out people who could not buy (A-030)."
by["M2"]["formula"] = {"type": "series", "splice": ["wonder_25_54_allcause", "wonder_25_54_allcause_d158"], "exclude": "A-034"}
by["M2"]["assumptions"] = sorted(set(by["M2"]["assumptions"]) | {"A-034"})
by["M2"]["label"] = "Death rate, ages 25-54, age-adjusted, excluding 2020-2022"
by["M2"]["note"] = ("CDC WONDER 1999-2024. Graded without the pandemic years 2020-2022 (A-034); with them, the 1985 cohort's "
                    "decade is 9% worse than Gen X's, without them about the same. Overdose deaths at these ages roughly "
                    "tripled (X4).")
f2 = by["F2"]
f2.update({"status": "computed", "role": "condition", "kind": "graded",
           "label": "Childcare payments, share of family income, anchored to the 1990s survey level",
           "unit": "percent of family income",
           "note": ("Starts from what paying families with employed mothers spent in the 1990s (SIPP, about 7% of income) and "
                    "moves it with the CPI day care index relative to median income of householders 25-44. A modeled series, "
                    "not a survey of each year (A-035). Checks: SIPP 2005 6.4%, 2011 7.2%; DOL infant center price 11.4% (2008) "
                    "and 12.0% (2022) of median family income."),
           "formula": {"type": "anchored", "anchor": "sipp_childcare_pct", "price": "CUUR0000SEEB03",
                       "income": "hh_income_25_44", "base_years": [1990, 1999]},
           "sources": ["tbl:sipp_childcare_pct", "bls:CUUR0000SEEB03", "tbl:hh_income_25_44"],
           "assumptions": ["A-032", "A-035"]})
f2.pop("research", None)
x5 = {"id": "X5", "subject": "Family formation", "role": "context", "kind": "context", "basket": "required",
      "label": "Center infant care price, share of median family income (DOL county data)",
      "unit": "percent of family income", "higher_is_worse": True, "step": "indicators", "status": "computed",
      "note": "Balanced panel of counties, 2008-2022 (R-02). A check on F2, not graded.",
      "formula": {"type": "series", "series": "ndcp_infant_pct"}, "sources": ["tbl:ndcp_infant_pct"], "assumptions": ["A-032"]}
order = []
for i in inds:
    order.append(i)
    if i["id"] == "B1":
        order.append(b2)
    if i["id"] == "F2":
        order.append(x5)
ind_p.write_text(head + yaml.safe_dump({"indicators": order}, sort_keys=False, allow_unicode=True, width=1000))

reg_p = ROOT / "assumptions" / "register.yaml"
rraw = reg_p.read_text()
rhead = rraw.split("assumptions:\n", 1)[0]
reg = yaml.safe_load(rraw)["assumptions"]
rb = {a["id"]: a for a in reg}
a29 = rb["A-029"]
a29["statement"] = ("The headline condition B1 holds fixed the quantities that households headed by 25-44-year-olds bought "
                    "in 1990-1999 (housing, health care, transportation, education; CE shares of income) and prices them "
                    "with each item's CPI, divided by the median income of householders 25-44 (Census H-10); prices and "
                    "income are both relative to their 1990-1999 means.")
a29["parameter"] = {"base_years": [1990, 1999], "rebase": "base_mean", "income": "Census H-10 householders 25-44",
                    "components": ["housing", "health", "transport", "education"]}
a29.setdefault("sources_against", []).append({"cite": "Adversarial review 2026-12-07: the earlier version mixed CE mean-income weights with all-household median income and rebased to 1990 alone; B1 is a counterfactual, not realized burden", "verified": True})
a29["history"].insert(0, {"date": TODAY, "change": f"{MARK}: age-matched income denominator, base-mean rebasing, B2 realized share beside it"})
rb["A-030"]["history"].insert(0, {"date": TODAY, "change": f"{MARK}: H1 graded again alongside H2"})
rb["A-028"]["constraint"] += " The card flags each projection that the observed 2025 value already contradicts."
rb["A-028"]["history"].insert(0, {"date": TODAY, "change": f"{MARK}: contradiction flag"})
NEW = [
    {"id": "A-033", "title": "Noise band for counting changes",
     "statement": "A change smaller than 5% in either direction reads as 'about the same' and is not counted as better or worse; the same band is grade C (A-007).",
     "rationale": "Adversarial review 2026-12-07: counting a +2% basket change as 'worse' alongside a +51% premium change overstated the tally.",
     "parameter": {"band_pct": 5}, "sources_for": [], "sources_against": [],
     "constraint": "Sentences that count rows are generated from grades.csv.", "implications": "Counts of worse rows fall.",
     "status": "active", "confidence": "medium", "research": []},
    {"id": "A-034", "title": "Working-age deaths graded without the pandemic years",
     "statement": "M2 is graded on years other than 2020-2022; the yearly chart and the note show the pandemic years.",
     "rationale": "Adversarial review 2026-12-07: the 1985 cohort's decade is 9% worse than Gen X's with 2020-2022 and about 1% worse without; the sign flips with the window.",
     "parameter": {"years": [2020, 2021, 2022]}, "sources_for": [], "sources_against": [
         {"cite": "Excess deaths in 2020-2022 were lived by the 1985 cohort; excluding them understates that cohort's experience", "verified": True}],
     "constraint": "The note states both values.", "implications": "M2 no longer drives the Health grade by itself.",
     "status": "active", "confidence": "medium", "research": ["R-07"]},
    {"id": "A-035", "title": "Childcare anchored to the 1990s survey level",
     "statement": "F2 starts from the SIPP 1990-1999 average share of family income that paying families with employed mothers spent on childcare and moves it each year by the CPI day care index relative to median income of householders 25-44.",
     "rationale": "The author asked for a childcare starting point; SIPP stops in 2011 and DOL county prices start in 2008, so no single survey spans the three cohorts.",
     "parameter": {"base_years": [1990, 1999]}, "sources_for": [
         {"cite": "SIPP payers' share: 6.9% (1990), 6.7% (1999), 6.4% (2005), 7.2% (2011) [R-02]", "verified": True}],
     "sources_against": [
         {"cite": "SIPP covers payers only (about a third of families with employed mothers); a rising share of families paying (two earners) is not captured", "verified": True},
         {"cite": "DOL infant center price share of median family income moved 11.4% to 12.0% (2008-2022, balanced panel), slower than the anchored series may show [R-02]", "verified": True}],
     "constraint": "Checked against SIPP 2005/2011 and DOL 2008-2022 in the row note; the share of families paying comes from R-23.",
     "implications": "A modeled series: its level is the 1990s survey's, its trend is the CPI's.",
     "status": "testing", "confidence": "low", "research": ["R-02", "R-23"]},
]
for a in NEW:
    a["history"] = [{"date": TODAY, "change": f"created; {MARK}"}]
    reg.append(a)
    rb[a["id"]] = a
for u in json.loads((ROOT / "research" / "findings" / "R-02.json").read_text()).get("register_updates", []):
    p = u["proposed"]
    cite = p.get("cite") if isinstance(p, dict) else str(p)
    ver = bool(p.get("verified")) if isinstance(p, dict) else False
    aid = u["assumption"] if u["assumption"] in rb else "A-035"
    if u["field"] in ("sources_for", "sources_against"):
        rb[aid].setdefault(u["field"], []).append({"cite": f"{cite} [R-02]", "verified": ver})
    else:
        rb[aid]["constraint"] = f"{rb[aid]['constraint']} Research R-02: {cite}"
reg_p.write_text(rhead + yaml.safe_dump({"assumptions": reg}, sort_keys=False, allow_unicode=True, width=1000))
print("merged:", len(order), "rows,", len(reg), "assumptions")
