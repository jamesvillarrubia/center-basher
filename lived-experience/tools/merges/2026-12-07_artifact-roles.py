"""One-off edit of report/artifact/index.html for row roles and the fixed basket (2026-12-07)."""
import json
from pathlib import Path

P = Path(__file__).resolve().parents[2] / "report" / "artifact"
s = (P / "index.html").read_text()


def rep(old: str, new: str) -> None:
    global s
    assert old in s, old[:70]
    s = s.replace(old, new, 1)


a = s.index('    <p class="lx-lede">')
b = s.index("</p>", a) + 4
s = s[:a] + (
    '    <p class="lx-lede">A fixed basket of housing, health care, transportation and education took '
    '<b data-draw="b1boomer" data-source="changes" data-field="boomer_value" data-where="id=B1">—</b> of household income '
    'across late boomers\' 30s and <b data-draw="b1mill" data-source="changes" data-field="millennial_value" data-where="id=B1">—</b> '
    'across millennials\'. The basket held steady because cheaper transportation offset rent and medical prices. '
    'Outside it, millennials were worse off than Gen X on <b data-draw="nworse" data-source="tally" data-field="worse" data-row="0">—</b> '
    'of <b data-draw="ntotal" data-source="tally" data-field="total" data-row="0">—</b> graded measures: health premiums, '
    'tuition, the down payment, childcare, commutes, credit-card interest and spendable savings.</p>'
) + s[b:]

rep("""    fn: (changes) => [{
      worse: changes.filter((r) => r.worse_vs_1970 != null && r.worse_vs_1970 >= 0.5).length,
      total: changes.filter((r) => r.worse_vs_1970 != null).length,
    }],""", """    fn: (changes) => {
      const graded = changes.filter((r) => (r.role === 'condition' || r.role === 'outcome') && r.id !== 'B1' && r.worse_vs_1970 != null);
      return [{worse: graded.filter((r) => r.worse_vs_1970 >= 0.5).length, total: graded.length}];
    },""")
rep("    description: 'Counts the measures whose change, born 1985 vs born 1970 over ages 30-39, is half a percent or more in the worse direction.',",
    "    description: 'Counts graded measures (conditions and outcomes, excluding the basket itself) whose change, born 1985 vs born 1970 over ages 30-39, is half a percent or more in the worse direction.',")

rep("  dash.draw('keyline', (el) => { el.style.background = dash.colors[0]; });", """  dash.draw('keyline', (el) => { el.style.background = dash.colors[0]; });
  const b1Draw = (field) => (el) => {
    const d = dash.data('changes');
    const r = d.status === 'ok' ? d.data.find((x) => x.id === 'B1') : null;
    el.textContent = r && r[field] != null ? d3.format('.1f')(r[field]) + '%' : '—';
  };
  dash.draw('b1boomer', b1Draw('boomer_value'));
  dash.draw('b1mill', b1Draw('millennial_value'));""")

rep("""      const tr = el.insertRow();
      const m = tr.insertCell(); m.className = 'm'; m.textContent = r.label;
      const u = document.createElement('small'); u.textContent = r.unit; m.appendChild(u);""", """      const tr = el.insertRow();
      const graded = r.role === 'condition' || r.role === 'outcome';
      if (!graded) tr.className = 'ng';
      const m = tr.insertCell(); m.className = 'm'; m.textContent = r.label;
      const u = document.createElement('small');
      u.textContent = r.unit + (r.role === 'response' ? ', response: not graded' : r.role === 'denominator' ? ', the denominator: not graded' : '');
      m.appendChild(u);""")
rep("          td.className = (isBase ? 'base' : bin(w)) + (gen === 'genz' ? ' proj' : '');",
    "          td.className = (isBase ? 'base' : graded ? bin(w) : 'ngc') + (gen === 'genz' ? ' proj' : '');")
rep("          cs.textContent = isBase ? 'starting point' : words(w);",
    "          cs.textContent = isBase ? 'starting point' : graded ? words(w) : (w == null ? '' : `${w > 0 ? '+' : w < 0 ? '-' : ''}${Math.round(Math.abs(w))}% vs start`);")

rep(".lx-heat td.base{", ".lx-heat td.ngc{box-shadow:inset 0 0 0 1px var(--color-border-line);color:var(--color-fg)}\n.lx-heat tr.ng td.m{font-style:italic}\n.lx-heat td.base{")
rep('      <span class="lx-legend-note">steps at 5%, 15% and 30%</span>',
    '      <span class="lx-legend-note">steps at 5%, 15% and 30%; outlined cells are pay or household responses, shown but not graded</span>')
rep("<p class=\"lx-sub\">Each cell is the average over the decade that generation spent in its 30s. Color shows",
    "<p class=\"lx-sub\">Each cell is the average over the decade that generation spent in its 30s. Rows are conditions (prices and terms families face) and outcomes (deaths, mobility, savings), which are colored, and household responses (borrowing, doubling up, buying), which are outlined and not graded, because a change in them can mean better or worse. Color shows")
rep("      <li>Gen Z projection:", "      <li>Fixed basket: what households headed by 25-44-year-olds spent on housing, health care, transportation and education in 1990-1999 (28.2%, 3.2%, 16.0% and 1.1% of income, BLS Consumer Expenditure Survey), priced forward with each CPI and divided by median household income growth. It leaves out childcare (no age-table line) and the employer share of health premiums, and the transportation and medical price indexes adjust for quality.</li>\n      <li>Housing responses: housing cost actually paid (ACS microdata, from 2005; CE spending, from 1984), adults 25-34 living with a parent (Census CPS), and householders 30-39 who own. Lower spending can mean doubling up, so these are not graded.</li>\n      <li>Credit: the card interest rate is graded (Fed G.19). Delinquency is a response: it fell for 30-somethings, which can reflect tighter lending after the 2009 CARD Act, 2020-21 stimulus, or more careful borrowing.</li>\n      <li>Gen Z projection:")

(P / "index.html").write_text(s)
(P / "index.doc.json").write_text(json.dumps({"text": s}))
print("ok")
