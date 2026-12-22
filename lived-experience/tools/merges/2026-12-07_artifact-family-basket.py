"""One-off edit of report/artifact/index.html: lead with the young-family basket (B3), keep B1 beside it."""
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
    '    <p class="lx-lede">What a young family bought in the 1990s (housing, health coverage, transportation, education and '
    'childcare) would take <b data-draw="b3boomer" data-source="changes" data-field="boomer_value" data-where="id=B3">—</b> of '
    'householder income at late boomers\' prices, <b data-draw="b3genx" data-source="changes" data-field="genx_value" data-where="id=B3">—</b> '
    'at Gen X\'s and <b data-draw="b3mill" data-source="changes" data-field="millennial_value" data-where="id=B3">—</b> at millennials\'. '
    'Health premiums, housing and childcare drove the rise; cheaper transportation offset part of it. An average 1990s household\'s '
    'basket, without childcare and with little spent on health, barely moved: '
    '<b data-draw="b1boomer" data-source="changes" data-field="boomer_value" data-where="id=B1">—</b> to '
    '<b data-draw="b1mill" data-source="changes" data-field="millennial_value" data-where="id=B1">—</b>. '
    'Item by item, millennials were 5% or more worse off than Gen X on '
    '<b data-draw="nworse" data-source="tally" data-field="worse" data-row="0">—</b> of '
    '<b data-draw="ntotal" data-source="tally" data-field="total" data-row="0">—</b> graded measures.</p>'
) + s[b:]

rep("  dash.draw('b2boomer', b2Draw('boomer_value'));", """  const b3Draw = (field) => (el) => {
    const d = dash.data('changes');
    const r = d.status === 'ok' ? d.data.find((x) => x.id === 'B3') : null;
    el.textContent = r && r[field] != null ? d3.format('.1f')(r[field]) + '%' : '—';
  };
  dash.draw('b3boomer', b3Draw('boomer_value'));
  dash.draw('b3genx', b3Draw('genx_value'));
  dash.draw('b3mill', b3Draw('millennial_value'));
  dash.draw('b2boomer', b2Draw('boomer_value'));""")
rep("changes.filter((r) => (r.role === 'condition' || r.role === 'outcome') && r.id !== 'B1' && r.worse_vs_1970 != null)",
    "changes.filter((r) => (r.role === 'condition' || r.role === 'outcome') && r.id !== 'B1' && r.id !== 'B3' && r.worse_vs_1970 != null)")
rep("    <h2>Why the basket stayed flat</h2>", "    <h2>What moved each basket</h2>")
rep("<p class=\"lx-sub\">Each item's effect on the basket between late boomers' 30s and millennials', in percentage points of householder income.",
    "<p class=\"lx-sub\">Each item's effect on the basket between late boomers' 30s and millennials', in percentage points of householder income. The young-family basket weights what married couples with a child under 6 spent; health is priced by the worker's share of the family premium from 1999.")
rep("""    d.data.forEach((r, i) => {
      const tr = el.insertRow();
      if (r.item === 'total') tr.className = 'tot';
      const name = tr.insertCell(); name.textContent = r.item === 'total' ? 'Whole basket' : r.item;""",
    """    const titles = {B3: 'Young family (married couple, child under 6)', B1: 'Average household, 25-44'};
    let current = null;
    d.data.forEach((r, i) => {
      if (r.basket !== current) {
        current = r.basket;
        const h = el.insertRow(); h.className = 'grp';
        const td = h.insertCell(); td.colSpan = 4; td.textContent = titles[r.basket] || r.basket;
      }
      const tr = el.insertRow();
      if (r.item === 'total') tr.className = 'tot';
      const name = tr.insertCell(); name.textContent = r.item === 'total' ? 'Whole basket' : r.item;""")
rep(".lx-contrib tr.tot td{", ".lx-contrib tr.grp td{padding-top:14px;font-size:13px;color:var(--color-fg-muted);font-weight:var(--cds-font-weight-medium);border-bottom:none}\n.lx-contrib tr.tot td{")
(P / "index.html").write_text(s)
(P / "index.doc.json").write_text(json.dumps({"text": s}))
print("ok")
