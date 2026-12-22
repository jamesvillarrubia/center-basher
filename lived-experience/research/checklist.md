# Research checklist

Each task's full brief: `python tools/build_prompt.py R-0x` (or the generated
file in `research/prompts/R-0x.md`). Method: [reqts/spec.md](../reqts/spec.md) §7.

## Setup

- [x] Pipeline, register, and draft card running (2026-12-07)
- [ ] Census API key in the environment as `CENSUS_API_KEY` (unblocks R-03, R-06)
- [ ] Perplexity API key as `PERPLEXITY_API_KEY`, or use the Perplexity web app with pasted briefs
- [ ] IPUMS USA and IPUMS CPS accounts (needed for R-17 / v2)
- [ ] BLS API key (optional; raises the 25-requests-per-day limit)

## Tasks

Priority 1 fills subjects with no graded row today. Each box has three stages:
**run** (agent returns findings), **review** (Claude checks every figure against
its file), **merge** (source in DAG, indicator computed, register updated).

| Task | Topic | Rows | Priority | Run | Review | Merge |
|---|---|---|---|---|---|---|
| R-01 | Health coverage cost to worker (KFF, MEPS-IC) | M1 | 1 | [x] | [x] | [x] |
| R-07 | Working-age mortality (CDC WONDER) | M2 | 1 | [x] | [x] | [x] |
| R-06 | Commute and remote work (ACS, NHTS, CPS) | T1 | 1 | [x] | [x] | [x] |
| R-08 | Absolute mobility (Opportunity Insights) | P1 | 1 | [x] | [x] | [x] |
| R-09 | $400 emergency, debt stress by age (SHED, NY Fed, SCF) | S2, S1 | 1 | [x] | [x] | [x] |
| R-02 | Childcare price levels (DOL NDCP) | F2 | 2 | [ ] | [ ] | [ ] |
| R-03 | Rent at fixed size (ACS, AHS) | H5 | 2 | [ ] | [ ] | [ ] |
| R-04 | Homeownership under 35, first-time buyers | H4 | 2 | [ ] | [ ] | [ ] |
| R-05 | College net price and debt | E2 | 2 | [ ] | [ ] | [ ] |
| R-11 | Strongest counterarguments | W1, W2 | 2 | [ ] | [ ] | [ ] |
| R-10 | Existing indexes and their methods | L2 | 3 | [ ] | [ ] | [ ] |
| R-13 | Actual broadband and phone bills | X2 | 3 | [ ] | [ ] | [ ] |
| R-14 | Car ownership cost | new row | 3 | [ ] | [ ] | [ ] |
| R-15 | USDA food plan, family of four | new row | 3 | [ ] | [ ] | [ ] |
| R-16 | Fertility gap | F3 | 3 | [ ] | [ ] | [ ] |
| R-12 | Sentiment by age (context) | none | 3 | [ ] | [ ] | [ ] |
| R-17 | IPUMS microdata extract plan | v2 | 3 | [ ] | [ ] | [ ] |
| R-18 | Accessible net worth, education debt (SCF microdata) | S5, E3 | 1 | [x] | [x] | [x] |

## Follow-ups from the 2026-12-07 merge

- [ ] R-07: CDC WONDER D158 query for 2021-2024, then retire A-020
- [ ] R-07: Compressed Mortality File for 1990-1998 (ICD-9 comparability note)
- [ ] R-09: save the SHED microdata script under `tools/`, then compute S2
- [ ] R-01: add single-coverage deductible to M1; cross-check KFF against MEPS-IC (A-023)
- [ ] R-06: replace ACS chart-label values with Census API pulls once `CENSUS_API_KEY` is set; download BLS telework tables by hand (BLS returned 403 to curl)
- [ ] R-08: check Manduca et al. 2020 for cohorts after 1984
- [ ] R-18: confirm whether 2025 SCF extract rounds education-debt and 35-44 medians

## After each merge

- [ ] `python -m pipeline run`
- [ ] Read `report/changes.md`; any grade that moved gets a line in the narrative
- [ ] `python -m pipeline register`
- [ ] `python -m pytest -q tests`
- [ ] Commit with the task ID in the message
