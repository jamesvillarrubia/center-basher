"""One-off edit of report/artifact/index.html (author, 2026-12-07: some rows had no color).

Pay rows get the better/worse colors (higher pay is better) but stay out of the count.
Response rows get a single violet scale by size of change, since up or down is not
good or bad by itself; the cell text says up or down.
"""
import json
from pathlib import Path

P = Path(__file__).resolve().parents[2] / "report" / "artifact"
s = (P / "index.html").read_text()


def rep(old: str, new: str) -> None:
    global s
    assert old in s, old[:80]
    s = s.replace(old, new, 1)


rep("          td.className = (isBase ? 'base' : graded ? bin(w) : 'ngc') + (gen === 'genz' ? ' proj' : '');",
    "          const rawv = r[gen + '_raw'];\n"
    "          const shade = r.role === 'denominator' ? bin(w) : r.role === 'response' ? mag(rawv) : 'ngc';\n"
    "          td.className = (isBase ? 'base' : graded ? bin(w) : shade) + (gen === 'genz' ? ' proj' : '');")
rep("          cs.textContent = isBase ? 'starting point' : graded ? words(w) :",
    "          cs.textContent = isBase ? 'starting point' : (graded || r.role === 'denominator') ? words(w) :")
rep("  const GENS = [['boomer', 1960],",
    "  const mag = (x) => x == null ? 'ngc' : Math.abs(x) < 5 ? 'n0' : Math.abs(x) < 15 ? 'v1' : Math.abs(x) < 30 ? 'v2' : 'v3';\n"
    "  const GENS = [['boomer', 1960],")
rep(".b1{background-color:", ".v1{background-color:color-mix(in srgb,#e0a800 16%,transparent)}\n"
    ".v2{background-color:color-mix(in srgb,#e0a800 30%,transparent)}\n"
    ".v3{background-color:color-mix(in srgb,#e0a800 46%,transparent)}\n.b1{background-color:")
a = s.index('      <span class="lx-legend-note">')
b = s.index("</span>", a) + 7
s = s[:a] + ('      <span class="lx-legend-note">steps at 5%, 15% and 30%</span>\n'
             '    </div>\n'
             '    <div class="lx-legend" aria-hidden="true">\n'
             '      <span>Moved, neither good nor bad by itself</span><i class="h v1"></i><i class="h v2"></i><i class="h v3"></i>\n'
             '      <span class="lx-legend-note">yellow rows are household responses (italic labels); the cell says whether the number went up or down. '
             'Pay rows are colored but not counted, because pay is what the costs are measured against.</span>') + s[b:]
(P / "index.html").write_text(s)
(P / "index.doc.json").write_text(json.dumps({"text": s}))
print("ok")
