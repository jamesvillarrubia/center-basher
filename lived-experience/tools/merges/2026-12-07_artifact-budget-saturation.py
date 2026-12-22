"""One-off edit (author, 2026-12-07): hue = generation ranking within the row, saturation = the row's
weight in a young family's budget (B3 1990s weights; square-root scale so small items stay visible)."""
import json
from pathlib import Path

P = Path(__file__).resolve().parents[2] / "report" / "artifact"
s = (P / "index.html").read_text()


def rep(old, new):
    global s
    assert old in s, old[:80]
    s = s.replace(old, new, 1)


rep("""        return `color-mix(in srgb, ${mix} 45%, transparent)`;""",
    """        return `color-mix(in srgb, ${mix} ${alpha}%, transparent)`;""")
rep("""      const tint = (x) => {
        if (x == null || !(hi > lo)) return 'color-mix(in srgb, #e0a800 30%, transparent)';""",
    """      // saturation: share of a young family's 1990s budget (100 = pay or a whole basket); non-spending rows faint
      const bw = r.budget_weight;
      const alpha = bw == null ? 12 : Math.round(14 + 51 * Math.sqrt(Math.min(bw, 30) / 30));
      const tint = (x) => {
        if (x == null || !(hi > lo)) return `color-mix(in srgb, #e0a800 ${Math.min(alpha, 30)}%, transparent)`;""")
rep("""      u.textContent = r.unit + (r.role === 'response' ? ', response: not graded' : r.role === 'denominator' ? ', the denominator: not graded' : '');""",
    """      const share = r.budget_weight == null ? 'not a household spending line'
        : r.budget_weight >= 100 ? 'the whole budget'
        : `${r.budget_item}: about ${d3.format('.1f')(r.budget_weight)}% of a young family's 1990s income`;
      u.textContent = r.unit + (r.role === 'response' ? ', response' : r.role === 'denominator' ? ', the denominator' : '') + '. ' + share;""")
rep("""      <span class="lx-legend-note">each row is colored across the generations on its own: green is the generation with the best value for that measure, red the worst.""",
    """      <span class="lx-legend-note">each row is colored across the generations on its own: green is the generation with the best value for that measure, red the worst. Stronger color means a bigger slice of a young family's budget (housing strongest, education faintest; pay and the baskets are the whole budget); rows that are not a spending line are pale.""")
(P / "index.html").write_text(s)
(P / "index.doc.json").write_text(json.dumps({"text": s}))
print("ok")
