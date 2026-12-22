"""One-off edit (author, 2026-12-07): every row is a red-yellow-green scale across generations.
Within a row, the generation with the best value is green, the worst red, the middle yellow."""
import json
from pathlib import Path

P = Path(__file__).resolve().parents[2] / "report" / "artifact"
s = (P / "index.html").read_text()


def rep(old, new):
    global s
    assert old in s, old[:80]
    s = s.replace(old, new, 1)


a = s.index("      // A-039: each row is shaded on its own scale")
b = s.index("      for (const [gen, co] of GENS) {", a)
s = s[:a] + """      // A-039: each row is its own red-yellow-green scale across generations (best green, worst red)
      const vals = GENS.map(([g]) => (g === 'genz' ? r.genz_value : (r[g + '_full'] ? r[g + '_value'] : null))).filter((x) => x != null);
      const lo = Math.min(...vals), hi = Math.max(...vals);
      const tint = (x) => {
        if (x == null || !(hi > lo)) return 'color-mix(in srgb, #e0a800 30%, transparent)';
        let good = (x - lo) / (hi - lo);
        if (r.higher_is_worse) good = 1 - good;
        const mix = good < 0.5
          ? `color-mix(in srgb, #ec4647 ${Math.round((1 - good * 2) * 100)}%, #e0a800)`
          : `color-mix(in srgb, #12a150 ${Math.round((good - 0.5) * 200)}%, #e0a800)`;
        return `color-mix(in srgb, ${mix} 45%, transparent)`;
      };
""" + s[b:]
rep("          if (!isBase) td.style.backgroundColor = tint(r.role === 'response' ? rawv : w);",
    "          td.style.backgroundColor = tint(v);")
a = s.index('    <div class="lx-legend" aria-hidden="true">')
b = s.index('    <div class="lx-scroll">', a)
s = s[:a] + """    <div class="lx-legend" aria-hidden="true">
      <span>Worst in the row</span><i class="h" style="background:color-mix(in srgb,#ec4647 45%,transparent)"></i><i class="h" style="background:color-mix(in srgb,#e0a800 45%,transparent)"></i><i class="h" style="background:color-mix(in srgb,#12a150 45%,transparent)"></i><span>Best in the row</span>
      <span class="lx-legend-note">each row is colored across the generations on its own: green is the generation with the best value for that measure, red the worst. Italic rows are household responses; pay rows are not counted in the totals.</span>
    </div>
""" + s[b:]
(P / "index.html").write_text(s)
(P / "index.doc.json").write_text(json.dumps({"text": s}))
print("ok")
