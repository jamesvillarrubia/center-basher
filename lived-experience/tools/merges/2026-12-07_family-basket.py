"""Young-family basket B3 (The author approved, 2026-12-07).

Weights: what married couples whose oldest child is under 6 spent in 1990-1999
(BLS CE by composition of consumer unit, R-25), plus childcare at the 1990s
level paying families spent (SIPP, R-02). Prices: rent CPI, medical CPI through
1999 then the KFF worker family contribution (linked), transportation CPI,
tuition CPI, day care CPI. Income: median income of householders 25-44 (H-10).
Reviewed: the R-25 script reruns and reproduces its table byte for byte; its
computed shares match 178 printed BLS cells within 0.05 points. Run once.
"""
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
TODAY = "2026-12-07"
MARK = "young-family basket"

dag_p = ROOT / "pipeline" / "dag.yaml"
dag = dag_p.read_text()
if "tbl:fam_housing_share" in dag:
    raise SystemExit("already merged")
items = {"housing": "housing", "health": "health_care", "transport": "transportation", "education": "education"}
src = "".join(
    f'  tbl:fam_{k}_share: {{fetcher: findings_table, task: R-25, value_col: share_of_income, scale: 100, filters: {{item: {v}}}, '
    f'note: "CE married couples, oldest child under 6: {v} share of income before taxes (percent)"}}\n'
    for k, v in items.items())
dag = dag.replace("\nsteps:", "\n" + src + "\nsteps:", 1)
dag = dag.replace("      - tbl:mothers_lfpr_u6_famee\n    assumptions: [A-005]",
                  "      - tbl:mothers_lfpr_u6_famee\n" + "".join(f"      - tbl:fam_{k}_share\n" for k in items) +
                  "    assumptions: [A-005]")
dag = dag.replace("A-036, A-037]", "A-036, A-037, A-038]", 1)
dag_p.write_text(dag)

ind_p = ROOT / "config" / "indicators.yaml"
raw = ind_p.read_text()
head = raw.split("indicators:\n", 1)[0]
inds = yaml.safe_load(raw)["indicators"]
b3 = {"id": "B3", "subject": "Required basket", "role": "condition", "kind": "graded", "basket": "required",
      "label": "A young family's 1990s basket (housing, health, transport, education, childcare) at each decade's prices, share of householder income",
      "unit": "percent of income", "higher_is_worse": True, "step": "indicators", "status": "computed",
      "note": ("Weights: what married couples whose oldest child is under 6 spent in 1990-1999 (BLS CE), plus childcare at the "
               "share paying families spent in the 1990s (SIPP, about 7%). Prices: rent, transportation, tuition and day care CPIs; "
               "health uses the medical CPI through 1999 and the worker's family premium contribution (KFF) after (A-038). "
               "Income: median income of householders 25-44."),
      "formula": {"type": "basket", "income": "hh_income_25_44", "base_years": [1990, 1999], "rebase": "base_mean",
                  "components": {"housing": ["fam_housing_share", "CUUR0000SEHA"],
                                 "health": ["fam_health_share", {"link": ["CPIMEDSL", "kff_family_worker_contribution"], "at": 1999}],
                                 "transport": ["fam_transport_share", "CPITRNSL"],
                                 "education": ["fam_education_share", "CUUR0000SEEB01"],
                                 "childcare": ["sipp_childcare_pct", "CUUR0000SEEB03"]}},
      "sources": ["tbl:fam_housing_share", "tbl:fam_health_share", "tbl:fam_transport_share", "tbl:fam_education_share",
                  "tbl:sipp_childcare_pct", "fred:CUUR0000SEHA", "fred:CPIMEDSL", "findings:kff_family_worker_contribution",
                  "fred:CPITRNSL", "bls:CUUR0000SEEB01", "bls:CUUR0000SEEB03", "tbl:hh_income_25_44"],
      "assumptions": ["A-029", "A-032", "A-035", "A-038"]}
out = []
for i in inds:
    out.append(i)
    if i["id"] == "B2":
        out.append(b3)
ind_p.write_text(head + yaml.safe_dump({"indicators": out}, sort_keys=False, allow_unicode=True, width=1000))

reg_p = ROOT / "assumptions" / "register.yaml"
rraw = reg_p.read_text()
rhead = rraw.split("assumptions:\n", 1)[0]
reg = yaml.safe_load(rraw)["assumptions"]
rb = {a["id"]: a for a in reg}
a38 = {"id": "A-038", "title": "Young-family basket",
       "statement": ("B3 holds fixed what married couples whose oldest child is under 6 bought in 1990-1999 (CE shares of income for "
                     "housing, health care, transportation and education) plus childcare at the SIPP 1990s payers' share, priced with "
                     "each item's CPI, health linked from the medical CPI to the KFF worker family contribution at 1999, and divided by "
                     "the median income of householders 25-44, all relative to 1990-1999."),
       "rationale": "The author, 2026-12-07: the average-household basket (B1) omits the costs that rose most for young families; the spec's reference household (A-001) is parents of young children.",
       "parameter": {"base_years": [1990, 1999], "health_link_year": 1999},
       "sources_for": [], "sources_against": [
           {"cite": "CE composition columns are small samples (about 5-7 million units); single years jump (2019 income +31%) [R-25]", "verified": True},
           {"cite": "The childcare weight is the share paying families spent; families who do not pay for care face a lower weight", "verified": True},
           {"cite": "Income is for all householders 25-44, not only parents of young children", "verified": True}],
       "constraint": "B1 stays beside B3 so the effect of the family weights is visible.",
       "implications": "B3 and B1 differ only in weights and in the childcare and premium terms.",
       "status": "active", "confidence": "medium", "research": ["R-25", "R-02", "R-01"],
       "history": [{"date": TODAY, "change": f"created; {MARK}"}]}
reg.append(a38)
rb["A-038"] = a38
for u in json.loads((ROOT / "research" / "findings" / "R-25.json").read_text()).get("register_updates", []):
    p = u["proposed"]
    cite = p.get("cite") if isinstance(p, dict) else str(p)
    ver = bool(p.get("verified")) if isinstance(p, dict) else False
    aid = u["assumption"] if u["assumption"] in rb else "A-038"
    if u["field"] in ("sources_for", "sources_against"):
        rb[aid].setdefault(u["field"], []).append({"cite": f"{cite} [R-25]", "verified": ver})
    else:
        rb[aid]["constraint"] = f"{rb[aid]['constraint']} Research R-25: {cite}"
reg_p.write_text(rhead + yaml.safe_dump({"assumptions": reg}, sort_keys=False, allow_unicode=True, width=1000))
print("merged")
