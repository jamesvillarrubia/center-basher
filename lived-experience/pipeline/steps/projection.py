"""Project the born-1995 cohort's 30s (2025-2034) from each row's own recent data (A-028).

The author, 2026-12-07: three generation averages are not enough to predict from, and the observed
value at age 30 (2025) must anchor the path. Each row's projection is the mean over 2025-2034 of
a straight line that starts at the row's latest observed yearly value and has the least-squares
slope of its last 15 years of yearly values. Percent rows are kept within 0-100 and other rows
at or above zero. Cohort-native rows (by birth year) are not projected. Output: projection.csv.
"""
import pandas as pd
import yaml

from pipeline.metrics import anchored_linear_mean


def run(ctx):
    p = ctx.assumption("A-028")
    data = pd.read_csv(ctx.input("indicators") / "indicators.csv")
    cfg = yaml.safe_load(ctx.project_file("config/indicators.yaml").read_text())["indicators"]
    out = []
    for ind in cfg:
        if ind["status"] != "computed" or ind.get("cohort_native"):
            continue
        s = data[data.indicator == ind["id"]].set_index("year")["value"].to_dict()
        pct = str(ind["unit"]).startswith("percent")
        v = anchored_linear_mean(s, p["start"], p["end"], p["trend_years"], lo=0.0, hi=100.0 if pct else None)
        last = max(s) if s else None
        out.append({"id": ind["id"], "cohort": p["projected_cohort"], "projected": v,
                    "anchor_year": last, "anchor_value": s.get(last) if last else None})
    pd.DataFrame(out).to_csv(ctx.out_dir / "projection.csv", index=False)
