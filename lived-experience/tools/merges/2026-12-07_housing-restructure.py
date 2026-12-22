"""Housing restructure (author, 2026-12-07): price, cost of the same home, and availability are graded;
rate-driven and realized measures become detail.

The mortgage-share row read as housing being better for millennials, which contradicts the price,
availability and cost of housing. Evidence: median house price in years of householder income
3.46 (1990s) / 4.00 (2000s) / 4.47 (2015-24); the mortgage-payment share looked better only
because rates averaged 4.5% in 2015-24 (8.1% in the 1990s), and it ran 35-37% in 2022-2024.

- H8 (new, graded): median house price in years of median householder income (25-44)
- H3 graded (rent relative to pay: cost of the same home)
- R1 (living with parents) and R2 (owning at 30-39) become graded outcomes (availability)
- H1 (mortgage share), H2 (down payment = 10% of H8), H6 (housing actually paid) become detail
- H7 (CE housing spending) stays in the data, out of the table
Run once.
"""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
TODAY = "2026-12-07"
ind_p = ROOT / "config" / "indicators.yaml"
raw = ind_p.read_text()
if "id: H8" in raw:
    raise SystemExit("already merged")
head = raw.split("indicators:\n", 1)[0]
inds = yaml.safe_load(raw)["indicators"]
by = {i["id"]: i for i in inds}
h8 = {"id": "H8", "subject": "Housing", "role": "condition", "kind": "graded", "basket": "required",
      "label": "Median house price, in years of householder income (ages 25-44)", "unit": "years of income",
      "higher_is_worse": True, "step": "indicators", "status": "computed",
      "note": ("Median sales price of houses sold (new homes, Census/HUD) over median income of householders 25-44 (Census H-10). "
               "The price of entry before interest rates; a 10% down payment is a tenth of it (H2)."),
      "formula": {"type": "ratio", "numerator": "MSPUS", "denominator": "hh_income_25_44"},
      "sources": ["fred:MSPUS", "tbl:hh_income_25_44"], "assumptions": ["A-004", "A-032", "A-041"]}
by["H1"].update({"role": "context", "kind": "context",
                 "note": ("Detail, not graded (A-041): rate-driven and buyers only. It looked better in millennials' 30s because the "
                          "30-year rate averaged 4.5% in 2015-2024 (8.1% in the 1990s); with rates back near 7% it was 35.0% (2022), "
                          "37.3% (2023), 35.2% (2024), above any 1990s year.")})
by["H2"].update({"role": "context", "kind": "context",
                 "note": "Detail, not graded: a 10% down payment is a tenth of the price-to-income ratio (H8), so grading both would count price twice."})
by["H6"]["note"] = by["H6"]["note"] + " Detail: what families paid after adjusting (doubling up, smaller homes, fewer buyers)."
for rid, lab in (("R1", "living with a parent"), ("R2", "owning a home")):
    by[rid].update({"role": "outcome", "kind": "graded",
                    "note": by[rid]["note"] + f" Graded as an outcome of housing availability (A-041); later marriage and childbearing also shift {lab}."})
out = []
for i in inds:
    if i["id"] == "H1":
        out.append(h8)
    out.append(i)
ind_p.write_text(head + yaml.safe_dump({"indicators": out}, sort_keys=False, allow_unicode=True, width=1000))

dag_p = ROOT / "pipeline" / "dag.yaml"
dag_p.write_text(dag_p.read_text().replace("A-038, A-040]", "A-038, A-040, A-041]", 1))

reg_p = ROOT / "assumptions" / "register.yaml"
rraw = reg_p.read_text()
rhead = rraw.split("assumptions:\n", 1)[0]
reg = yaml.safe_load(rraw)["assumptions"]
for a in reg:
    if a["id"] == "A-030":
        a["history"].insert(0, {"date": TODAY, "change": "superseded for grading by A-041 (price, cost, availability)"})
reg.append({"id": "A-041", "title": "Housing graded on price, cost of the same home, and availability",
            "statement": ("Housing is graded on the median house price in years of householder income (H8), rent relative to pay (H3), "
                          "owning at 30-39 (R2) and adults 25-34 living with a parent (R1); the mortgage-payment share (H1), the down "
                          "payment (H2) and housing actually paid (H6) are detail."),
            "rationale": ("The author, 2026-12-07: the mortgage-share row showed housing improving for millennials. The mortgage share fell only because "
                          "rates did, covers buyers only, and spiked to 35-37% in 2022-2024; realized spending falls when families double "
                          "up or cannot buy."),
            "parameter": None,
            "sources_for": [{"cite": "Price-to-income (MSPUS / H-10 25-44): 3.46 (1990-99), 4.00 (2000-09), 4.47 (2015-24), 4.27 (2023-25)", "verified": True},
                            {"cite": "Owning at 30-39 (CPS/HVS Table 12): 57.4% / 60.5% / 52.6% across the 1960, 1970 and 1985 cohorts' 30s [R-22]", "verified": True}],
            "sources_against": [{"cite": "MSPUS is new homes, which grew larger; an existing-home or quality-adjusted price would rise less", "verified": False},
                                {"cite": "Ownership and living with parents also move with later marriage and childbearing, not only with housing", "verified": True}],
            "constraint": "Add an existing-home price series (NAR) or a repeat-sales index (FHFA) as a check on H8.",
            "implications": "Housing grades no longer rest on the interest-rate cycle.",
            "status": "active", "confidence": "medium", "research": ["R-04"],
            "history": [{"date": TODAY, "change": "created at the author's direction"}]})
reg_p.write_text(rhead + yaml.safe_dump({"assumptions": reg}, sort_keys=False, allow_unicode=True, width=1000))
print("merged")
