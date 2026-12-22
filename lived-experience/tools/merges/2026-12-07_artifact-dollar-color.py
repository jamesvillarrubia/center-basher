"""One-off edit (author, 2026-12-07): detail rows colored by dollar equivalents on one scale across the
whole table; each cell's color is its dollar distance per year from its row's cross-generation average."""
import json
from pathlib import Path

P = Path(__file__).resolve().parents[2] / "report" / "artifact"
s = (P / "index.html").read_text()


def rep(old, new):
    global s
    assert old in s, old[:80]
    s = s.replace(old, new, 1)


a = s.index("      // A-039: each row is its own red-yellow-green scale")
b = s.index("      for (const [gen, co] of GENS) {", a)
s = s[:a] + """      // A-039/A-043: color = dollar distance per year from the row's average across measured generations,
      // signed by direction (red costs more or leaves less, green the reverse), one scale for the whole table
      const usdOf = (g) => r[g + '_usd'];
      const measured = ['boomer', 'genx', 'millennial'].map(usdOf).filter((x) => x != null);
      const rowMean = measured.length >= 2 ? measured.reduce((p, q) => p + q, 0) / measured.length : null;
      const tint = (g) => {
        const u = usdOf(g);
        if (u == null || rowMean == null) return '';
        const delta = u - rowMean;
        if (Math.abs(delta) < 1) return '';
        const worse = r.higher_is_worse ? delta > 0 : delta < 0;
        const a = Math.round(6 + 64 * Math.sqrt(Math.min(1, Math.abs(delta) / USD_MAX)));
        return `color-mix(in srgb, ${worse ? '#ec4647' : '#12a150'} ${a}%, transparent)`;
      };
""" + s[b:]
rep("          td.style.backgroundColor = tint(v);", "          td.style.backgroundColor = tint(gen);")
rep("    let subj = null;", """    // one dollar scale for the whole table: the largest distance from a row's average, any row, any generation
    let USD_MAX = 1;
    for (const r of d.data) {
      const m = ['boomer', 'genx', 'millennial'].map((g) => r[g + '_usd']).filter((x) => x != null);
      if (m.length < 2) continue;
      const mean = m.reduce((p, q) => p + q, 0) / m.length;
      for (const g of ['boomer', 'genx', 'millennial', 'genz']) if (r[g + '_usd'] != null) USD_MAX = Math.max(USD_MAX, Math.abs(r[g + '_usd'] - mean));
    }
    let subj = null;""")
# label: show the dollar basis under each row
rep("""      u.textContent = r.unit + (r.role === 'response' ? ', response' : r.role === 'denominator' ? ', the denominator' : '') + '. ' + share;""",
    """      u.textContent = r.unit + (r.role === 'response' ? ', response' : r.role === 'denominator' ? ', the denominator' : '') + '. '
        + (r.usd_basis ? `Colored by dollars per year: ${r.usd_basis}.` : 'No dollar measure: not colored.');""")
# show the dollar figure under each value
rep("""          td.append(vs, cs);""", """          td.append(vs, cs);
          if (r[gen + '_usd'] != null) {
            const ds = document.createElement('span'); ds.className = 'o';
            ds.textContent = '≈ $' + d3.format(',.0f')(Math.round(r[gen + '_usd'] / 10) * 10) + ' a year';
            td.appendChild(ds);
          }""")
rep("The rows underneath are dimmed detail: within each row, green marks the best generation and red the worst.",
    "The rows underneath are colored in dollars per year (2025 dollars): each cell by how far it sits from its row's average "
    "across the measured generations, on one scale for the whole table (square-root, so smaller swings stay visible). Red means "
    "it costs more or leaves less; green the reverse. The dollar basis is under each row's name; rows with no dollar measure "
    "(living with parents, mobility, TV prices, household responses) are not colored. Original figures are kept; the dollar line "
    "under each value is context.")
(P / "index.html").write_text(s)
(P / "index.doc.json").write_text(json.dumps({"text": s}))
print("ok")
