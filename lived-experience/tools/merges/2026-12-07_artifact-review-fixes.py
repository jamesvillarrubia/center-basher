"""One-off edit of report/artifact/index.html after the adversarial review (2026-12-07)."""
import json
from pathlib import Path

P = Path(__file__).resolve().parents[2] / "report" / "artifact"
s = (P / "index.html").read_text()


def rep(old: str, new: str) -> None:
    global s
    assert old in s, old[:80]
    s = s.replace(old, new, 1)


a = s.index('    <p class="lx-lede">')
b = s.index("</p>", a) + 4
s = s[:a] + (
    '    <p class="lx-lede">The basket of housing, health care, transportation and education that 25-44-year-old households '
    'bought in the 1990s would cost <b data-draw="b1boomer" data-source="changes" data-field="boomer_value" data-where="id=B1">—</b> '
    'of householder income at late boomers\' prices and <b data-draw="b1mill" data-source="changes" data-field="millennial_value" data-where="id=B1">—</b> '
    'at millennials\': about the same. What families actually spent on those items fell, from '
    '<b data-draw="b2boomer" data-source="changes" data-field="boomer_value" data-where="id=B2">—</b> to '
    '<b data-draw="b2mill" data-source="changes" data-field="millennial_value" data-where="id=B2">—</b>, because they bought less '
    'housing and less education and paid less for transportation. Item by item, millennials were 5% or more worse off than Gen X on '
    '<b data-draw="nworse" data-source="tally" data-field="worse" data-row="0">—</b> of '
    '<b data-draw="ntotal" data-source="tally" data-field="total" data-row="0">—</b> graded measures.</p>'
) + s[b:]

rep("  const words = (w) => w == null ? 'no data' : Math.abs(w) < 0.5 ? 'no change' : `${Math.round(Math.abs(w))}% ${w > 0 ? 'worse' : 'better'}`;",
    "  const BAND = 5; // A-033\n  const words = (w) => w == null ? 'no data' : Math.abs(w) < 0.5 ? 'no change' : Math.abs(w) < BAND ? `about the same (${Math.round(Math.abs(w))}% ${w > 0 ? 'worse' : 'better'})` : `${Math.round(Math.abs(w))}% ${w > 0 ? 'worse' : 'better'}`;")
rep("  const cls = (w) => w == null ? 'lx-fail' : w >= 0.5 ? 'lx-bad' : w <= -0.5 ? 'lx-ok' : '';",
    "  const cls = (w) => w == null ? 'lx-fail' : w >= BAND ? 'lx-bad' : w <= -BAND ? 'lx-ok' : '';")
rep("      return [{worse: graded.filter((r) => r.worse_vs_1970 >= 0.5).length, total: graded.length}];",
    "      return [{worse: graded.filter((r) => r.worse_vs_1970 >= 5).length, total: graded.length}];")
rep("is half a percent or more in the worse direction.'", "is 5% or more in the worse direction (A-033).'")
rep("  dash.draw('b1mill', b1Draw('millennial_value'));", """  dash.draw('b1mill', b1Draw('millennial_value'));
  const b2Draw = (field) => (el) => {
    const d = dash.data('changes');
    const r = d.status === 'ok' ? d.data.find((x) => x.id === 'B2') : null;
    el.textContent = r && r[field] != null ? d3.format('.1f')(r[field]) + '%' : '—';
  };
  dash.draw('b2boomer', b2Draw('boomer_value'));
  dash.draw('b2mill', b2Draw('millennial_value'));""")
rep("""          o.textContent = '2025, at 30: ' + fmt(r.genz_obs, r.unit);""",
    """          o.textContent = '2025, at 30: ' + fmt(r.genz_obs, r.unit) + (r.genz_contradicted ? ', already running the other way' : '');""")
rep("<li>Fixed basket: what households headed by 25-44-year-olds spent on housing, health care, transportation and education in 1990-1999 (28.2%, 3.2%, 16.0% and 1.1% of income, BLS Consumer Expenditure Survey), priced forward with each CPI and divided by median household income growth.",
    "<li>Fixed basket: the amounts households headed by 25-44-year-olds bought of housing, health care, transportation and education in 1990-1999 (BLS Consumer Expenditure Survey), priced with each item's CPI and divided by the median income of householders 25-44 (Census table H-10), both relative to 1990-1999. It answers what the 1990s basket would cost now; the row under it shows what families actually spent. Split by item, millennials' 30s vs late boomers': housing about the same price relative to income but about 6% less of it bought; health care 9% more expensive and 23% more bought; transportation 25% cheaper and 9% more bought; education 56% more expensive and 24% less bought.")
rep("<li>Gen Z projection:", "<li>Counting: a change under 5% either way reads as about the same and is not counted. Working-age deaths are compared without 2020-2022; with them, millennials' decade is 9% worse than Gen X's.</li>\n      <li>Childcare: the modeled row starts from what paying families spent in the 1990s (Census SIPP, about 7% of family income) and moves with the CPI for day care relative to householder income. The survey's own later readings are lower (6.4% in 2005, 7.2% in 2011), so paying families appear to have bought less or cheaper care.</li>\n      <li>Gen Z projection:")

(P / "index.html").write_text(s)
(P / "index.doc.json").write_text(json.dumps({"text": s}))
print("ok")
