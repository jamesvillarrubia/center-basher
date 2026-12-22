"""One-off edit of report/artifact/index.html: bar chart -> generation heat table (2026-12-07)."""
import json
from pathlib import Path

P = Path(__file__).resolve().parents[2] / "report" / "artifact"
s = (P / "index.html").read_text()

start = s.index('  <section class="lx-sec" id="change">')
end = s.index('  <section class="lx-sec" id="over-time">')
heat = """  <section class="lx-sec" id="generations">
    <h2>Each generation in its 30s, measure by measure</h2>
    <p class="lx-sub">Each cell is the average over the decade that generation spent in its 30s. Color shows the change from the first generation with data for that measure, in the direction that matters to a family: red is worse, blue is better, grey is within 5%. Gen Z turned 30 in 2025, so their column is a projection: it continues the change from Gen X to millennials for ten more birth years. It is striped, and the one year observed so far is printed under it.</p>
    <div class="lx-legend" aria-hidden="true">
      <span>Better</span><i class="h b3"></i><i class="h b2"></i><i class="h b1"></i><i class="h n0"></i><i class="h w1"></i><i class="h w2"></i><i class="h w3"></i><span>Worse</span>
      <span class="lx-legend-note">steps at 5%, 15% and 30%</span>
    </div>
    <div class="lx-scroll">
      <table class="lx-heat">
        <thead><tr>
          <th scope="col">Measure</th>
          <th scope="col">Boomers<small>born 1960, 30s in 1990-1999</small></th>
          <th scope="col">Gen X<small>born 1970, 30s in 2000-2009</small></th>
          <th scope="col">Millennials<small>born 1985, 30s in 2015-2024</small></th>
          <th scope="col">Gen Z, projected<small>born 1995, 30s from 2025</small></th>
        </tr></thead>
        <tbody data-draw="heat" data-source="changes"></tbody>
      </table>
    </div>
  </section>

"""
s = s[:start] + heat + s[end:]

css = """.lx-scroll{overflow-x:auto}
.lx-heat{border-collapse:separate;border-spacing:3px;width:100%;min-width:640px;font-variant-numeric:tabular-nums}
.lx-heat th{font-size:14px;font-weight:var(--cds-font-weight-medium);text-align:left;vertical-align:bottom;padding:4px 8px}
.lx-heat th small{display:block;font-weight:400;font-size:13px;color:var(--color-fg-muted)}
.lx-heat td{padding:8px 10px;border-radius:4px;vertical-align:top;font-size:14px;line-height:1.3}
.lx-heat td.m{background:none;padding-left:0;width:28%}
.lx-heat td.m small{display:block;color:var(--color-fg-muted);font-size:13px}
.lx-heat td .v{font-size:16px;font-weight:var(--cds-font-weight-medium);display:block}
.lx-heat td .c{display:block;font-size:13px}
.lx-heat td .o{display:block;font-size:13px;color:var(--color-fg-muted);margin-top:2px}
.lx-heat tr.g td{padding:14px 0 2px;font-size:13px;font-weight:var(--cds-font-weight-medium);color:var(--color-fg-muted);background:none}
.lx-heat td.base{box-shadow:inset 0 0 0 1px var(--color-border-line)}
.lx-heat td.none{color:var(--color-fg-muted);background:none;box-shadow:inset 0 0 0 1px var(--color-border-line)}
.lx-heat td.proj{background-image:repeating-linear-gradient(135deg,color-mix(in srgb,var(--color-fg) 10%,transparent) 0 2px,transparent 2px 7px)}
.n0{background-color:color-mix(in srgb,var(--color-fg) 7%,transparent)}
.w1{background-color:color-mix(in srgb,#ec4647 18%,transparent)}
.w2{background-color:color-mix(in srgb,#ec4647 34%,transparent)}
.w3{background-color:color-mix(in srgb,#ec4647 52%,transparent)}
.b1{background-color:color-mix(in srgb,#257de0 18%,transparent)}
.b2{background-color:color-mix(in srgb,#257de0 34%,transparent)}
.b3{background-color:color-mix(in srgb,#257de0 52%,transparent)}
.lx-legend{display:flex;flex-wrap:wrap;align-items:center;gap:3px;font-size:13px;color:var(--color-fg-muted);margin-bottom:var(--cds-gap-md)}
.lx-legend .h{display:inline-block;width:30px;height:14px;border-radius:2px}
.lx-legend>span:first-child{margin-right:6px}
.lx-legend-note{margin-left:var(--cds-gap-md)}
"""
s = s.replace(".lx-bad{color:var(--color-bad)}", css + ".lx-bad{color:var(--color-bad)}")

a = s.index("  const REF = {value: '1970'};")
b = s.index("  const pctUnits")
s = s[:a] + s[b:]

a = s.index("  dash.draw('bars', (el) => {")
b = s.index("  dash.draw('multiples'")
heatjs = """  const bin = (w) => w == null ? '' : w >= 30 ? 'w3' : w >= 15 ? 'w2' : w >= 5 ? 'w1' : w > -5 ? 'n0' : w > -15 ? 'b1' : w > -30 ? 'b2' : 'b3';
  const GENS = [['boomer', 1960], ['genx', 1970], ['millennial', 1985], ['genz', 1995]];
  dash.draw('heat', (el) => {
    const d = dash.data('changes');
    el.replaceChildren();
    if (d.status !== 'ok') {
      if (d.status === 'error') { const tr = el.insertRow(); const td = tr.insertCell(); td.colSpan = 5; td.textContent = 'This table could not load its data.'; }
      return;
    }
    let subj = null;
    for (const r of d.data) {
      if (r.subject !== subj) {
        subj = r.subject;
        const g = el.insertRow(); g.className = 'g';
        const td = g.insertCell(); td.colSpan = 5; td.textContent = subj;
      }
      const tr = el.insertRow();
      const m = tr.insertCell(); m.className = 'm'; m.textContent = r.label;
      const u = document.createElement('small'); u.textContent = r.unit; m.appendChild(u);
      for (const [gen, co] of GENS) {
        const td = tr.insertCell();
        const v = r[gen + '_value'], w = r[gen + '_chg'];
        const isBase = r.baseline === co;
        const usable = gen === 'genz' ? v != null : v != null && r[gen + '_full'];
        if (!usable) {
          td.className = 'none' + (gen === 'genz' ? ' proj' : '');
          td.textContent = gen === 'genz' ? 'no projection' : 'no data';
        } else {
          td.className = (isBase ? 'base' : bin(w)) + (gen === 'genz' ? ' proj' : '');
          const vs = document.createElement('span'); vs.className = 'v';
          vs.textContent = fmt(v, r.unit);
          vs.dataset.source = 'changes'; vs.dataset.field = gen + '_value'; vs.dataset.where = 'id=' + encodeURIComponent(r.id);
          const cs = document.createElement('span'); cs.className = 'c';
          cs.textContent = isBase ? 'starting point' : words(w);
          td.append(vs, cs);
        }
        if (gen === 'genz' && r.genz_obs != null) {
          const o = document.createElement('span'); o.className = 'o';
          o.textContent = '2025, at 30: ' + fmt(r.genz_obs, r.unit);
          o.dataset.source = 'changes'; o.dataset.field = 'genz_obs'; o.dataset.where = 'id=' + encodeURIComponent(r.id);
          td.appendChild(o);
        }
      }
    }
  });

"""
s = s[:a] + heatjs + s[b:]

s = s.replace("    for (const ch of c.data) {\n      const pts",
              "    for (const ch of c.data.filter((r) => r.id !== 'P1')) {\n      const pts")
s = s.replace("<h1>Millennials in their 30s vs Gen X: what got better, what got worse</h1>",
              "<h1>Four generations in their 30s: what got better, what got worse</h1>")
note = ("      <li>Gen Z projection: each measure's change per birth year from Gen X to millennials, compounded for ten more years; shares capped at 100%. "
        "It shows where trends lead if nothing changes, not a forecast. Several measures turned around inside the millennial decade "
        "(mortgage rates, tuition relative to pay, credit-card delinquency), so their projections are the least reliable.</li>\n"
        "      <li>Mobility: share of each birth cohort earning more than their parents at about 30 (Chetty et al., 2017). Data end with people born in 1984.</li>\n"
        "      <li>Most rows cover all ages")
s = s.replace("      <li>Most rows cover all ages", note)

(P / "index.html").write_text(s)
(P / "index.doc.json").write_text(json.dumps({"text": s}))
print("ok", "REF" in s, "'bars'" in s, s.count("data-draw="))
