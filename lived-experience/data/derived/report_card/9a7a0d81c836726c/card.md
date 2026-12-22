# Report card: the working-age American, 1990 to today (DRAFT)

Generated 2026-12-07 by `python -m pipeline run`. Do not edit by hand; edit the
inputs and rerun. Method: [reqts/spec.md](../reqts/spec.md). Assumptions:
[assumptions/REGISTER.md](../assumptions/REGISTER.md).

**Draft status.** Every number below uses national aggregates (A-017), not
age-conditioned microdata. Price-index rows measure change relative to earnings,
not burden levels (A-003). Rows marked *pending* wait on the named research task.

Grades compare the latest complete year with each baseline. A = clearly better,
C = within ±5%, F = 25% or more worse (A-007). Context rows are shown but not graded.

## Subject grades

| Subject | vs 1990 | vs 2005 | Graded rows computed | Pending rows |
|---|---|---|---|---|
| Headline economy | A | A | 2 | 0 |
| Housing | C | C | 3 | 2 |
| Family formation | F | D | 1 | 2 |
| Education | F | D | 1 | 1 |
| Health | n/a | n/a | 0 | 2 |
| Time | n/a | n/a | 0 | 1 |
| Financial security | n/a | A | 1 | 1 |
| Mobility | n/a | n/a | 0 | 1 |
| Leisure and goods | A | A | 1 | 1 |

## Indicators

### Headline economy

| ID | Indicator | 1990 | 2005 | 2015 | Latest | Δ vs 1990 | Δ vs 2005 | Grade vs 1990 | Grade vs 2005 | Assumptions |
|---|---|---|---|---|---|---|---|---|---|---|
| W1 | Real median weekly earnings, full-time workers (1982-84 dollars per week) | 315.8 | 333.2 | 341.2 | 369.5 (2024) | +17% | +11% | **A** | **B** | A-002 |
| W2 | Real median household income (current-year dollars, CPI-U-RS adjusted (Census)) | 67,050 | 72,810 | 74,590 | 87,460 (2025) | +30% | +20% | **A** | **A** | A-002 |

### Housing

| ID | Indicator | 1990 | 2005 | 2015 | Latest | Δ vs 1990 | Δ vs 2005 | Grade vs 1990 | Grade vs 2005 | Assumptions |
|---|---|---|---|---|---|---|---|---|---|---|
| H1 | Mortgage payment on the median house, share of median household income (percent of gross income) | 39.1 | 32.6 | 26.4 | 32.7 (2025) | -16% | +0% | **A** | **C** | A-002,A-004 |
| H2 | Down payment on the median house, in months of median household income (months of gross income) | 4.9 | 6.1 | 6.2 | 5.7 (2025) | +16% | -7% | **D** | **B** | A-002,A-004 |
| H3 | Rent price relative to median full-time earnings (index, first year = 100) | 108.6 | 108.0 | 114.4 | 117.2 (2024) | +8% | +8% | **D** | **D** | A-002,A-003,A-010 |
| H4 | Homeownership rate, householders under 35 | – | – | – | *pending R-04* | – | – | – | – |  |
| H5 | Median gross rent at fixed unit size, share of renter income | – | – | – | *pending R-03* | – | – | – | – | A-010 |

### Family formation

| ID | Indicator | 1990 | 2005 | 2015 | Latest | Δ vs 1990 | Δ vs 2005 | Grade vs 1990 | Grade vs 2005 | Assumptions |
|---|---|---|---|---|---|---|---|---|---|---|
| F1 | Day care and preschool price relative to median full-time earnings (index, first year = 100) | 100.0 (1991) | 124.1 | 140.7 | 131.0 (2024) | +31% | +6% | **F** | **D** | A-002,A-003,A-011 |
| F2 | Annual center-based infant care price, share of median household income | – | – | – | *pending R-02* | – | – | – | – | A-011 |
| F3 | Gap between ideal and actual number of children | – | – | – | *pending R-16* | – | – | – | – |  |

### Education

| ID | Indicator | 1990 | 2005 | 2015 | Latest | Δ vs 1990 | Δ vs 2005 | Grade vs 1990 | Grade vs 2005 | Assumptions |
|---|---|---|---|---|---|---|---|---|---|---|
| E1 | College tuition and fees (sticker) relative to median full-time earnings (index, first year = 100) | 100.0 | 172.0 | 228.9 | 190.5 (2024) | +90% | +11% | **F** | **D** | A-002,A-003,A-012 |
| E2 | Net price of a public four-year college, in weeks of median earnings | – | – | – | *pending R-05* | – | – | – | – | A-012 |

### Health

| ID | Indicator | 1990 | 2005 | 2015 | Latest | Δ vs 1990 | Δ vs 2005 | Grade vs 1990 | Grade vs 2005 | Assumptions |
|---|---|---|---|---|---|---|---|---|---|---|
| M1 | Worker premium contribution plus deductible, family coverage, share of median earnings | – | – | – | *pending R-01* | – | – | – | – | A-013 |
| M2 | Death rate, ages 25-54 | – | – | – | *pending R-07* | – | – | – | – | A-016 |
| X1 | CPI health insurance index relative to earnings (index, first year = 100) | – | 100.0 (2006) | 99.4 | 80.2 (2024) | – | -20% | ctx | ctx | A-002,A-013 |

- X1: Not graded. BLS prices health insurance by the retained-earnings method, which tracks insurer margins rather than premiums (A-013).

### Time

| ID | Indicator | 1990 | 2005 | 2015 | Latest | Δ vs 1990 | Δ vs 2005 | Grade vs 1990 | Grade vs 2005 | Assumptions |
|---|---|---|---|---|---|---|---|---|---|---|
| T1 | Commute hours per year, on-site worker | – | – | – | *pending R-06* | – | – | – | – | A-015 |
| T2 | Average weekly hours, production and nonsupervisory workers (hours per week) | 34.3 | 33.8 | 33.7 | 33.7 (2025) | -2% | -0% | ctx | ctx | A-017 |

- T2: Not graded. Fewer hours can mean more free time or lost income; the series alone cannot tell which.

### Financial security

| ID | Indicator | 1990 | 2005 | 2015 | Latest | Δ vs 1990 | Δ vs 2005 | Grade vs 1990 | Grade vs 2005 | Assumptions |
|---|---|---|---|---|---|---|---|---|---|---|
| S1 | Household debt payments, share of disposable income (percent) | – | 14.9 | 11.6 | 11.2 (2025) | – | -25% | **n/a** | **A** | A-014 |
| S2 | Adults who could cover a $400 emergency with cash or equivalent | – | – | – | *pending R-09* | – | – | – | – |  |

### Mobility

| ID | Indicator | 1990 | 2005 | 2015 | Latest | Δ vs 1990 | Δ vs 2005 | Grade vs 1990 | Grade vs 2005 | Assumptions |
|---|---|---|---|---|---|---|---|---|---|---|
| P1 | Children earning more than their parents at age 30, by birth cohort | – | – | – | *pending R-08* | – | – | – | – |  |

### Leisure and goods

| ID | Indicator | 1990 | 2005 | 2015 | Latest | Δ vs 1990 | Δ vs 2005 | Grade vs 1990 | Grade vs 2005 | Assumptions |
|---|---|---|---|---|---|---|---|---|---|---|
| L1 | Television price relative to median full-time earnings (index, first year = 100) | 100.0 | 22.5 | 2.3 | 0.5 (2024) | -99% | -98% | **A** | **A** | A-002,A-003,A-009 |
| X2 | CPI internet services index relative to earnings (index, first year = 100) | – | 75.3 | 49.0 | 38.0 (2024) | – | -49% | ctx | ctx | A-002,A-003 |
| L2 | Discretionary income left after the required basket, in goods-price dollars | – | – | – | *pending R-17* | – | – | – | – | A-001,A-009 |

- X2: Not graded. BLS adjusts internet prices for speed, so a flat bill for a faster plan reads as a price drop (A-003). Actual bills are research task R-13.

