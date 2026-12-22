# Spec: report card for the working-age American

This project grades whether life got better or worse for working-age families
raising children in the US, from 1990 to today, using costs a family cannot
avoid rather than the average consumer's basket. It exists because headline
numbers (GDP, stock prices, real median income) have risen while many parents
report that housing, childcare, school, and debt feel harder to manage, and
CPI does not measure that experience directly.

Status: draft v1, 2026-12-07. Owner: project author. Subproject of center-basher.

## 1. Question and hypothesis

**Question.** For a parent aged 30 to 40 with young children, did the costs of
required things (housing, childcare, health coverage, education, commuting,
debt service) take more or less of their pay and time than for the same-age
parent in 1990 and 2005?

**Hypothesis under test.** Required costs rose faster than pay, while
discretionary goods (electronics, entertainment) got cheaper. The cheaper
goods do not offset the required costs, because a family buys one dwelling
and one childcare slot regardless of what a TV costs.

The project tests the hypothesis; it does not assume it. Per center-basher
`CLAUDE.md` §3 and §4, a row that contradicts the hypothesis stays on the card,
and the narrative states the contradiction in an `[Claude: honest correction]`
block.

## 2. Audience and output

- **Audience.** Members of Congress and staff, journalists, and a skeptical
  expert reviewer who knows the CPI literature.
- **Output.** A report card: one letter grade per subject against each
  baseline year, with every grade traceable to raw values, sources, and
  assumption IDs. Draft lives at `report/report-card.md` (generated) and
  `report/draft-narrative.md` (written).

## 3. Reference household (A-001)

Two parents aged 30 to 40, two children with the youngest under 5, metro
area, both parents working on site (A-015). Variants for single parents and
one-child families are reported in v2.

Draft v1 cannot apply this profile; it uses national aggregates (A-017).

## 4. Subjects and indicators

`config/indicators.yaml` defines every row. Each row has a subject, a unit, a
direction, a basket class (headline, required, discretionary; A-009), sources,
assumptions, and either a formula (computed) or a research task (pending).

| Subject | Graded rows | Measures |
|---|---|---|
| Headline economy | W1, W2 | Real median weekly earnings; real median household income |
| Housing | H1-H5 | Mortgage payment share; down payment in months of income; rent vs earnings; homeownership under 35; rent at fixed size |
| Family formation | F1-F3 | Childcare price vs earnings; infant-care price share; ideal-vs-actual children gap |
| Education | E1, E2 | Sticker tuition vs earnings; net price in weeks of earnings |
| Health | M1, M2 | Worker premium plus deductible share; ages 25-54 death rate |
| Time | T1 | Commute hours per year, on-site worker |
| Financial security | S1, S2 | Debt service ratio; $400 emergency coverage |
| Mobility | P1 | Share earning more than parents at 30 |
| Leisure and goods | L1, L2 | TV price vs earnings; discretionary income after the required basket |

Context rows (X1 health insurance CPI, X2 internet CPI, T2 weekly hours) show
their numbers and are never graded; each carries a note saying why.

## 5. Method

### 5.1 Measures

1. **Burden share.** Annual cost of a required item divided by income, in
   percent (H1, F2, M1). Preferred form; needs a price level.
2. **Months or weeks of income.** A lump cost divided by monthly or weekly
   income (H2, E2).
3. **Relative price index.** A CPI component divided by median full-time
   earnings, 1990 = 100 (H3, F1, E1, L1). Shows whether a price outran pay,
   not how large the burden is (A-003). Burden-share rows replace these as
   research lands.
4. **Direct outcome.** A rate measured as-is (S1, M2, P1).

### 5.2 Denominators (A-002)

Per-worker: BLS median usual weekly earnings, full-time wage and salary
workers. Per-household: Census median household income. v2 replaces both with
each household's own after-tax income from IPUMS microdata.

### 5.3 Cohorts and windows (A-005, A-006, A-019, A-022, A-026)

Changed 2026-12-07 at the author's request: single baseline years carried one
year's conditions (the mortgage rate averaged 10.1% in 1990 and 8.1% over
1990-1999).

- **Unit.** Birth cohorts 1960, 1965, ... 1995, each represented by its first
  birth year. Reference cohorts: 1960 (late boomers, 30s in 1990-1999) and
  1970 (Gen X, 30s in 2000-2009).
- **Windows.** A row's value for a cohort is its mean over the calendar years
  the cohort was 30-39 ("full"), and over ages 30-34 ("matched"), which
  cohorts through 1990 have completed. Cohort-native rows (P1) average birth
  years C to C+4 (A-022).
- **Coverage.** A window counts only when every year has data (A-019).
  Surveys that skip years are filled linearly between observations, never
  past the first or last one (A-026). Partial windows print k/n and get no
  grade.
- **Headline comparisons.** Born 1985 over ages 30-39, and born 1990 over ages
  30-34, each against 1960 and 1970. The card also shows full grids for
  every cohort.

### 5.3a Row roles and the fixed basket (A-029 to A-032)

Each row has a role in `config/indicators.yaml`: denominator (pay),
condition (a price or term), outcome (a result for people), response (what
households did), or context. Only conditions and outcomes are graded and
colored; one graded row per concept. The headline condition B1 prices a fixed
1990s basket (housing, health care, transportation, education; CE weights for
households headed by 25-44-year-olds) against median household income growth.
Realized housing spending, doubling up, homeownership, education-debt holding
and delinquency are responses.

### 5.4 Display and grades (A-007, A-008)

The card shows numbers, not letters (author, 2026-12-07): each row's percent
change against the reference cohort, signed so that "worse" means a higher
cost or a lower income, and each subject's count of rows that got worse. The
pipeline still computes letter grades (`grades.csv`, `subjects.csv`); the
`report_card` step's `show_grades` param turns them back on.


Percent change from baseline in the worsening direction:

| Change | Grade |
|---|---|
| below -15% | A |
| -15% to below -5% | B |
| -5% to below +5% | C |
| +5% to below +25% | D |
| +25% or more | F |

Thresholds were set on 2026-12-07 before any grade was computed. Grades
compare a cohort's window mean with a reference cohort's window mean. Subject
grade is the rounded mean on A=4 to F=0 of the subject's graded, computed
rows; if any of those rows lacks a full window for either cohort, the subject
prints "incomplete" (A-008). Multi-row subject cells list each row's grade.

### 5.5 Sensitivity runs (planned, v1.1)

- Windows shifted to ages 28-37 and 32-41 (A-006). A grade that flips is marked fragile.
- Ties (mean of 2.5) rounded down instead of up (A-008).
- Threshold bands at half and double width (A-007).
- 20% down payment and P&I plus tax and insurance (A-004).
- Existing-home price in place of new-home MSPUS (A-004, R-04).

### 5.6 v2: household-level burden (R-17)

The ratio of median cost to median income describes no real family (A-017).
v2 computes each household's burden from IPUMS ACS/CPS microdata, filters to
the A-001 profile, and reports the median and the 25th and 75th percentiles
of those ratios. County childcare prices (R-02) and KFF premiums (R-01) attach
to each household by location and coverage type.

## 6. Data and pipeline

### 6.1 Layout

```
lived-experience/
  reqts/spec.md                 this file
  assumptions/register.yaml     assumption register (source of truth)
  assumptions/REGISTER.md       generated view
  config/indicators.yaml        report-card rows
  pipeline/dag.yaml             sources and steps
  pipeline/core.py              hashed runner
  pipeline/fetch.py             FRED and BLS fetchers
  pipeline/steps/*.py           annual -> indicators -> report_card
  research/tasks.yaml           research tasks R-01..R-17
  research/prompts/             generated agent prompts
  research/findings/            agent output (JSON + summary)
  research/leads/               raw AI-search answers (unverified)
  data/raw/                     public API series (committed); research/ downloads ignored
  data/raw-manifest.json        sha256, URL, rows, fetch time per source
  data/derived/<step>/<hash>/   every step output ever computed
  report/                       generated card, changes, narrative
  tests/                        pytest
```

### 6.2 Hashing and reruns

`python -m pipeline run` computes each step's hash from: the step module's
source, its params, its input hashes (raw file sha256 or upstream step hash),
any config files it reads, and the fingerprints of the assumptions it
declares. A fingerprint covers an assumption's `statement`, `parameter`, and
`status`; edits to evidence fields do not trigger reruns. Output goes to
`data/derived/<step>/<hash>/` with a `manifest.json`; old outputs stay on
disk. `LATEST` and `PREVIOUS` pointers track the current and prior hash.
`data/derived/runs.jsonl` logs every computation.

### 6.3 Downstream impact

- `python -m pipeline impact A-004` lists steps and report-card rows an
  assumption reaches. A source reaches only rows that list it; a step or an
  upstream assumption reaches every computed row the step produces.
- After a rerun, `report/changes.md` lists every value and grade that moved
  since the previous card.
- `REGISTER.md` shows each assumption's reach.

### 6.4 Sources and keys

| Source | Access | Status |
|---|---|---|
| FRED `fredgraph.csv` | no key | live |
| BLS API v2 | no key: 25 requests/day, 10-year windows; a free key raises limits | live |
| Census API (ACS, decennial) | free key required since the 2026 check (redirects to `missing_key.html`) | blocked until the author adds `CENSUS_API_KEY` |
| IPUMS USA / CPS | free account, extract by request | v2 |
| CDC WONDER | web query or API, no key | R-07 |
| Perplexity API | `PERPLEXITY_API_KEY` | not set on this machine as of 2026-12-07 |

A researched dataset enters the pipeline as a new `dag.yaml` source (a
`manual` file under `data/raw/` with its sha256 in the manifest, or a new
fetcher), and its indicator flips from `pending` to `computed` with a formula.

## 7. Research workflow

1. Pick an open task from `research/checklist.md`.
2. `python tools/build_prompt.py R-0x` prints the full brief: shared rules
   (`research/prompts/_preamble.md`) plus the task.
3. Run it in any of three ways: a Claude subagent (Sonnet, with web search),
   the Perplexity web app (paste the brief), or
   `python tools/ask_perplexity.py R-0x --task` (saves to `research/leads/`).
4. AI-search answers are leads (A-018). The agent opens each primary source,
   downloads the data file, and records URL, table, retrieval date, and sha256
   in `research/findings/R-0x.json`.
5. Claude (parent) reviews the findings, applies accepted `register_updates`
   to `register.yaml` with a dated `history` line, adds the source to the DAG,
   flips the indicator to computed, reruns, and reads `report/changes.md`.

## 8. Non-goals

- Forecasts or policy recommendations in v1. The card grades; it does not prescribe.
- Retiree outcomes, except where they shape worker costs (payroll taxes, premiums).
- State-level cards in v1 (county childcare data make this possible later).
- A web page. The site in `web/` is a separate decision.

## 9. Done when

- v1 draft: `python -m pipeline run` produces `report/report-card.md` with
  every computed row sourced and every pending row naming its task. **Done
  2026-12-07** (first pass 12 computed rows; after R-01, R-06, R-07, R-08, R-09 merged, 19 computed and 7 pending).
- v1: R-01, R-02, R-03, R-04, R-05, R-06, R-07 findings merged; every subject
  has at least one graded computed row; sensitivity runs in §5.5 reported.
- v2: microdata burden medians and percentiles replace aggregate rows for
  housing, childcare, and commute; A-017 retired.
- Every assumption in `register.yaml` has at least one verified source or a
  stated reason it has none.
