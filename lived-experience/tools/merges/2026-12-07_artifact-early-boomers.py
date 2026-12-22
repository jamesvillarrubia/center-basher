"""One-off edit (author, 2026-12-07): add early boomers (born 1950, 30s in 1980-1989) to the page."""
import json
from pathlib import Path

P = Path(__file__).resolve().parents[2] / "report" / "artifact"
s = (P / "index.html").read_text()


def rep(old, new, count=1):
    global s
    assert s.count(old) >= count, old[:80]
    s = s.replace(old, new) if count == -1 else s.replace(old, new, count)


rep('<thead><tr><th scope="col">Line</th><th scope="col">Late boomers<small>born 1960, 30s in 1990-1999</small></th>',
    '<thead><tr><th scope="col">Line</th><th scope="col">Early boomers<small>born 1950, 30s in 1980-1989</small></th><th scope="col">Late boomers<small>born 1960, 30s in 1990-1999</small></th>')
rep('          <th scope="col">Boomers<small>born 1960, 30s in 1990-1999</small></th>',
    '          <th scope="col">Early boomers<small>born 1950, 30s in 1980-1989</small></th>\n          <th scope="col">Late boomers<small>born 1960, 30s in 1990-1999</small></th>')
rep("    const gens = ['boomer', 'genx', 'millennial'];", "    const gens = ['boomer50', 'boomer', 'genx', 'millennial'];")
rep("Math.abs(r[g] - r.boomer)", "Math.abs(r[g] - r.boomer50)")
rep("        if (g !== 'boomer') {\n          const delta = v - r.boomer;",
    "        if (g !== 'boomer50') {\n          const delta = v - r.boomer50;")
rep("sm.textContent = `${delta >= 0 ? '+' : '−'}${money(Math.abs(delta))} vs late boomers`;",
    "sm.textContent = `${delta >= 0 ? '+' : '−'}${money(Math.abs(delta))} vs early boomers`;")
rep("td.colSpan = 4; td.textContent = 'This table could not load its data.'; }\n      return;\n    }\n    const gens",
    "td.colSpan = 5; td.textContent = 'This table could not load its data.'; }\n      return;\n    }\n    const gens")
rep("  const GENS = [['boomer', 1960], ['genx', 1970], ['millennial', 1985], ['genz', 1995]];",
    "  const GENS = [['boomer50', 1950], ['boomer', 1960], ['genx', 1970], ['millennial', 1985], ['genz', 1995]];")
rep("['boomer', 'genx', 'millennial'].map((g) => r[g + '_usd'])", "['boomer50', 'boomer', 'genx', 'millennial'].map((g) => r[g + '_usd'])")
rep("for (const g of ['boomer', 'genx', 'millennial', 'genz'])", "for (const g of ['boomer50', 'boomer', 'genx', 'millennial', 'genz'])")
rep("const measured = ['boomer', 'genx', 'millennial'].map(usdOf)", "const measured = ['boomer50', 'boomer', 'genx', 'millennial'].map(usdOf)")
s = s.replace("td.colSpan = 5; td.textContent = 'This table could not load its data.';", "td.colSpan = 6; td.textContent = 'This table could not load its data.';")
s = s.replace("Average over each generation's 30s. Income is the median for householders 25-44.",
              "Average over each generation's 30s. Income is the median for householders 25-44. Changes are measured against early boomers.")
s = s.replace("compared with late boomers; green the reverse.", "compared with early boomers; green the reverse.")
(P / "index.html").write_text(s)
(P / "index.doc.json").write_text(json.dumps({"text": s}))
print("ok", s.count("boomer50"))
