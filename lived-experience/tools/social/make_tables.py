"""Full-table images for sharing: the whole report card and the budget-share table.

    /opt/homebrew/anaconda3/bin/python tools/social/make_tables.py

Reads report/artifact/{changes,categories,budget}.json and writes
report/social/4-budget-table.png and report/social/5-report-card.png. Colors follow
the artifact page: A-043 (dollar distance from the row's average, one square-root
scale for the whole card) and A-046 (budget lines as shares of income).
"""
import json
import math
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import to_rgb
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "report" / "artifact"
OUT = ROOT / "report" / "social"
OUT.mkdir(parents=True, exist_ok=True)
load = lambda n: json.loads((ART / n).read_text())["rows"]
changes, categories, budget = load("changes.json"), load("categories.json"), load("budget.json")

for f in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"):
    if Path(f).exists():
        font_manager.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Arial", "text.parse_math": False})

BG, INK, MUTED, RED, GREEN, LINE = "#ffffff", "#111111", "#6b6b6b", "#ec4647", "#12a150", "#e3e3e3"
LET = {"A": "#12a150", "B": "#7fb33a", "C": "#e0a800", "D": "#ee7b2f", "F": "#ec4647"}
GENS = [("boomer50", "Early boomers", "born 1950 · 30s in 1980s"),
        ("boomer", "Late boomers", "born 1960 · 30s in 1990s"),
        ("genx", "Gen X", "born 1970 · 30s in 2000s"),
        ("millennial", "Millennials", "born 1985 · 30s in 2015-24"),
        ("genz", "Gen Z (projected)", "born 1995 · if trends continue")]
SOURCE = ("Each generation averaged over ages 30-39. Sources: Census, BLS (CPI, CE, CPS, ATUS), KFF, Federal Reserve SCF and NY Fed, "
          "CDC WONDER, Chetty et al. 2017. Dollar colors: DOT value of life and time; stocks as 30-year payments at 6%.")


def mix(color, pct):
    """CSS color-mix(color pct%, white)."""
    r, g, b = to_rgb(color)
    a = pct / 100
    return (1 - a + a * r, 1 - a + a * g, 1 - a + a * b)


def fmt(v, unit):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "–"
    if "dollars per week" in unit:
        return f"${v:,.0f}/wk"
    if "dollars" in unit:
        return f"${v / 1000:,.1f}k"
    if unit.startswith("percent"):
        return f"{v:.1f}%"
    if "months" in unit:
        return f"{v:.1f} mo"
    if "years of income" in unit:
        return f"{v:.2f} yrs"
    if "hours" in unit:
        return f"{v:,.0f} h"
    return f"{v:,.0f}"


def words(w):
    if w is None:
        return "no data"
    if abs(w) < 0.5:
        return "no change"
    s = f"{round(abs(w))}% {'worse' if w > 0 else 'better'}"
    return f"about the same ({s})" if abs(w) < 5 else s


# ---------- the whole report card ----------
def report_card():
    W, LABEL_W, COL_W = 2300, 680, 310
    CAT_H, ROW_H, HEAD_H, TOP, BOTTOM = 64, 112, 120, 250, 110
    subjects = []
    for r in changes:
        if not subjects or subjects[-1][0] != r["subject"]:
            subjects.append((r["subject"], []))
        subjects[-1][1].append(r)
    H = TOP + HEAD_H + sum(CAT_H + ROW_H * len(rs) for _, rs in subjects) + BOTTOM
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")

    ax.text(60, 70, "Four generations in their 30s, measure by measure", fontsize=44, weight="bold", color=INK, va="top")
    ax.text(60, 150, "Category grades compare each generation with the average of the four measured generations. "
            "Cells are colored by what the change costs a family per year in dollars,\nred worse, green better, on one scale "
            "for the whole card. Grey rows are context or household choices and are not graded.",
            fontsize=19, color=MUTED, va="top", linespacing=1.4)

    usd_max = 1.0
    for r in changes:
        m = [r.get(g + "_usd") for g, *_ in GENS[:4] if r.get(g + "_usd") is not None]
        if len(m) >= 2:
            mean = sum(m) / len(m)
            for g, *_ in GENS:
                if r.get(g + "_usd") is not None:
                    usd_max = max(usd_max, abs(r[g + "_usd"] - mean))

    y = TOP
    for i, (g, name, sub) in enumerate(GENS):
        x = 60 + LABEL_W + i * COL_W
        ax.text(x + 12, y + 40, name, fontsize=22, weight="bold", color=INK, va="center")
        ax.text(x + 12, y + 78, sub, fontsize=15, color=MUTED, va="center")
    y += HEAD_H

    for subj, rs in subjects:
        ax.add_patch(Rectangle((60, y), LABEL_W + 5 * COL_W, CAT_H, color="#f4f4f4", lw=0))
        ax.text(76, y + CAT_H / 2, subj, fontsize=25, weight="bold", color=INK, va="center")
        for i, (g, *_) in enumerate(GENS):
            rec = next((c for c in categories if c["subject"] == subj and c["gen"] == g), None)
            L = rec["letter"] if rec else None
            x = 60 + LABEL_W + i * COL_W
            if L in LET:
                ax.add_patch(Rectangle((x + 4, y + 6), COL_W - 8, CAT_H - 12, color=mix(LET[L], 70), lw=0))
                ax.text(x + COL_W / 2, y + CAT_H / 2, L, fontsize=28, weight="bold", color=INK, ha="center", va="center")
            else:
                ax.text(x + COL_W / 2, y + CAT_H / 2, "no data", fontsize=16, color=MUTED, ha="center", va="center")
        y += CAT_H
        for r in rs:
            graded = r["role"] in ("condition", "outcome")
            lab_color = INK if graded else MUTED
            ax.text(76, y + 16, textwrap.fill(r["label"], 52), fontsize=17, color=lab_color, va="top", linespacing=1.25,
                    weight="bold" if graded else "normal")
            role = {"response": ", household response", "denominator": ", income", "context": ", context"}.get(r["role"], "")
            ax.text(76, y + ROW_H - 14, r["unit"] + role, fontsize=13, color=MUTED, va="bottom")
            measured = [r.get(g + "_usd") for g, *_ in GENS[:4] if r.get(g + "_usd") is not None]
            mean = sum(measured) / len(measured) if len(measured) >= 2 else None
            for i, (g, *_) in enumerate(GENS):
                x = 60 + LABEL_W + i * COL_W
                v = r.get(g + "_value")
                usable = v is not None and (g == "genz" or r.get(g + "_full"))
                fill = None
                if usable and mean is not None and r.get(g + "_usd") is not None:
                    d = r[g + "_usd"] - mean
                    if abs(d) >= 1:
                        worse = d > 0 if r["higher_is_worse"] else d < 0
                        a = round(6 + 64 * math.sqrt(min(1, abs(d) / usd_max)))
                        if not graded:
                            a = round(a * 0.55)
                        fill = mix(RED if worse else GREEN, a)
                rect = Rectangle((x + 4, y + 4), COL_W - 8, ROW_H - 8, facecolor=fill or BG,
                                 edgecolor=LINE if fill is None else "none", lw=1,
                                 hatch="//" if g == "genz" else None)
                if g == "genz":
                    rect.set_edgecolor("#cfcfcf")
                ax.add_patch(rect)
                if not usable:
                    ax.text(x + COL_W / 2, y + ROW_H / 2, "no projection" if g == "genz" else "no data",
                            fontsize=15, color=MUTED, ha="center", va="center")
                    continue
                ax.text(x + 18, y + 30, fmt(v, r["unit"]), fontsize=22, weight="bold", color=INK, va="center")
                is_base = r.get("baseline") == {"boomer50": 1950, "boomer": 1960, "genx": 1970, "millennial": 1985, "genz": 1995}[g]
                raw = r.get(g + "_raw")
                w = r.get(g + "_chg")
                base_v = r.get({1950: "boomer50", 1960: "boomer", 1970: "genx", 1985: "millennial"}.get(r.get("baseline"), "") + "_value")
                if w is None and base_v and not is_base:  # generations before the starting point: same comparison, other direction
                    w = (v - base_v) / base_v * 100 * (1 if r["higher_is_worse"] else -1)
                    raw = (v - base_v) / base_v * 100
                if is_base:
                    c = "starting point"
                elif graded or r["role"] == "denominator":
                    c = words(w)
                else:
                    c = "" if raw is None else ("no change" if abs(raw) < 0.5 else f"{'up' if raw > 0 else 'down'} {round(abs(raw))}%")
                ax.text(x + 18, y + 62, c, fontsize=15, color=INK, va="center")
                extra = []
                if r.get(g + "_usd") is not None and r["id"] not in ("B1", "B3", "L2") and not (g == "genz" and r.get("genz_obs") is not None):
                    extra.append(f"≈ ${round(r[g + '_usd'] / 10) * 10:,.0f} a year")
                if g == "genz" and r.get("genz_obs") is not None:
                    extra.append(f"observed at 30 (2025): {fmt(r['genz_obs'], r['unit'])}")
                if extra:
                    ax.text(x + 18, y + 90, " · ".join(extra), fontsize=12.5, color=MUTED, va="center")
            ax.plot([60, 60 + LABEL_W + 5 * COL_W], [y + ROW_H, y + ROW_H], color=LINE, lw=1)
            y += ROW_H
    ax.text(60, H - 50, textwrap.fill(SOURCE, 230), fontsize=14, color=MUTED, va="center")
    fig.savefig(OUT / "5-report-card.png", facecolor=BG)
    plt.close(fig)


# ---------- the budget table as shares of income (A-046) ----------
def budget_table():
    gens = GENS[:4]
    inc = next(r for r in budget if r["line"] == "Income")
    W, LABEL_W, COL_W, ROW_H, TOP = 1600, 470, 250, 78, 300
    H = TOP + 90 + ROW_H * len(budget) + 150
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
    ax.text(60, 70, "A young family's basics, as a share of income", fontsize=40, weight="bold", color=INK, va="top")
    ax.text(60, 140, "The housing, health coverage, transportation, childcare and schooling a 1990s young family bought "
            "(married couple, child under 6),\npriced at each generation's prices, against median income of householders 25-44 "
            "in each generation's 30s.\nUnder each share: change from early boomers in percentage points. Red means a cost "
            "took more of income, or less was left.", fontsize=18, color=MUTED, va="top", linespacing=1.45)
    y = TOP
    for i, (g, name, sub) in enumerate(gens):
        x = 60 + LABEL_W + i * COL_W
        ax.text(x + 14, y + 30, name, fontsize=22, weight="bold", color=INK, va="center")
        ax.text(x + 14, y + 64, sub, fontsize=14, color=MUTED, va="center")
    y += 90
    share = lambda r, g: r[g] / inc[g] * 100
    bt = next(r for r in budget if r['line'] == 'Basket total')
    bpts = share(bt, 'millennial') - share(bt, 'boomer50')
    plain = lambda r: r is inc or r["line"] == "Basket total"
    mx = max(abs(share(r, g) - share(r, "boomer50")) for r in budget if not plain(r) for g, *_ in gens[1:])
    for r in budget:
        key = r["line"] == "Left after the same basket"
        if plain(r) or key:
            ax.plot([60, W - 60], [y, y], color=INK, lw=3 if key else 1.5)
        # label sits on the same line as the share it labels (A-046 table)
        ax.text(76, y + (ROW_H / 2 if r is inc else 30), r["line"], fontsize=24 if key else 20, color=INK, va="center",
                weight="bold" if (plain(r) or key) else "normal")
        for i, (g, *_) in enumerate(gens):
            x = 60 + LABEL_W + i * COL_W
            if r is inc:
                ax.text(x + 14, y + ROW_H / 2, f"${round(r[g] / 100) * 100:,.0f}", fontsize=22, weight="bold", color=INK, va="center")
                continue
            p = share(r, g)
            d = p - share(r, "boomer50")
            if g != "boomer50" and not plain(r) and abs(d) >= 0.05:
                worse = d < 0 if r["good_when_higher"] else d > 0
                a = round(8 + 62 * math.sqrt(min(1, abs(d) / mx)))
                ax.add_patch(Rectangle((x + 4, y + 4), COL_W - 8, ROW_H - 8, color=mix(RED if worse else GREEN, a), lw=0))
            ax.text(x + 14, y + 30, f"{p:.1f}%", fontsize=26 if key else 22, weight="bold", color=INK, va="center")
            if g != "boomer50":
                ax.text(x + 14, y + 60, "no change" if abs(d) < 0.05 else f"{'+' if d > 0 else '−'}{abs(d):.1f} pts",
                        fontsize=15, color=INK, va="center")
        y += ROW_H
    ax.text(60, y + 50, "Student loans are each generation's actual borrowing. Income in 2025 dollars. For millennials, "
            f"{bpts:.1f} points of income is about ${round(bpts / 100 * inc['millennial'], -2):,.0f} a year.\n" + textwrap.fill(SOURCE, 150), fontsize=13.5, color=MUTED, va="top", linespacing=1.5)
    fig.savefig(OUT / "4-budget-table.png", facecolor=BG)
    plt.close(fig)


report_card()
budget_table()
print("wrote 4-budget-table.png 5-report-card.png")
