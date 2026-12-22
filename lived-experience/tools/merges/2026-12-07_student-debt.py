"""Student loan payments (author, 2026-12-07: the education line left out student loan payments).

The BLS CE education line counts tuition paid that year; loan repayments are not spending, so the
baskets missed student debt. Adds:
  E4  estimated student-loan payment, share of income, households 30-39 that carry student debt (graded)
  B3  + a student-debt line at each year's borrowing (share holding x payment, all families), so the
      young-family basket carries the cost that replaced up-front tuition (A-040)
Inputs: SCF microdata (R-18: share of 30-39 families with education debt, median balance, 2025 $),
Census H-10 (median householder income 25-44, 2025 $). Run once.
"""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
TODAY = "2026-12-07"

dag_p = ROOT / "pipeline" / "dag.yaml"
dag = dag_p.read_text()
if "tbl:edu_balance_30_39" in dag:
    raise SystemExit("already merged")
src = """  tbl:edu_share_30_39: {fetcher: findings_table, task: R-18, value_col: pct_with_edu_debt, filters: {age_band: 30-39}, note: "SCF: share of families with head 30-39 holding education debt (percent)"}
  tbl:edu_balance_30_39: {fetcher: findings_table, task: R-18, value_col: median_edu_debt_holders_2025usd, filters: {age_band: 30-39}, note: "SCF: median education debt among holders, head 30-39, 2025 dollars"}
  tbl:hh_income_25_44_real: {fetcher: findings_table, task: R-24, value_col: median_2025, filters: {age_band: [25-34, 35-44]}, note: "Census H-10 median household income, householders 25-44, 2025 dollars"}

steps:"""
dag = dag.replace("\nsteps:", "\n" + src, 1)
dag = dag.replace("      - tbl:fam_education_share\n    assumptions: [A-005]",
                  "      - tbl:fam_education_share\n      - tbl:edu_share_30_39\n      - tbl:edu_balance_30_39\n      - tbl:hh_income_25_44_real\n    assumptions: [A-005]")
dag = dag.replace("A-037, A-038]", "A-037, A-038, A-040]", 1)
dag_p.write_text(dag)

ind_p = ROOT / "config" / "indicators.yaml"
raw = ind_p.read_text()
head = raw.split("indicators:\n", 1)[0]
inds = yaml.safe_load(raw)["indicators"]
loan = {"balance": "edu_balance_30_39", "income": "hh_income_25_44_real", "terms": "A-040"}
e4 = {"id": "E4", "subject": "Education", "role": "condition", "kind": "graded", "basket": "required", "interpolate": True,
      "label": "Student loan payments, share of income, households 30-39 that carry student debt (estimated)",
      "unit": "percent of income", "higher_is_worse": True, "step": "indicators", "status": "computed",
      "note": ("Median balance among 30-39 families with education debt (Fed SCF), repaid over 10 years at 6%, over median income of "
               "householders 25-44 (A-040). An estimate: income-driven plans lower actual payments, and 2020-2023 was a payment pause. "
               "The share carrying student debt rose from about 15% (1989) to 36-39% (2019-2025) (E3)."),
      "formula": {"type": "loan_burden", **loan},
      "sources": ["tbl:edu_balance_30_39", "tbl:hh_income_25_44_real"], "assumptions": ["A-026", "A-032", "A-040"]}
out = []
for i in inds:
    if i["id"] == "B3":
        i["formula"]["plus_loan"] = {**loan, "share": "edu_share_30_39"}
        i["sources"] += ["tbl:edu_share_30_39", "tbl:edu_balance_30_39", "tbl:hh_income_25_44_real"]
        i["assumptions"] = sorted(set(i["assumptions"]) | {"A-040"})
        i["label"] = ("A young family's basket (housing, health, transport, education, childcare at 1990s amounts, plus student "
                      "loan payments at each year's borrowing), share of householder income")
        i["note"] += (" Student loan payments are added at each year's level (share of 30-39 families carrying debt times the "
                      "estimated payment), because the BLS education line counts only tuition paid that year (A-040).")
    out.append(i)
    if i["id"] == "E3":
        out.append(e4)
ind_p.write_text(head + yaml.safe_dump({"indicators": out}, sort_keys=False, allow_unicode=True, width=1000))

reg_p = ROOT / "assumptions" / "register.yaml"
rraw = reg_p.read_text()
rhead = rraw.split("assumptions:\n", 1)[0]
reg = yaml.safe_load(rraw)["assumptions"]
reg.append({"id": "A-040", "title": "Student loan payments estimated from balances",
            "statement": ("Student loan payments are estimated as the SCF median education-debt balance among 30-39 families who hold it, "
                          "repaid over 10 years at 6%, divided by median income of householders 25-44 (2025 dollars); the all-family "
                          "burden multiplies by the share holding education debt. B3 adds that all-family burden at each year's level."),
            "rationale": "The author, 2026-12-07: student debt is a large cost for this generation, and the BLS education line (tuition paid that year) misses it.",
            "parameter": {"rate": 0.06, "years": 10},
            "sources_for": [{"cite": "SCF (R-18): share of 30-39 families with education debt 14.6% (1989), 38.8% (2019), 35.7% (2025); median balance among holders $7,570, $32,984, $28,000 (2025 $)", "verified": True}],
            "sources_against": [
                {"cite": "Income-driven repayment, forbearance and the 2020-2023 pause make actual payments lower than a 10-year schedule; the 2022 SCF fell in the pause", "verified": True},
                {"cite": "Holders' income is not the all-householder median; a fixed 6% ignores rate differences across loans and years", "verified": True},
                {"cite": "Adding borrowing at each year's level breaks B3's fixed-quantity logic for this one line", "verified": True}],
            "constraint": "Replace with measured payments (SCF loan-level payment fields or NY Fed) when researched; a sensitivity at 20 years and 4% is planned.",
            "implications": "E4 and the B3 student-debt line move with balances and the share borrowing, not with tuition prices alone.",
            "status": "testing", "confidence": "low", "research": ["R-18"],
            "history": [{"date": TODAY, "change": "created at the author's request"}]})
reg_p.write_text(rhead + yaml.safe_dump({"assumptions": reg}, sort_keys=False, allow_unicode=True, width=1000))
print("merged")
