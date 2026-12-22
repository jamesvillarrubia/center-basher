"""One-off edit: lede leads with the bottom line; the Bottom line category row is styled as the summary."""
import json
from pathlib import Path

P = Path(__file__).resolve().parents[2] / "report" / "artifact"
s = (P / "index.html").read_text()


def rep(old, new):
    global s
    assert old in s, old[:80]
    s = s.replace(old, new, 1)


a = s.index('    <p class="lx-lede">')
s = s[:a] + ('    <p class="lx-lede">Real income for householders 25-44 rose between late boomers\' 30s and millennials\', but a young family\'s '
             'basket took nearly all of the gain. After housing, health coverage, transportation, education, childcare and student loans, '
             'a late boomer household had <b data-draw="l2boomer" data-source="changes" data-field="boomer_value" data-where="id=L2">—</b> '
             'a year left (2025 dollars); a millennial household had <b data-draw="l2mill" data-source="changes" data-field="millennial_value" data-where="id=L2">—</b>. '
             'The basket took <b data-draw="b3boomer" data-source="changes" data-field="boomer_value" data-where="id=B3">—</b> of income then and '
             '<b data-draw="b3mill" data-source="changes" data-field="millennial_value" data-where="id=B3">—</b> now; '
             '<b data-draw="b3genx" data-source="changes" data-field="genx_value" data-where="id=B3" hidden></b>'
             'health premiums, housing, childcare and student loans drove the rise. Item by item, millennials were 5% or more worse off than Gen X on '
             '<b data-draw="nworse" data-source="tally" data-field="worse" data-row="0">—</b> of '
             '<b data-draw="ntotal" data-source="tally" data-field="total" data-row="0">—</b> graded measures.</p>') + s[s.index("</p>", a) + 4:]
rep("  dash.draw('b3boomer', b3Draw('boomer_value'));", """  const l2Draw = (field) => (el) => {
    const d = dash.data('changes');
    const r = d.status === 'ok' ? d.data.find((x) => x.id === 'L2') : null;
    el.textContent = r && r[field] != null ? '$' + d3.format(',.0f')(Math.round(r[field] / 100) * 100) : '—';
  };
  dash.draw('l2boomer', l2Draw('boomer_value'));
  dash.draw('l2mill', l2Draw('millennial_value'));
  dash.draw('b3boomer', b3Draw('boomer_value'));""")
rep("        const g = el.insertRow(); g.className = 'cat';", "        const g = el.insertRow(); g.className = subj === 'Bottom line' ? 'cat top' : 'cat';")
rep(".lx-heat tr.cat td.m{", ".lx-heat tr.cat.top td{font-size:26px;border-top:none;padding:14px 10px}\n.lx-heat tr.cat.top td.m{font-size:18px}\n.lx-heat tr.cat td.m{")
rep("      const graded = changes.filter((r) => (r.role === 'condition' || r.role === 'outcome') && r.id !== 'B1' && r.id !== 'B3' && r.worse_vs_1970 != null);",
    "      const graded = changes.filter((r) => (r.role === 'condition' || r.role === 'outcome') && !['B1', 'B3', 'L2'].includes(r.id) && r.worse_vs_1970 != null);")
(P / "index.html").write_text(s)
(P / "index.doc.json").write_text(json.dumps({"text": s}))
print("ok")
