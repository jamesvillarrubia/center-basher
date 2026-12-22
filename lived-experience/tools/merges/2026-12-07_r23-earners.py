"""Merge R-23: two-earner families and mothers' work (The author: childcare need depends on both parents working).

Reviewed: the R-23 script reruns and reproduces its table byte for byte.
R3 both parents employed, married couples with a child under 6 (BLS famee Table 4, 1995-2025).
R4 mothers of children under 6 in the labor force (BLS databook 1975-2021, chain-linked to
   BLS famee Table 5 for 2022-2025, A-037). Both are responses, not graded. Run once.
"""
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
TODAY = "2026-12-07"
MARK = "R-23 earners"

dag_p = ROOT / "pipeline" / "dag.yaml"
dag = dag_p.read_text()
if "tbl:both_employed_u6" in dag:
    raise SystemExit("already merged")
src = """  tbl:both_employed_u6: {fetcher: findings_table, task: R-23, filters: {measure: famee_t04_both_parents_employed_pct, group: "own children under 6 years | married_couple"}, note: "BLS Employment Characteristics of Families Table 4: married couples with own children under 6, both parents employed (percent); mean of release vintages where a year appears twice"}
  tbl:mothers_lfpr_u6: {fetcher: findings_table, task: R-23, filters: {measure: women_lf_participation_rate, group: "With children under age 6"}, note: "BLS Women in the labor force databook: participation of women with children under 6, 1975-2021"}
  tbl:mothers_lfpr_u6_famee: {fetcher: findings_table, task: R-23, filters: {measure: famee_t05_lf_participation_rate_pct, group: "with own children under 6 years | all marital statuses | women"}, note: "BLS famee Table 5: participation of women with own children under 6, 1998-2025"}

steps:"""
dag = dag.replace("\nsteps:", "\n" + src, 1)
dag = dag.replace("      - tbl:hvs_owner_30_39\n    assumptions: [A-005]",
                  "      - tbl:hvs_owner_30_39\n      - tbl:both_employed_u6\n      - tbl:mothers_lfpr_u6\n      - tbl:mothers_lfpr_u6_famee\n    assumptions: [A-005]")
dag = dag.replace("A-035, A-036]", "A-035, A-036, A-037]", 1)
dag_p.write_text(dag)

ind_p = ROOT / "config" / "indicators.yaml"
raw = ind_p.read_text()
head = raw.split("indicators:\n", 1)[0]
inds = yaml.safe_load(raw)["indicators"]
new = [
    {"id": "R3", "subject": "Family formation", "role": "response", "kind": "context", "basket": "required", "interpolate": True,
     "label": "Married couples with a child under 6 where both parents work", "unit": "percent of couples",
     "higher_is_worse": True, "step": "indicators", "status": "computed",
     "note": ("BLS, from 1995 (R-23). More two-earner families means more families paying for childcare, and household income "
              "that grew partly through a second job. Shown, not graded: it can mean opportunity or necessity."),
     "formula": {"type": "series", "series": "both_employed_u6"},
     "sources": ["tbl:both_employed_u6"], "assumptions": ["A-026", "A-032", "A-037"]},
    {"id": "R4", "subject": "Family formation", "role": "response", "kind": "context", "basket": "required",
     "label": "Mothers of children under 6 in the labor force", "unit": "percent of mothers",
     "higher_is_worse": True, "step": "indicators", "status": "computed",
     "note": "BLS databook 1975-2021, extended to 2025 by the change in a second BLS table (A-037). Shown, not graded.",
     "formula": {"type": "chain", "base": "mothers_lfpr_u6", "extend": "mothers_lfpr_u6_famee"},
     "sources": ["tbl:mothers_lfpr_u6", "tbl:mothers_lfpr_u6_famee"], "assumptions": ["A-032", "A-037"]},
]
out = []
for i in inds:
    out.append(i)
    if i["id"] == "X5":
        out += new
ind_p.write_text(head + yaml.safe_dump({"indicators": out}, sort_keys=False, allow_unicode=True, width=1000))

reg_p = ROOT / "assumptions" / "register.yaml"
rraw = reg_p.read_text()
rhead = rraw.split("assumptions:\n", 1)[0]
reg = yaml.safe_load(rraw)["assumptions"]
rb = {a["id"]: a for a in reg}
a37 = {"id": "A-037", "title": "Two-earner need for childcare",
       "statement": ("Families' need to pay for childcare is shown by the share of married couples with a child under 6 where both "
                     "parents work and by mothers' labor-force participation; both are responses, not graded."),
       "rationale": "The author, 2026-12-07: childcare cost depends on how many parents in the household work.",
       "parameter": None,
       "sources_for": [{"cite": "BLS databook: participation of mothers with children under 6 was 39.0% (1975), 58.2% (1990), 62.6% (2005), 66.5% (2021) [R-23]", "verified": True}],
       "sources_against": [{"cite": "Both parents employed, children under 6: 58.0% (1998), 52.5% (2010), 62.2% (2025); not a steady rise [R-23]", "verified": True}],
       "constraint": "R4 uses the databook series through 2021 and only the 2021-2025 change from the second BLS table, which reads about one point lower in the overlap year.",
       "implications": "Household-income denominators (B1, H-rows) partly reflect a second earner's hours; per-worker rows (W1, H3, E1) do not.",
       "status": "active", "confidence": "medium", "research": ["R-23"],
       "history": [{"date": TODAY, "change": f"created; {MARK}"}]}
reg.append(a37)
rb["A-037"] = a37
for u in json.loads((ROOT / "research" / "findings" / "R-23.json").read_text()).get("register_updates", []):
    p = u["proposed"]
    cite = p.get("cite") if isinstance(p, dict) else str(p)
    ver = bool(p.get("verified")) if isinstance(p, dict) else False
    aid = u["assumption"] if u["assumption"] in rb else "A-037"
    if u["field"] in ("sources_for", "sources_against"):
        rb[aid].setdefault(u["field"], []).append({"cite": f"{cite} [R-23]", "verified": ver})
    else:
        rb[aid]["constraint"] = f"{rb[aid]['constraint']} Research R-23: {cite}"
reg_p.write_text(rhead + yaml.safe_dump({"assumptions": reg}, sort_keys=False, allow_unicode=True, width=1000))
print("merged")
