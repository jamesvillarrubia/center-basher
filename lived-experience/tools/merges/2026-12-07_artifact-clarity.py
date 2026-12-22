"""One-off edit of report/artifact/index.html (author, 2026-12-07): ungraded cells read as plain up/down,
and a breakdown shows why the fixed basket stayed flat."""
import json
from pathlib import Path

P = Path(__file__).resolve().parents[2] / "report" / "artifact"
s = (P / "index.html").read_text()


def rep(old: str, new: str) -> None:
    global s
    assert old in s, old[:80]
    s = s.replace(old, new, 1)


# 1. ungraded cells: plain movement of the value itself
rep("          cs.textContent = isBase ? 'starting point' : graded ? words(w) : (w == null ? '' : `${w > 0 ? '+' : w < 0 ? '-' : ''}${Math.round(Math.abs(w))}% vs start`);",
    "          const raw = r[gen + '_raw'];\n"
    "          cs.textContent = isBase ? 'starting point' : graded ? words(w) : (raw == null ? '' : Math.abs(raw) < 0.5 ? 'no change' : `${raw > 0 ? 'up' : 'down'} ${Math.round(Math.abs(raw))}% from the first column`);")
rep("outlined cells are pay or household responses, shown but not graded",
    "outlined rows are pay or household responses: shown but not colored, and their cells say how much the number itself went up or down")

# 2. lede: say why the basket is flat
a = s.index("at millennials\\': about the same.") if "at millennials\\': about the same." in s else s.index("at millennials': about the same.")
b = s.index("Item by item,", a)
s = s[:a] + ("at millennials': about the same. Rent, medical care and tuition all rose faster than income, but cheaper "
             "transportation offset them (see the breakdown below), and the costs that rose most for young families "
             "(childcare, health premiums, the down payment, credit) are not in a 1990s household basket at all. ") + s[b:]

# 3. breakdown section after the lede
rep('  <section class="lx-sec" id="generations">', '''  <section class="lx-sec" id="basket">
    <h2>Why the basket stayed flat</h2>
    <p class="lx-sub">Each item's effect on the basket between late boomers' 30s and millennials', in percentage points of householder income. Weight is the item's share of income in the 1990s; the price column is the item's price relative to income in millennials' 30s, where 1.00 means it kept pace with income.</p>
    <div class="lx-scroll">
      <table class="lx-contrib">
        <thead><tr><th scope="col">Item</th><th scope="col">Weight, 1990s</th><th scope="col">Price vs income, millennials' 30s</th><th scope="col">Effect on the basket</th></tr></thead>
        <tbody data-draw="contrib" data-source="contributions"></tbody>
      </table>
    </div>
  </section>

  <section class="lx-sec" id="generations">''')
rep(".lx-bad{color:var(--color-bad)}", """.lx-contrib{border-collapse:collapse;width:100%;max-width:760px;font-variant-numeric:tabular-nums;font-size:14px}
.lx-contrib th{text-align:left;font-weight:var(--cds-font-weight-medium);padding:6px 8px;border-bottom:1px solid var(--color-border-line)}
.lx-contrib td{padding:6px 8px;border-bottom:1px solid var(--color-border-line)}
.lx-contrib tr.tot td{font-weight:var(--cds-font-weight-medium);border-bottom:none}
.lx-bad{color:var(--color-bad)}""")
rep("  dash.draw('b2mill', b2Draw('millennial_value'));", """  dash.draw('b2mill', b2Draw('millennial_value'));
  dash.draw('contrib', (el) => {
    const d = dash.data('contributions');
    el.replaceChildren();
    if (d.status !== 'ok') {
      if (d.status === 'error') { const tr = el.insertRow(); const td = tr.insertCell(); td.colSpan = 4; td.textContent = 'This table could not load its data.'; }
      return;
    }
    d.data.forEach((r, i) => {
      const tr = el.insertRow();
      if (r.item === 'total') tr.className = 'tot';
      const name = tr.insertCell(); name.textContent = r.item === 'total' ? 'Whole basket' : r.item;
      const wt = tr.insertCell(); wt.textContent = r.weight_pct_of_income_1990s == null ? '' : d3.format('.1f')(r.weight_pct_of_income_1990s) + '%';
      const pr = tr.insertCell(); pr.textContent = r.price_vs_income_1985 == null ? '' : d3.format('.2f')(r.price_vs_income_1985);
      const ef = tr.insertCell();
      const v = r.points_1960_to_1985;
      ef.textContent = `${v > 0 ? '+' : v < 0 ? '−' : ''}${d3.format('.1f')(Math.abs(v))} points ${v > 0.05 ? 'worse' : v < -0.05 ? 'better' : ''}`.trim();
      ef.className = v > 0.05 ? 'lx-bad' : v < -0.05 ? 'lx-ok' : '';
      for (const [cell, f] of [[wt, 'weight_pct_of_income_1990s'], [pr, 'price_vs_income_1985'], [ef, 'points_1960_to_1985']]) {
        cell.dataset.source = 'contributions'; cell.dataset.field = f; cell.dataset.row = String(i);
      }
    });
  });""")

(P / "index.html").write_text(s)
(P / "index.doc.json").write_text(json.dumps({"text": s}))
print("ok")
