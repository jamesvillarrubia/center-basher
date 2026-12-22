"""Restructure the card into conditions, outcomes and responses (author, 2026-12-07).

The author's objections: related rows were counted separately (three housing rows,
two pay rows); the mortgage row covers only buyers; lower rent can mean more
roommates; credit-card delinquency is a household response, not a condition.

- every row gets a `role`: denominator | condition | outcome | response | context.
  Conditions and outcomes are graded and colored; responses are shown uncolored.
- B1: fixed-basket burden, the headline condition (A-029).
- Housing: realized housing-cost share (CE, ACS) and doubling-up become
  response rows beside the price rows (A-030).
- Credit: card interest rate is the condition; delinquency is a response (A-031).

Reviewed before merge: R-19, R-20, R-21 scripts rerun by the parent session and
reproduce their tables byte for byte. Run once; refuses to run twice.
"""
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
TODAY = "2026-12-07"
MARK = "restructure into roles"

# ---------------------------------------------------------------- DAG sources
dag_p = ROOT / "pipeline" / "dag.yaml"
dag = dag_p.read_text()
if "findings_table" in dag:
    raise SystemExit("already merged")
new_sources = """  # --- Research script tables (research/findings/<task>_table.csv) ---
  fred:CPIMEDSL: {fetcher: fred, id: CPIMEDSL, note: "CPI-U medical care, SA"}
  fred:CPITRNSL: {fetcher: fred, id: CPITRNSL, note: "CPI-U transportation, SA"}
  tbl:ce_housing_share: {fetcher: findings_table, task: R-19, value_col: share_of_income, filters: {item: housing, age_band: [25-34, 35-44]}, note: "CE housing spending, share of income before taxes, mean of 25-34 and 35-44 (percent)"}
  tbl:ce_health_share: {fetcher: findings_table, task: R-19, value_col: share_of_income, filters: {item: health_care, age_band: [25-34, 35-44]}, note: "CE health care spending share of income, 25-44 (percent)"}
  tbl:ce_transport_share: {fetcher: findings_table, task: R-19, value_col: share_of_income, filters: {item: transportation, age_band: [25-34, 35-44]}, note: "CE transportation spending share of income, 25-44 (percent)"}
  tbl:ce_education_share: {fetcher: findings_table, task: R-19, value_col: share_of_income, filters: {item: education, age_band: [25-34, 35-44]}, note: "CE education spending share of income, 25-44 (percent)"}
  tbl:acs_housing_share_30_39: {fetcher: findings_table, task: R-20, filters: {measure: median_housing_cost_share_all_tenures, age_band: 30-39}, scale: 100, note: "ACS PUMS median housing cost / income, householders 30-39, renters and owners (percent)"}
  tbl:acs_owner_share_30_39: {fetcher: findings_table, task: R-20, filters: {measure: share_owner_occupied, age_band: 30-39}, scale: 100, note: "ACS PUMS share of householders 30-39 who own (percent)"}
  tbl:cps_with_parents_25_34: {fetcher: findings_table, task: R-20, filters: {measure: cps_ad1_share_child_of_householder, age_band: 25-34}, scale: 100, note: "CPS AD-1 adults 25-34 living as child of householder (percent)"}
  tbl:card_rate: {fetcher: findings_table, task: R-21, filters: {measure: g19_card_rate_accounts_assessed_interest, period: avg of 4 quarterly obs}, note: "Fed G.19 credit card rate, accounts assessed interest, annual average (percent)"}

steps:"""
dag = dag.replace("\nsteps:", "\n" + new_sources, 1)
new_inputs = "".join(f"      - {k}\n" for k in [
    "fred:CPIMEDSL", "fred:CPITRNSL", "tbl:ce_housing_share", "tbl:ce_health_share", "tbl:ce_transport_share",
    "tbl:ce_education_share", "tbl:acs_housing_share_30_39", "tbl:acs_owner_share_30_39",
    "tbl:cps_with_parents_25_34", "tbl:card_rate"])
dag = dag.replace("      - findings:scf_edu_debt_share_30_39\n    assumptions: [A-005]",
                  "      - findings:scf_edu_debt_share_30_39\n" + new_inputs + "    assumptions: [A-005]")
dag = dag.replace("A-025, A-026, A-027]", "A-025, A-026, A-027, A-029, A-030, A-031, A-032]", 1)
dag_p.write_text(dag)

# ---------------------------------------------------------------- indicators
ind_p = ROOT / "config" / "indicators.yaml"
raw = ind_p.read_text()
head = raw.split("indicators:\n", 1)[0]
inds = yaml.safe_load(raw)["indicators"]
ROLE = {
    "W1": "denominator", "W2": "denominator",
    "H1": "context", "H2": "condition", "H3": "condition", "H4": "response", "H5": "condition",
    "F1": "condition", "F2": "condition", "F3": "response",
    "E1": "condition", "E2": "condition", "E3": "response",
    "M1": "condition", "M2": "outcome", "T1": "condition",
    "S2": "outcome", "S4": "response", "S5": "outcome",
    "P1": "outcome", "L1": "condition", "L2": "outcome",
}
SUBJECT = {"Headline economy": "Pay", "Financial security": "Credit and savings"}
for i in inds:
    i["subject"] = SUBJECT.get(i["subject"], i["subject"])
    i["role"] = ROLE.get(i["id"], "context")
    if i["role"] in ("denominator", "response", "context"):
        i["kind"] = "context"
    i.setdefault("assumptions", [])
    if "A-032" not in i["assumptions"] and i["status"] == "computed":
        i["assumptions"].append("A-032")
by = {i["id"]: i for i in inds}
by["W1"]["note"] = "Pay is the denominator for the cost rows, so it is shown but not counted as better or worse (A-032)."
by["W2"]["note"] = by["W1"]["note"]
by["H1"]["note"] = "Not graded: covers only people who bought a home (A-030). The all-tenure share is H6."
by["S4"]["note"] = ("Not graded: a household response, not a condition (A-031). Lower delinquency can reflect tighter "
                    "lending after the 2009 CARD Act, stimulus in 2020-2021, or more careful borrowing; the data "
                    "cannot tell these apart.")
by["E3"]["note"] = "Not graded: holding education debt is a response to tuition (E1) and to access to grants and loans."

new_rows = [
    {"id": "B1", "subject": "Required basket", "role": "condition", "kind": "graded", "basket": "required",
     "label": "A fixed basket of housing, health care, transportation and education, share of household income",
     "unit": "percent of income", "higher_is_worse": True, "step": "indicators", "status": "computed",
     "note": ("Weights are what households headed by 25-44-year-olds spent on each in 1990-1999 (BLS Consumer "
              "Expenditure Survey). Each is priced forward with its CPI and divided by median household income "
              "growth. Childcare is not in the basket: the age tables have no childcare line (A-029)."),
     "formula": {"type": "basket", "income": "MEHOINUSA646N", "base_years": [1990, 1999], "rebase_year": 1990,
                 "components": {"housing": ["ce_housing_share", "CUUR0000SEHA"],
                                "health": ["ce_health_share", "CPIMEDSL"],
                                "transport": ["ce_transport_share", "CPITRNSL"],
                                "education": ["ce_education_share", "CUUR0000SEEB01"]}},
     "sources": ["tbl:ce_housing_share", "tbl:ce_health_share", "tbl:ce_transport_share", "tbl:ce_education_share",
                 "fred:CUUR0000SEHA", "fred:CPIMEDSL", "fred:CPITRNSL", "bls:CUUR0000SEEB01", "fred:MEHOINUSA646N"],
     "assumptions": ["A-029", "A-032"]},
    {"id": "H6", "subject": "Housing", "role": "response", "kind": "context", "basket": "required", "interpolate": True,
     "label": "Housing cost actually paid, share of income, householders 30-39 (renters and owners)",
     "unit": "percent of income", "higher_is_worse": True, "step": "indicators", "status": "computed",
     "note": "Realized spending: it falls when families double up or buy less house, so it is shown, not graded (A-030). ACS PUMS from 2005.",
     "formula": {"type": "series", "series": "acs_housing_share_30_39"},
     "sources": ["tbl:acs_housing_share_30_39"], "assumptions": ["A-026", "A-030", "A-032"]},
    {"id": "H7", "subject": "Housing", "role": "response", "kind": "context", "basket": "required",
     "label": "Housing spending, share of income, households headed by 25-44-year-olds",
     "unit": "percent of income", "higher_is_worse": True, "step": "indicators", "status": "computed",
     "note": "BLS Consumer Expenditure Survey, back to 1984. Realized spending, shown beside the crowding rows (A-030).",
     "formula": {"type": "series", "series": "ce_housing_share"},
     "sources": ["tbl:ce_housing_share"], "assumptions": ["A-030", "A-032"]},
    {"id": "R1", "subject": "Housing", "role": "response", "kind": "context", "basket": "required",
     "label": "Adults 25-34 living in a parent's home",
     "unit": "percent of adults", "higher_is_worse": True, "step": "indicators", "status": "computed",
     "note": "Census CPS table AD-1. Census flags population-control breaks in some years (R-20).",
     "formula": {"type": "series", "series": "cps_with_parents_25_34"},
     "sources": ["tbl:cps_with_parents_25_34"], "assumptions": ["A-030", "A-032"]},
    {"id": "R2", "subject": "Housing", "role": "response", "kind": "context", "basket": "required", "interpolate": True,
     "label": "Householders 30-39 who own their home",
     "unit": "percent of householders", "higher_is_worse": False, "step": "indicators", "status": "computed",
     "note": "ACS PUMS from 2005 (R-20).",
     "formula": {"type": "series", "series": "acs_owner_share_30_39"},
     "sources": ["tbl:acs_owner_share_30_39"], "assumptions": ["A-026", "A-030", "A-032"]},
    {"id": "C1", "subject": "Credit and savings", "role": "condition", "kind": "graded", "basket": "required",
     "label": "Credit-card interest rate on accounts paying interest",
     "unit": "percent per year", "higher_is_worse": True, "step": "indicators", "status": "computed",
     "note": "Fed G.19, from 1994. Rates were flat from 2000 to 2019 and rose after 2022 (R-21).",
     "formula": {"type": "series", "series": "card_rate"},
     "sources": ["tbl:card_rate"], "assumptions": ["A-031", "A-032"]},
]
order = []
for i in inds:
    if i["id"] == "W1":
        order.append(new_rows[0])
    order.append(i)
    if i["id"] == "H3":
        order += new_rows[1:5]
    if i["id"] == "S4":
        order.insert(len(order) - 1, new_rows[5])
ind_p.write_text(head + yaml.safe_dump({"indicators": order}, sort_keys=False, allow_unicode=True, width=1000))

# ---------------------------------------------------------------- register
reg_p = ROOT / "assumptions" / "register.yaml"
rraw = reg_p.read_text()
rhead = rraw.split("assumptions:\n", 1)[0]
reg = yaml.safe_load(rraw)["assumptions"]
rb = {a["id"]: a for a in reg}
NEW = [
    {"id": "A-029", "title": "Fixed-basket burden as the headline",
     "statement": "The headline condition is the share of median household income that a fixed basket would take: each component (housing, health care, transportation, education) weighted by its 1990-1999 share of income for households headed by 25-44-year-olds, priced forward with its CPI (rent, medical care, transportation, tuition), divided by median household income growth since 1990.",
     "rationale": "Realized spending shares fall when families cut back or double up, so they cannot show whether conditions got harder. A fixed basket holds the quantity constant, as the author asked ('housing per square foot').",
     "parameter": {"base_years": [1990, 1999], "rebase_year": 1990, "components": ["housing", "health", "transport", "education"]},
     "sources_for": [], "sources_against": [
         {"cite": "CPI components carry quality adjustment (A-003); the transportation and medical CPIs adjust for better cars and treatments", "verified": True},
         {"cite": "The basket leaves out childcare (no CE age-table line) and food; both matter to families with young children", "verified": True},
         {"cite": "CE consumer units 25-44 include people without children (R-19)", "verified": True}],
     "constraint": "Weights and prices are listed on the card; components can be shown separately. Version 2 adds childcare from the DOL price database (R-02).",
     "implications": "Moves with prices relative to household income; a second earner raises household income and lowers this burden.",
     "status": "active", "confidence": "medium", "research": ["R-19", "R-02"]},
    {"id": "A-030", "title": "Realized housing spending is a response, not a condition",
     "statement": "Housing cost actually paid as a share of income (ACS, CE) is shown as a household response, beside living-with-parents and homeownership; the graded housing conditions are prices: same-unit rent relative to pay (H3), the down payment (H2) and the basket's housing component.",
     "rationale": "The author, 2026-12-07: lower rent can mean six roommates instead of a studio; a spending share cannot tell a cheaper unit from a smaller or shared one.",
     "parameter": None, "sources_for": [], "sources_against": [],
     "constraint": "Crowding (persons per room) moves in steps too coarse to show at the median (R-20); living with parents is the doubling-up measure.",
     "implications": "Housing grades rest on prices, not on what families managed to spend.",
     "status": "active", "confidence": "medium", "research": ["R-20"]},
    {"id": "A-031", "title": "Credit: price and access are conditions, delinquency is a response",
     "statement": "The credit-card interest rate (and, where it covers the windows, the rate of rejected credit applications) is graded; credit-card delinquency is shown as a response and not graded.",
     "rationale": "The author, 2026-12-07: lower delinquency can reflect lending rules or borrower caution, not easier conditions.",
     "parameter": None, "sources_for": [
         {"cite": "CARD Act 2009 (Pub. L. 111-24) s.301 requires a cosigner or independent income for card holders under 21; CFPB 2013 report: new cards to under-21s fell to 43.5% of 2007 levels [R-21]", "verified": True}],
     "sources_against": [], "constraint": "Rejection rates (SCE, SHED) start in 2013 and are reported in the narrative, not the table.",
     "implications": "Credit's graded row is the price of credit.",
     "status": "active", "confidence": "medium", "research": ["R-21"]},
    {"id": "A-032", "title": "Row roles",
     "statement": "Each row is a denominator (pay), a condition (a price or term the system sets), an outcome (a result for people: deaths, mobility, savings), a response (what households did: borrowing, doubling up, buying), or context; only conditions and outcomes are graded and colored, and each concept gets one graded row.",
     "rationale": "The author, 2026-12-07: counting related rows separately and grading responses gave a false picture.",
     "parameter": {"graded_roles": ["condition", "outcome"]}, "sources_for": [], "sources_against": [],
     "constraint": "Roles are listed in config/indicators.yaml; a disputed role is changed there and the card reruns.",
     "implications": "Subject grades and counts now exclude pay and responses.",
     "status": "active", "confidence": "medium", "research": []},
]
for a in NEW:
    a["history"] = [{"date": TODAY, "change": f"created; {MARK}"}]
    reg.append(a)
    rb[a["id"]] = a
for task, target in (("R-19", "A-029"), ("R-20", "A-030"), ("R-21", "A-031")):
    for u in json.loads((ROOT / "research" / "findings" / f"{task}.json").read_text()).get("register_updates", []):
        p = u["proposed"]
        cite = p.get("cite") if isinstance(p, dict) else str(p)
        ver = bool(p.get("verified")) if isinstance(p, dict) else False
        aid = u["assumption"] if u["assumption"] in rb else target
        if u["field"] in ("sources_for", "sources_against"):
            rb[aid].setdefault(u["field"], []).append({"cite": f"{cite} [{task}]", "verified": ver})
        else:
            rb[aid]["constraint"] = f"{rb[aid]['constraint']} Research {task}: {cite}"
reg_p.write_text(rhead + yaml.safe_dump({"assumptions": reg}, sort_keys=False, allow_unicode=True, width=1000))
print("merged:", len(order), "rows,", len(reg), "assumptions")
