"""Merge R-22: housing cost paid (AHS 1985-2023) and homeownership 30-39 (CPS/HVS Table 12, 1982-2025).

Reviewed: the R-22 script reruns from its saved extracts and reproduces its
table byte for byte; AHS 2005/2013 occupied/owner/renter counts match the
published AHS tables within 0.04%.
H6 now uses AHS (all three generations), chain-linked to ACS for 2024 (A-036).
R2 now uses HVS Table 12 (annual from 1982). Run once.
"""
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
TODAY = "2026-12-07"
MARK = "R-22 housing history"

dag_p = ROOT / "pipeline" / "dag.yaml"
dag = dag_p.read_text()
if "tbl:ahs_housing_share_30_39" in dag:
    raise SystemExit("already merged")
src = """  tbl:ahs_housing_share_30_39: {fetcher: findings_table, task: R-22, scale: 100, filters: {measure: median_housing_cost_share_all_tenures, age_band: 30-39, source: ahs}, note: "AHS median housing cost / income, householders 30-39, all tenures, biennial 1985-2023"}
  tbl:hvs_owner_30_39: {fetcher: findings_table, task: R-22, scale: 100, filters: {measure: share_owner_occupied, age_band: 30-39, source: hvs12}, note: "CPS/HVS Table 12 homeownership, householders 30-39, annual 1982-2025"}

steps:"""
dag = dag.replace("\nsteps:", "\n" + src, 1)
dag = dag.replace("      - tbl:ndcp_infant_pct\n    assumptions: [A-005]",
                  "      - tbl:ndcp_infant_pct\n      - tbl:ahs_housing_share_30_39\n      - tbl:hvs_owner_30_39\n    assumptions: [A-005]")
dag = dag.replace("A-032, A-034, A-035]", "A-032, A-034, A-035, A-036]", 1)
dag_p.write_text(dag)

ind_p = ROOT / "config" / "indicators.yaml"
raw = ind_p.read_text()
head = raw.split("indicators:\n", 1)[0]
inds = yaml.safe_load(raw)["indicators"]
by = {i["id"]: i for i in inds}
h6 = by["H6"]
h6["formula"] = {"type": "chain", "base": "ahs_housing_share_30_39", "extend": "acs_housing_share_30_39"}
h6["sources"] = ["tbl:ahs_housing_share_30_39", "tbl:acs_housing_share_30_39"]
h6["assumptions"] = sorted(set(h6["assumptions"]) | {"A-036"})
h6["note"] = ("American Housing Survey, every other year 1985-2023, filled between surveys (A-026) and extended to 2024 by the "
              "ACS change (A-036). Realized spending: it falls when families double up or buy less house, so it is shown, not "
              "graded (A-030). Renters alone rose from 24.3% (1985) to 28.8% (2023) of income; owners fell (R-22).")
r2 = by["R2"]
r2["formula"] = {"type": "series", "series": "hvs_owner_30_39"}
r2["sources"] = ["tbl:hvs_owner_30_39"]
r2.pop("interpolate", None)
r2["assumptions"] = [a for a in r2["assumptions"] if a != "A-026"]
r2["note"] = "Census CPS/HVS Table 12, annual from 1982 (R-22). Runs 0-3 points above the ACS owner share in 2005-2024."
ind_p.write_text(head + yaml.safe_dump({"indicators": inds}, sort_keys=False, allow_unicode=True, width=1000))

reg_p = ROOT / "assumptions" / "register.yaml"
rraw = reg_p.read_text()
rhead = rraw.split("assumptions:\n", 1)[0]
reg = yaml.safe_load(rraw)["assumptions"]
rb = {a["id"]: a for a in reg}
a36 = {"id": "A-036", "title": "AHS housing-cost share extended to 2024 by the ACS change",
       "statement": "H6 uses the American Housing Survey through 2023 and adds 2024 by applying the ACS 2023-to-2024 change for householders 30-39 to the AHS 2023 value.",
       "rationale": "AHS reaches back to 1985 for all three generations; its last survey is 2023, one year short of the 1985 cohort's window.",
       "parameter": None,
       "sources_for": [{"cite": "AHS and ACS renter cost shares for 30-39 agree within 1.2 points in 2005-2023 [R-22]", "verified": True}],
       "sources_against": [{"cite": "AHS owner cost includes routine maintenance and the ACS owner measure may not; owner levels do not splice, so only the one-year change is borrowed [R-22]", "verified": False}],
       "constraint": "Only the 2024 growth comes from ACS; every other year is AHS.",
       "implications": "One of ten years in the 1985 cohort window is chain-linked.",
       "status": "active", "confidence": "medium", "research": ["R-22"],
       "history": [{"date": TODAY, "change": f"created; {MARK}"}]}
reg.append(a36)
rb["A-036"] = a36
for u in json.loads((ROOT / "research" / "findings" / "R-22.json").read_text()).get("register_updates", []):
    p = u["proposed"]
    cite = p.get("cite") if isinstance(p, dict) else str(p)
    ver = bool(p.get("verified")) if isinstance(p, dict) else False
    aid = u["assumption"] if u["assumption"] in rb else "A-030"
    if u["field"] in ("sources_for", "sources_against"):
        rb[aid].setdefault(u["field"], []).append({"cite": f"{cite} [R-22]", "verified": ver})
    else:
        rb[aid]["constraint"] = f"{rb[aid]['constraint']} Research R-22: {cite}"
rb["A-030"]["history"].insert(0, {"date": TODAY, "change": MARK})
reg_p.write_text(rhead + yaml.safe_dump({"assumptions": reg}, sort_keys=False, allow_unicode=True, width=1000))
print("merged")
