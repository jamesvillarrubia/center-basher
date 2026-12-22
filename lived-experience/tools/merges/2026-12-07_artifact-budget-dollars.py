"""One-off edit (author, 2026-12-07): a young family's budget in 2025 dollars, one color scale across all lines."""
import json
from pathlib import Path

P = Path(__file__).resolve().parents[2] / "report" / "artifact"
s = (P / "index.html").read_text()


def rep(old, new):
    global s
    assert old in s, old[:80]
    s = s.replace(old, new, 1)


rep('  <section class="lx-sec" id="basket">', '''  <section class="lx-sec" id="budget">
    <h2>A young family's budget, in 2025 dollars</h2>
    <p class="lx-sub">Average over each generation's 30s. Income is the median for householders 25-44. Each line is what a young family's 1990s amount of that item costs at that generation's prices; student loans are each generation's actual borrowing. All cells share one color scale in dollars: the deeper the red, the more that line cost (or the less was left) compared with late boomers; green the reverse.</p>
    <div class="lx-scroll">
      <table class="lx-budget">
        <thead><tr><th scope="col">Line</th><th scope="col">Late boomers<small>born 1960, 30s in 1990-1999</small></th><th scope="col">Gen X<small>born 1970, 30s in 2000-2009</small></th><th scope="col">Millennials<small>born 1985, 30s in 2015-2024</small></th></tr></thead>
        <tbody data-draw="budget" data-source="budget"></tbody>
      </table>
    </div>
  </section>

  <section class="lx-sec" id="basket">''')
rep(".lx-contrib{", """.lx-budget{border-collapse:separate;border-spacing:3px;width:100%;max-width:900px;font-variant-numeric:tabular-nums}
.lx-budget th{font-size:14px;font-weight:var(--cds-font-weight-medium);text-align:left;vertical-align:bottom;padding:4px 8px}
.lx-budget th small{display:block;font-weight:400;font-size:13px;color:var(--color-fg-muted)}
.lx-budget td{padding:8px 10px;border-radius:4px;font-size:15px}
.lx-budget td.l{padding-left:0}
.lx-budget td small{display:block;font-size:13px;color:var(--color-fg-muted)}
.lx-budget tr.sum td{font-weight:var(--cds-font-weight-medium);border-top:2px solid var(--color-border-line)}
.lx-contrib{""")
rep("  dash.draw('contrib', (el) => {", """  dash.draw('budget', (el) => {
    const d = dash.data('budget');
    el.replaceChildren();
    if (d.status !== 'ok') {
      if (d.status === 'error') { const tr = el.insertRow(); const td = tr.insertCell(); td.colSpan = 4; td.textContent = 'This table could not load its data.'; }
      return;
    }
    const gens = ['boomer', 'genx', 'millennial'];
    // one dollar scale for every cell: the largest change from late boomers anywhere in the table
    const maxDelta = Math.max(1, ...d.data.flatMap((r) => gens.map((g) => Math.abs(r[g] - r.boomer))));
    const money = (v) => '$' + d3.format(',.0f')(Math.round(v / 10) * 10);
    d.data.forEach((r, i) => {
      const tr = el.insertRow();
      if (r.line === 'Basket total' || r.line === 'Left over' || r.line === 'Income') tr.className = 'sum';
      const name = tr.insertCell(); name.className = 'l'; name.textContent = r.line;
      for (const g of gens) {
        const td = tr.insertCell();
        const v = r[g];
        const vs = document.createElement('span'); vs.textContent = money(v);
        vs.dataset.source = 'budget'; vs.dataset.field = g; vs.dataset.row = String(i);
        td.appendChild(vs);
        if (g !== 'boomer') {
          const delta = v - r.boomer;
          const worse = r.good_when_higher ? delta < 0 : delta > 0;
          const sm = document.createElement('small');
          sm.textContent = `${delta >= 0 ? '+' : '−'}${money(Math.abs(delta))} vs late boomers`;
          td.appendChild(sm);
          const a = Math.round(8 + 57 * Math.abs(delta) / maxDelta);
          if (Math.abs(delta) >= 50) td.style.backgroundColor = `color-mix(in srgb, ${worse ? '#ec4647' : '#12a150'} ${a}%, transparent)`;
        }
      }
    });
  });

  dash.draw('contrib', (el) => {""")
(P / "index.html").write_text(s)
(P / "index.doc.json").write_text(json.dumps({"text": s}))
print("ok")
