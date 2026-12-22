"""Bottom line block (author, 2026-12-07): the required basket gets its own block,
because pay matters only as far as the money goes somewhere.

- New subject "Bottom line" replaces "Required basket" and "Pay".
- Graded: B3 (young-family basket, share of income) and L2 (real householder income left after B3).
- Detail: B1, B2 (average-household basket and realized spending), W1, W2 (pay, the denominator).
- L2 computed: real median income of householders 25-44 (Census H-10, 2025 $) x (1 - B3/100) (A-042).
Run once.
"""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
TODAY = "2026-12-07"
ind_p = ROOT / "config" / "indicators.yaml"
raw = ind_p.read_text()
if "subject: Bottom line" in raw:
    raise SystemExit("already merged")
head = raw.split("indicators:\n", 1)[0]
inds = yaml.safe_load(raw)["indicators"]
by = {i["id"]: i for i in inds}
for rid in ("B3", "B1", "B2", "W1", "W2"):
    by[rid]["subject"] = "Bottom line"
for rid in ("B1",):
    by[rid].update({"role": "context", "kind": "context"})
    by[rid]["note"] += " Detail: the young-family basket (B3) is the graded one."
l2 = by["L2"]
l2.update({"subject": "Bottom line", "status": "computed", "role": "outcome", "kind": "graded", "basket": "required",
           "label": "Income left after the young family's basket, householders 25-44", "unit": "2025 dollars per year",
           "higher_is_worse": False,
           "note": ("Median income of householders 25-44 (Census H-10, 2025 dollars) times one minus the young-family basket's share "
                    "(B3). What remains for food, savings, everything else. Pay matters here through what it covers (A-042)."),
           "formula": {"type": "residual", "income": "hh_income_25_44_real", "basket": "B3"},
           "sources": ["tbl:hh_income_25_44_real"] + [s for s in by["B3"]["sources"] if s != "tbl:hh_income_25_44_real"],
           "assumptions": ["A-032", "A-038", "A-042"]})
l2.pop("research", None)
order_first = ["B3", "L2", "B1", "B2", "W1", "W2"]
out = [by[i] for i in order_first] + [i for i in inds if i["id"] not in order_first]
ind_p.write_text(head + yaml.safe_dump({"indicators": out}, sort_keys=False, allow_unicode=True, width=1000))

dag_p = ROOT / "pipeline" / "dag.yaml"
dag_p.write_text(dag_p.read_text().replace("A-040, A-041]", "A-040, A-041, A-042]", 1))

reg_p = ROOT / "assumptions" / "register.yaml"
rraw = reg_p.read_text()
rhead = rraw.split("assumptions:\n", 1)[0]
reg = yaml.safe_load(rraw)["assumptions"]
reg.append({"id": "A-042", "title": "Bottom line: what pay covers",
            "statement": ("Pay is not graded on its own. The bottom line grades the young-family basket's share of income (B3) and the "
                          "real householder income left after it (L2 = H-10 median income of householders 25-44, 2025 dollars, times "
                          "1 - B3/100)."),
            "rationale": "The author, 2026-12-07: pay only matters insofar as the money goes somewhere (savings, spending).",
            "parameter": None, "sources_for": [],
            "sources_against": [{"cite": "B3 is a fixed 1990s quantity basket plus student loans; real leftover income can rise even when the basket's share rises, if income grows faster", "verified": True},
                                {"cite": "Median income of all householders 25-44 is not the income of parents with young children", "verified": True}],
            "constraint": "L2 is shown in 2025 dollars, deflated by Census's CPI-U-RS.",
            "implications": "Pay rows are detail; the Bottom line letter averages B3 and L2.",
            "status": "active", "confidence": "medium", "research": [],
            "history": [{"date": TODAY, "change": "created at the author's direction"}]})
reg_p.write_text(rhead + yaml.safe_dump({"assumptions": reg}, sort_keys=False, allow_unicode=True, width=1000))
print("merged")
