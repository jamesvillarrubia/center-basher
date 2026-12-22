"""One-off edit (author, 2026-12-07): shade each row on its own scale, so color shows change across
generations (left to right) instead of comparing categories (top to bottom)."""
import json
from pathlib import Path

P = Path(__file__).resolve().parents[2] / "report" / "artifact"
s = (P / "index.html").read_text()


def rep(old, new):
    global s
    assert old in s, old[:80]
    s = s.replace(old, new, 1)


rep("""      for (const [gen, co] of GENS) {
        const td = tr.insertCell();""", """      // A-039: each row is shaded on its own scale; the darkest cell is the row's largest change
      const sized = (g) => (r.role === 'response' ? r[g + '_raw'] : r[g + '_chg']);
      const rowMax = Math.max(0, ...GENS.map(([g]) => Math.abs(sized(g) ?? 0)));
      const tint = (x) => {
        if (x == null || rowMax < 0.5 || Math.abs(x) < 0.5) return '';
        const hue = r.role === 'response' ? '#e0a800' : x > 0 ? '#ec4647' : '#12a150';
        return `color-mix(in srgb, ${hue} ${Math.round(10 + 45 * Math.abs(x) / rowMax)}%, transparent)`;
      };
      for (const [gen, co] of GENS) {
        const td = tr.insertCell();""")
rep("""          const shade = r.role === 'denominator' ? bin(w) : r.role === 'response' ? mag(rawv) : 'ngc';
          td.className = (isBase ? 'base' : graded ? bin(w) : shade) + (gen === 'genz' ? ' proj' : '');""",
    """          td.className = (isBase ? 'base' : 'ngc') + (gen === 'genz' ? ' proj' : '');
          if (!isBase) td.style.backgroundColor = tint(r.role === 'response' ? rawv : w);""")
rep('      <span class="lx-legend-note">steps at 5%, 15% and 30%</span>',
    '      <span class="lx-legend-note">each row is shaded on its own scale: the darkest cell is that row\'s biggest change from its first generation, so read color left to right</span>')
(P / "index.html").write_text(s)
(P / "index.doc.json").write_text(json.dumps({"text": s}))
print("ok")
