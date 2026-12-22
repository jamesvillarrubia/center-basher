"""Grade birth cohorts over their 30s and write the report card (A-006).

For each row and cohort, the value is the row's mean over the calendar years the
cohort was 30-39 ("full") and 30-34 ("matched"); cohort-native rows (P1) average
birth years C..C+4 instead (A-022). A window counts only with full coverage
(A-019), after linear fill for sparse surveys (A-026). Each later cohort is
graded against the reference cohorts (1960, 1970) by percent change (A-007).
A subject is incomplete when any computed row lacks a grade (A-008).

Outputs (step hash dir): cells.csv, grades.csv, subjects.csv, card.md.
Also writes report/report-card.md and, when a previous card exists, report/changes.md.
"""
from datetime import date

import pandas as pd
import yaml

from pipeline.metrics import describe_change, grade, pct_change, subject_grade, window_mean, worse_pct

SUBJECT_ORDER = [
    "Bottom line", "Housing", "Family formation", "Education", "Health",
    "Time", "Credit and savings", "Mobility", "Leisure and goods",
]
WINDOW_LABEL = {"full": "ages 30-39", "matched": "ages 30-34"}


def run(ctx):
    data = pd.read_csv(ctx.input("indicators") / "indicators.csv")
    config = yaml.safe_load(ctx.project_file("config/indicators.yaml").read_text())["indicators"]
    design = ctx.assumption("A-006")
    thresholds = ctx.assumption("A-007")
    require_all = ctx.assumption("A-008")["require_all"]
    min_cov = ctx.assumption("A-019")["min_coverage"]
    span = ctx.assumption("A-022")["cohort_span"]
    ctx.assumption("A-026")  # interpolation rule, applied per row via `interpolate`
    band = ctx.assumption("A-033")["band_pct"]
    cohorts, refs, windows = design["cohorts"], design["references"], design["windows"]

    cells = []
    for ind in config:
        s = data[data["indicator"] == ind["id"]].set_index("year")["value"].to_dict()
        for c in cohorts:
            for w, (a0, a1) in windows.items():
                start, end = (c, c + span - 1) if ind.get("cohort_native") else (c + a0, c + a1)
                v, k, n = window_mean(s, start, end, interpolate=bool(ind.get("interpolate"))) if s else (None, 0, end - start + 1)
                excl = (ind.get("formula") or {}).get("exclude")
                if excl:  # years removed on purpose (A-034) do not count against coverage
                    n -= sum(1 for y in ctx.assumption(excl)["years"] if start <= y <= end)
                cells.append({"id": ind["id"], "cohort": c, "window": w, "start": start, "end": end,
                              "value": v, "covered": k, "years": n, "full": n > 0 and k / n >= min_cov})
    cells = pd.DataFrame(cells)
    cells.to_csv(ctx.out_dir / "cells.csv", index=False)

    look = {(r.id, r.cohort, r.window): r for r in cells.itertuples()}
    grades = []
    for ind in config:
        if ind["kind"] != "graded" or ind["status"] != "computed":
            continue
        for w in windows:
            for ref in refs:
                for c in cohorts:
                    if c <= ref:
                        continue
                    a, b = look[(ind["id"], ref, w)], look[(ind["id"], c, w)]
                    if a.full and b.full:
                        chg = pct_change(a.value, b.value)
                        g = grade(chg, ind["higher_is_worse"], thresholds)
                    else:
                        chg, g = None, "n/a"
                    grades.append({"id": ind["id"], "subject": ind["subject"], "window": w,
                                   "reference": ref, "cohort": c, "change": chg,
                                   "worse_pct": worse_pct(chg, ind["higher_is_worse"]), "grade": g})
    grades = pd.DataFrame(grades)
    grades.to_csv(ctx.out_dir / "grades.csv", index=False)

    subjects = []
    for (subj, w, ref, c), g in grades.groupby(["subject", "window", "reference", "cohort"]):
        subjects.append({"subject": subj, "window": w, "reference": ref, "cohort": c,
                         "grade": subject_grade(list(g["grade"]), require_all=require_all),
                         "rows": ", ".join(f"{i} {'–' if x == 'n/a' else x}" for i, x in zip(g["id"], g["grade"])),
                         "rows_num": "<br>".join(f"{i} {describe_change(w, band)}" for i, w in zip(g["id"], g["worse_pct"])),
                         "n_worse": int((g["worse_pct"] >= band).sum()),
                         "n_better": int((g["worse_pct"] <= -band).sum()),
                         "n_rows": int(g["worse_pct"].notna().sum()), "n_total": len(g)})
    subjects = pd.DataFrame(subjects)
    subjects.to_csv(ctx.out_dir / "subjects.csv", index=False)

    show_grades = bool(ctx.params.get("show_grades", True))
    md = render(config, cells, grades, subjects, cohorts, refs, show_grades)
    (ctx.out_dir / "card.md").write_text(md)
    report_dir = ctx.project_file("report")
    report_dir.mkdir(exist_ok=True)
    (report_dir / "report-card.md").write_text(md)
    write_changes(ctx, grades, subjects, report_dir)


def fmt(v, unit: str) -> str:
    if v is None or pd.isna(v):
        return "–"
    if abs(v) >= 1000:
        return f"{v:,.0f}"
    return f"{v:,.1f}"


def subject_table(subjects, window, ref, cohorts, show_grades=True) -> list[str]:
    cols = [c for c in cohorts if c > ref]
    out = ["| Subject | " + " | ".join(f"born {c}" for c in cols) + " |",
           "|---|" + "---|" * len(cols)]
    for subj in SUBJECT_ORDER:
        sub = subjects[(subjects.subject == subj) & (subjects.window == window) & (subjects.reference == ref)]
        cells = []
        for c in cols:
            r = sub[sub.cohort == c]
            g = r.iloc[0]["grade"] if len(r) else "n/a"
            rows = r.iloc[0]["rows"] if len(r) else ""
            if not show_grades:
                if not len(r):
                    cells.append("–")
                    continue
                x = r.iloc[0]
                head = f"**{x['n_worse']} of {x['n_rows']} worse**" if x["n_rows"] else "**no data**"
                if x["n_rows"] < x["n_total"]:
                    head += f" ({x['n_total'] - x['n_rows']} without data)"
                cells.append(f"{head}<br>{x['rows_num']}")
                continue
            label = {"n/a": "–", "incomplete": "inc."}.get(g, f"**{g}**")
            cells.append(f"{label} ({rows})" if rows and "," in rows else label)
        out.append(f"| {subj} | " + " | ".join(cells) + " |")
    return out


def render(config, cells, grades, subjects, cohorts, refs, show_grades=True) -> str:
    today = date.today().isoformat()
    full_cols = [c for c in cohorts if c + 39 <= 2025]
    matched_extra = [c for c in cohorts if c not in full_cols]
    head_full = max(full_cols)
    head_matched = max(c for c in cohorts if c + 34 <= 2025)
    out = [
        "# Report card: Americans in their 30s, by birth cohort (DRAFT)",
        "",
        f"Generated {today} by `python -m pipeline run`; do not edit by hand. Method:",
        "[reqts/spec.md](../reqts/spec.md). Assumptions: [assumptions/REGISTER.md](../assumptions/REGISTER.md).",
        "",
        "Each value is the average over the years a birth cohort was 30 to 39 (or 30 to 34",
        "for cohorts whose 30s are not finished). Each cohort is compared with people born",
        "in 1960 (30s in 1990-1999) and in 1970 (30s in 2000-2009). \"12% worse\" means the",
        "row moved 12% in the direction that is worse for a family: a higher cost or a lower",
        "income. Subject cells count how many rows got worse and list each row's change.",
        "A window counts only when every year has data (A-019). Letter grades (A-007,",
        "A-008) are computed in grades.csv and subjects.csv but hidden from this card.",
        "Context rows are shown with their values and no comparison.",
        "",
        "**Draft.** Most rows use national series for all ages (A-017); rows built on",
        "age-specific data say so in their label.",
        "",
    ]
    for ref in refs:
        out += [f"## {'Subject grades' if show_grades else 'Change by subject'} vs people born in {ref}", "",
                f"### {WINDOW_LABEL['full'].capitalize()}", ""]
        out += subject_table(subjects, "full", ref, full_cols, show_grades)
        out += ["", f"### {WINDOW_LABEL['matched'].capitalize()}", ""]
        out += subject_table(subjects, "matched", ref, [c for c in cohorts if c + 34 <= 2025], show_grades)
        out += [""]

    look = {(r.id, r.cohort, r.window): r for r in cells.itertuples()}
    gl = {(r.id, r.window, r.reference, r.cohort): r for r in grades.itertuples()}
    out += ["## Rows", "",
            f"Values are 30-39 averages for cohorts born {full_cols[0]}-{full_cols[-1]} and 30-34",
            f"averages for {', '.join(map(str, matched_extra))}. `k/n` marks a window with k of n years of data.",
            f"{'Grade' if show_grades else 'Change'} columns: born {head_full} (30-39) and born {head_matched} (30-34), each vs 1960 and 1970.", ""]
    for subj in SUBJECT_ORDER:
        rows = [i for i in config if i["subject"] == subj]
        if not rows:
            continue
        vcols = [str(c) for c in full_cols] + [f"{c} (30-34)" for c in matched_extra]
        gcols = [f"{head_full} vs {r}" for r in refs] + [f"{head_matched} (30-34) vs {r}" for r in refs]
        out += [f"### {subj}", "", "| ID | Row | " + " | ".join(vcols + gcols) + " |",
                "|---|---|" + "---|" * (len(vcols) + len(gcols))]
        notes = []
        for ind in rows:
            if ind["status"] != "computed":
                out.append(f"| {ind['id']} | {ind['label']} | *pending {ind.get('research', '')}* |"
                           + " |" * (len(vcols) + len(gcols) - 1))
                continue
            vals = []
            for c in full_cols:
                vals.append(cell_text(look[(ind["id"], c, "full")], ind["unit"]))
            for c in matched_extra:
                vals.append(cell_text(look[(ind["id"], c, "matched")], ind["unit"]))
            gs = []
            for w, c in (("full", head_full), ("matched", head_matched)):
                for r in refs:
                    if ind["kind"] != "graded":
                        gs.append("context")
                        continue
                    g = gl.get((ind["id"], w, r, c))
                    if g is None or g.grade == "n/a":
                        gs.append("–")
                    elif not show_grades:
                        gs.append(describe_change(g.worse_pct, 5))
                    else:
                        gs.append(f"**{g.grade}** ({g.change:+.0f}%)")
            out.append(f"| {ind['id']} | {ind['label']} ({ind['unit']}) | " + " | ".join(vals + gs) + " |")
            if ind.get("note"):
                notes.append(f"- {ind['id']}: {ind['note']}")
        out += [""] + notes + ([""] if notes else [])
    return "\n".join(out) + "\n"


def cell_text(cell, unit) -> str:
    if cell.value is None or pd.isna(cell.value):
        return "–"
    t = fmt(cell.value, unit)
    return t if cell.full else f"{t} ({cell.covered}/{cell.years})"


def write_changes(ctx, grades, subjects, report_dir) -> None:
    latest = ctx.out_dir.parent / "LATEST"
    if not latest.exists():
        return
    prev = ctx.out_dir.parent / latest.read_text().strip()
    if prev == ctx.out_dir or not (prev / "subjects.csv").exists():
        (report_dir / "changes.md").write_text(
            f"# Report card changes\n\nPrevious card ({prev.name}) used a different layout; no row-level diff.\n")
        return
    lines = [f"# Report card changes: {prev.name} -> {ctx.out_dir.name}", "",
             "| Item | Window | vs | Cohort | Before | After |", "|---|---|---|---|---|---|"]
    for name, cur, key in (("subjects", subjects, "subject"), ("grades", grades, "id")):
        old = pd.read_csv(prev / f"{name}.csv")
        m = cur.merge(old, on=[key, "window", "reference", "cohort"], how="outer", suffixes=("", "_old"))
        for r in m.itertuples():
            if str(r.grade) != str(r.grade_old):
                lines.append(f"| {getattr(r, key)} | {r.window} | {r.reference} | {r.cohort} | {r.grade_old} | {r.grade} |")
    (report_dir / "changes.md").write_text("\n".join(lines) + "\n")
