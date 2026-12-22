"""Collapse every raw series to calendar-year averages (assumption A-005).

A year counts only when its observations cover the year: 12 monthly, 4 quarterly,
45+ weekly, or 1 annual value. Partial years (the current year) are dropped.
"""
import pandas as pd

MIN_OBS = {"annual": 1, "quarterly": 4, "monthly": 12, "weekly": 45}


def frequency(dates: pd.Series) -> str:
    per_year = dates.dt.year.value_counts().median()
    if per_year >= 40:
        return "weekly"
    if per_year >= 10:
        return "monthly"
    if per_year >= 3:
        return "quarterly"
    return "annual"


def run(ctx):
    complete_only = ctx.assumption("A-005")["complete_years_only"]
    frames = []
    for key in ctx._project.dag["steps"]["annual"]["inputs"]:
        df = pd.read_csv(ctx.input(key), parse_dates=["date"])
        df["value"] = pd.to_numeric(df["value"], errors="coerce")
        df = df.dropna()
        freq = frequency(df["date"])
        g = df.groupby(df["date"].dt.year)["value"].agg(["mean", "count"]).reset_index()
        g.columns = ["year", "value", "n_obs"]
        if complete_only:
            g = g[g["n_obs"] >= MIN_OBS[freq]]
        g.insert(0, "series", key.split(":", 1)[1])
        g["frequency"] = freq
        frames.append(g)
    out = pd.concat(frames, ignore_index=True)
    out.to_csv(ctx.out_dir / "annual.csv", index=False)
