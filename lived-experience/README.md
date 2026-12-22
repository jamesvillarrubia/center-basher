# Lived-experience report card

A report card that grades whether life got better or worse for working-age
American parents since 1990, measured by required costs (housing, childcare,
health coverage, school, commuting, debt) against pay. Spec and method:
[reqts/spec.md](reqts/spec.md). Current draft: [report/report-card.md](report/report-card.md),
with findings in [report/draft-narrative.md](report/draft-narrative.md).

## Commands

Python is the repo's anaconda interpreter (`/opt/homebrew/anaconda3/bin/python`),
which has pandas, PyYAML, requests, and pytest. Run from this directory.

```bash
python -m pipeline fetch              # download FRED + BLS sources to data/raw/
python -m pipeline run                # compute; cached steps are skipped
python -m pipeline status             # each step's hash, cached or stale
python -m pipeline impact A-004       # rows and steps an assumption reaches
python -m pipeline register           # regenerate assumptions/REGISTER.md
python tools/build_prompt.py R-01     # full research-agent brief for a task
python tools/ask_perplexity.py R-01 --task   # needs PERPLEXITY_API_KEY
python -m pytest -q tests
```

## Files to edit

- `assumptions/register.yaml`: assumptions, evidence, constraints. Changing a
  `statement`, `parameter`, or `status` reruns the steps that read it.
- `config/indicators.yaml`: report-card rows.
- `pipeline/dag.yaml`: data sources and steps.
- `research/tasks.yaml` and `research/checklist.md`: research queue.

Generated files (do not hand-edit): `assumptions/REGISTER.md`,
`research/prompts/R-*.md`, `report/report-card.md`, `report/changes.md`.
