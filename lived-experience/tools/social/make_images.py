"""Shareable images (1600x900 PNG) from the artifact's budget table.

    /opt/homebrew/anaconda3/bin/python tools/social/make_images.py

Reads report/artifact/budget.json (written by tools/analysis/budget_dollars.py) and
writes report/social/1-share.png, 2-drivers.png, 3-raise.png. Shares follow A-046.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "report" / "social"
OUT.mkdir(parents=True, exist_ok=True)
rows = {r["line"]: r for r in json.loads((ROOT / "report/artifact/budget.json").read_text())["rows"]}

for f in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"):
    if Path(f).exists():
        font_manager.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Arial", "font.size": 20, "text.parse_math": False})

BG, INK, MUTED, RED, GREEN, GREY = "#ffffff", "#111111", "#6b6b6b", "#d93a3b", "#12a150", "#d9d9d9"
GENS = [("boomer50", "Early boomers", "born 1950\n30s in the 1980s"),
        ("boomer", "Late boomers", "born 1960\n30s in the 1990s"),
        ("genx", "Gen X", "born 1970\n30s in the 2000s"),
        ("millennial", "Millennials", "born 1985\n30s in 2015-24")]
inc = rows["Income"]
share = lambda line, g: rows[line][g] / inc[g] * 100
SOURCE = ("Fixed basket: what married couples with a child under 6 bought in the 1990s (BLS Consumer Expenditure Survey), "
          "priced with BLS CPI, KFF family premiums, SCF student debt.\nIncome: Census median, householders 25-44, 2025 dollars. "
          "Each generation averaged over ages 30-39.")


def frame(title, sub):
    fig = plt.figure(figsize=(16, 9), dpi=100, facecolor=BG)
    fig.text(0.05, 0.91, title, fontsize=40, weight="bold", color=INK, va="top")
    fig.text(0.05, 0.80 - 0.065 * title.count("\n"), sub, fontsize=22, color=MUTED, va="top", linespacing=1.35)
    fig.text(0.05, 0.035, SOURCE, fontsize=12.5, color=MUTED, va="bottom", linespacing=1.4)
    return fig


def clean(ax):
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)


# 1. Basket share vs left over, stacked to 100%
fig = frame(f"A young family's basics took {share('Basket total', 'boomer50'):.0f}% of income.\n"
            f"For millennials: {share('Basket total', 'millennial'):.0f}%.",
            "Housing, health premiums, transportation, childcare and school, in the amounts a 1990s young family bought,\nas a share of household income during each generation's 30s")
ax = fig.add_axes([0.05, 0.22, 0.9, 0.42]); clean(ax)
for i, (g, name, years) in enumerate(GENS):
    b = share("Basket total", g)
    ax.bar(i, b, width=0.62, color=RED if i else "#e9a0a0")
    ax.bar(i, 100 - b, bottom=b, width=0.62, color=GREY)
    ax.text(i, b / 2, f"{b:.0f}%", ha="center", va="center", fontsize=32, weight="bold", color="white")
    ax.text(i, b + (100 - b) / 2, f"{100 - b:.0f}%\nleft", ha="center", va="center", fontsize=20, color=INK)
ax.set_xticks(range(4), [f"{n}\n{y}" for _, n, y in GENS], fontsize=17, color=INK)
ax.set_yticks([]); ax.set_ylim(0, 100); ax.set_xlim(-0.5, 3.5)
fig.savefig(OUT / "1-share.png", facecolor=BG); plt.close(fig)

# 2. What drove it: change in points of income, millennials vs early boomers
items = ["Health coverage", "Childcare", "Housing", "Student loan payments", "Tuition and school fees", "Transportation"]
labels = {"Health coverage": "Health insurance premiums", "Student loan payments": "Student loan payments",
          "Tuition and school fees": "Tuition and school fees"}
pts = [share(k, "millennial") - share(k, "boomer50") for k in items]
total = share("Basket total", "millennial") - share("Basket total", "boomer50")
fig = frame(f"Millennials lost {total:.1f} points of income to the same basket",
            "Change in each cost as a share of income, millennials' 30s vs early boomers' 30s (percentage points)")
ax = fig.add_axes([0.33, 0.17, 0.6, 0.56]); clean(ax)
y = list(range(len(items)))[::-1]
ax.barh(y, pts, color=[RED if p > 0 else GREEN for p in pts], height=0.62)
for yy, p in zip(y, pts):
    ax.text(p + (0.12 if p > 0 else -0.12), yy, f"{'+' if p > 0 else '−'}{abs(p):.1f}", va="center",
            ha="left" if p > 0 else "right", fontsize=24, weight="bold", color=INK)
ax.set_yticks(y, [labels.get(k, k) for k in items], fontsize=22, color=INK)
ax.axvline(0, color=INK, lw=1.2); ax.set_xticks([]); ax.set_xlim(min(pts) - 1.3, max(pts) + 1.3)
fig.savefig(OUT / "2-drivers.png", facecolor=BG); plt.close(fig)

# 3. The raise and where it went, dollars, millennials vs early boomers
raise_ = inc["millennial"] - inc["boomer50"]
cost = rows["Basket total"]["millennial"] - rows["Basket total"]["boomer50"]
kept = raise_ - cost
k1000 = lambda v: f"${round(v / 100) * 100:,.0f}"
title = (f"Millennials got a {k1000(raise_)} raise. They kept none of it." if kept <= 0.05 * raise_ else
         f"Millennials got a {k1000(raise_)} raise.\nThe basics took {k1000(cost)} of it.")
fig = frame(title,
            "Median household income, millennials' 30s vs early boomers' 30s, per year, 2025 dollars")
ax = fig.add_axes([0.05, 0.17, 0.9, 0.55]); clean(ax); ax.axis("off")
r100 = lambda v: round(v / 100) * 100
cards = [(f"+${r100(raise_):,.0f}", "more household income", GREEN),
         (f"+${r100(cost):,.0f}", "more for the same basics", RED),
         (f"{'−' if kept < 0 else '+'}${r100(abs(kept)):,.0f}", "change in what's left over", INK)]
for i, (num, lab, c) in enumerate(cards):
    x = 0.17 + i * 0.33
    ax.text(x, 0.62, num, ha="center", va="center", fontsize=64, weight="bold", color=c, transform=ax.transAxes)
    ax.text(x, 0.33, lab, ha="center", va="center", fontsize=26, color=INK, transform=ax.transAxes)
fig.savefig(OUT / "3-raise.png", facecolor=BG); plt.close(fig)
print("wrote", *sorted(p.name for p in OUT.glob("*.png")))
