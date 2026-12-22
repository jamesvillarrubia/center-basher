"""One-off edit (author, 2026-12-07): a bright category row with a letter per generation on top of each
category; the detail rows underneath are dimmed to one equal strength (no budget weighting), so
categories with more rows or bigger budget lines do not look more important."""
import json
from pathlib import Path

P = Path(__file__).resolve().parents[2] / "report" / "artifact"
s = (P / "index.html").read_text()


def rep(old, new):
    global s
    assert old in s, old[:80]
    s = s.replace(old, new, 1)


rep("""        const g = el.insertRow(); g.className = 'g';
        const td = g.insertCell(); td.colSpan = 5; td.textContent = subj;""",
    """        const g = el.insertRow(); g.className = 'cat';
        const name = g.insertCell(); name.className = 'm'; name.textContent = subj;
        const cats = dash.data('categories');
        for (const [gen] of GENS) {
          const c = g.insertCell();
          const rec = cats.status === 'ok' ? cats.data.find((x) => x.subject === subj && x.gen === gen) : null;
          const L = rec ? rec.letter : null;
          const LET = {A: '#12a150', B: '#7fb33a', C: '#e0a800', D: '#ee7b2f', F: '#ec4647'};
          if (L && LET[L]) {
            c.textContent = L;
            c.style.backgroundColor = `color-mix(in srgb, ${LET[L]} 70%, transparent)`;
            c.title = `${rec.n_rows} graded row${rec.n_rows === 1 ? '' : 's'}`;
          } else {
            c.textContent = L === 'start' ? 'starting point' : '–';
            c.className = 'catnone';
          }
          c.dataset.source = 'categories'; c.dataset.field = 'letter';
          c.dataset.where = 'subject=' + encodeURIComponent(subj) + '&gen=' + gen;
        }""")
rep("""      const alpha = bw == null ? 12 : Math.round(14 + 51 * Math.sqrt(Math.min(bw, 30) / 30));""",
    """      const alpha = 22; // detail rows dimmed to one equal strength; the category row carries the grade""")
rep(".lx-heat tr.g td{", """.lx-heat tr.cat td{padding:10px 10px;font-size:20px;font-weight:var(--cds-font-weight-medium);text-align:center;border-top:2px solid var(--color-border-line)}
.lx-heat tr.cat td.m{font-size:16px;text-align:left;padding-left:0}
.lx-heat tr.cat td.catnone{font-size:13px;color:var(--color-fg-muted);font-weight:400}
.lx-heat tr:not(.cat) td{opacity:.92}
.lx-heat tr.g td{""")
a = s.index('    <div class="lx-legend" aria-hidden="true">')
b = s.index('    <div class="lx-scroll">', a)
s = s[:a] + """    <div class="lx-legend" aria-hidden="true">
      <span>Category grade</span><i class="h" style="background:color-mix(in srgb,#12a150 70%,transparent)"></i><span>A</span><i class="h" style="background:color-mix(in srgb,#e0a800 70%,transparent)"></i><span>C</span><i class="h" style="background:color-mix(in srgb,#ec4647 70%,transparent)"></i><span>F</span>
      <span class="lx-legend-note">The large letter in each category's first row grades that generation against the first generation with data (A: 15% or more better, C: within 5%, F: 25% or more worse), averaging the category's graded rows so every category counts once. The rows underneath are dimmed detail: within each row, green marks the best generation and red the worst. Italic rows are household responses and are not graded.</span>
    </div>
""" + s[b:]
(P / "index.html").write_text(s)
(P / "index.doc.json").write_text(json.dumps({"text": s}))
print("ok")
