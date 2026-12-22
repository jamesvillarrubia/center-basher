"""One-off edit (author, 2026-12-07): realized spending (B2) left the table because it fell by buying less;
the breakdown shows price and amount bought side by side."""
import json
from pathlib import Path

P = Path(__file__).resolve().parents[2] / "report" / "artifact"
s = (P / "index.html").read_text()


def rep(old, new):
    global s
    assert old in s, old[:80]
    s = s.replace(old, new, 1)


rep("<thead><tr><th scope=\"col\">Item</th><th scope=\"col\">Weight, 1990s</th><th scope=\"col\">Price vs income, millennials' 30s</th><th scope=\"col\">Effect on the basket</th></tr></thead>",
    "<thead><tr><th scope=\"col\">Item</th><th scope=\"col\">Weight, 1990s</th><th scope=\"col\">Price vs income, millennials' 30s</th><th scope=\"col\">Amount bought, millennials' 30s (1990s = 100)</th><th scope=\"col\">Effect on the basket</th></tr></thead>")
rep("        const td = h.insertCell(); td.colSpan = 4; td.textContent = titles[r.basket] || r.basket;",
    "        const td = h.insertCell(); td.colSpan = 5; td.textContent = titles[r.basket] || r.basket;")
rep("      const ef = tr.insertCell();",
    "      const qb = tr.insertCell(); qb.textContent = r.amount_bought_1985_vs_1990s == null ? '' : d3.format('.0f')(r.amount_bought_1985_vs_1990s);\n      const ef = tr.insertCell();")
rep("      for (const [cell, f] of [[wt, 'weight_pct_of_income_1990s'], [pr, 'price_vs_income_1985'], [ef, 'points_1960_to_1985']]) {",
    "      for (const [cell, f] of [[wt, 'weight_pct_of_income_1990s'], [pr, 'price_vs_income_1985'], [qb, 'amount_bought_1985_vs_1990s'], [ef, 'points_1960_to_1985']]) {")
rep("The young-family basket weights what married couples with a child under 6 spent; health is priced by the worker's share of the family premium from 1999.",
    "The young-family basket weights what married couples with a child under 6 spent; health is priced by the worker's share of the family premium from 1999. The baskets hold the 1990s amounts fixed and ask what they cost now. Families actually spent a smaller share on these items because they bought less of most of them: the amount-bought column (households 25-44, BLS spending divided by each item's price) shows about 6% less housing and 24% less education than in the 1990s, more health care, and more transportation, which got cheaper.")
rep("const graded = changes.filter((r) => (r.role === 'condition' || r.role === 'outcome') && !['B1', 'B3', 'L2'].includes(r.id) && r.worse_vs_1970 != null);",
    "const graded = changes.filter((r) => (r.role === 'condition' || r.role === 'outcome') && !['B1', 'B2', 'B3', 'L2'].includes(r.id) && r.worse_vs_1970 != null);")
(P / "index.html").write_text(s)
(P / "index.doc.json").write_text(json.dumps({"text": s}))
print("ok")
