# Report card: Americans in their 30s, by birth cohort (DRAFT)

Generated 2026-12-07 by `python -m pipeline run`; do not edit by hand. Method:
[reqts/spec.md](../reqts/spec.md). Assumptions: [assumptions/REGISTER.md](../assumptions/REGISTER.md).

Each value is the average over the years a birth cohort was 30 to 39 (or 30 to 34
for cohorts whose 30s are not finished). Each cohort is compared with people born
in 1960 (30s in 1990-1999) and in 1970 (30s in 2000-2009). "12% worse" means the
row moved 12% in the direction that is worse for a family: a higher cost or a lower
income. Subject cells count how many rows got worse and list each row's change.
A window counts only when every year has data (A-019). Letter grades (A-007,
A-008) are computed in grades.csv and subjects.csv but hidden from this card.
Context rows are shown with their values and no comparison.

**Draft.** Most rows use national series for all ages (A-017); rows built on
age-specific data say so in their label.

## Change by subject vs people born in 1960

### Ages 30-39

| Subject | born 1965 | born 1970 | born 1975 | born 1980 | born 1985 |
|---|---|---|---|---|---|
| Headline economy | **0 of 2 worse**<br>W1 3% better<br>W2 5% better | **0 of 2 worse**<br>W1 6% better<br>W2 7% better | **0 of 2 worse**<br>W1 6% better<br>W2 6% better | **0 of 2 worse**<br>W1 8% better<br>W2 10% better | **0 of 2 worse**<br>W1 14% better<br>W2 20% better |
| Housing | **1 of 3 worse**<br>H1 6% better<br>H2 4% worse<br>H3 1% better | **1 of 3 worse**<br>H1 4% better<br>H2 15% worse<br>H3 no change | **2 of 3 worse**<br>H1 12% better<br>H2 21% worse<br>H3 2% worse | **2 of 3 worse**<br>H1 19% better<br>H2 25% worse<br>H3 6% worse | **2 of 3 worse**<br>H1 11% better<br>H2 30% worse<br>H3 8% worse |
| Family formation | **no data** (1 without data)<br>F1 no data | **no data** (1 without data)<br>F1 no data | **no data** (1 without data)<br>F1 no data | **no data** (1 without data)<br>F1 no data | **no data** (1 without data)<br>F1 no data |
| Education | **2 of 2 worse**<br>E1 14% worse<br>E3 11% worse | **2 of 2 worse**<br>E1 32% worse<br>E3 40% worse | **2 of 2 worse**<br>E1 60% worse<br>E3 89% worse | **2 of 2 worse**<br>E1 77% worse<br>E3 129% worse | **2 of 2 worse**<br>E1 72% worse<br>E3 137% worse |
| Health | **no data** (2 without data)<br>M1 no data<br>M2 no data | **no data** (2 without data)<br>M1 no data<br>M2 no data | **no data** (2 without data)<br>M1 no data<br>M2 no data | **no data** (2 without data)<br>M1 no data<br>M2 no data | **no data** (2 without data)<br>M1 no data<br>M2 no data |
| Time | **1 of 1 worse**<br>T1 5% worse | **1 of 1 worse**<br>T1 6% worse | **1 of 1 worse**<br>T1 7% worse | **1 of 1 worse**<br>T1 10% worse | **1 of 1 worse**<br>T1 12% worse |
| Financial security | **0 of 1 worse** (1 without data)<br>S4 no data<br>S5 no change | **1 of 1 worse** (1 without data)<br>S4 no data<br>S5 9% worse | **1 of 1 worse** (1 without data)<br>S4 no data<br>S5 26% worse | **1 of 1 worse** (1 without data)<br>S4 no data<br>S5 39% worse | **1 of 1 worse** (1 without data)<br>S4 no data<br>S5 19% worse |
| Mobility | **0 of 1 worse**<br>P1 no change | **0 of 1 worse**<br>P1 2% better | **1 of 1 worse**<br>P1 5% worse | **1 of 1 worse**<br>P1 12% worse | **no data** (1 without data)<br>P1 no data |
| Leisure and goods | **0 of 1 worse**<br>L1 34% better | **0 of 1 worse**<br>L1 68% better | **0 of 1 worse**<br>L1 88% better | **0 of 1 worse**<br>L1 96% better | **0 of 1 worse**<br>L1 99% better |

### Ages 30-34

| Subject | born 1965 | born 1970 | born 1975 | born 1980 | born 1985 | born 1990 |
|---|---|---|---|---|---|---|
| Headline economy | **0 of 2 worse**<br>W1 1% better<br>W2 7% better | **0 of 2 worse**<br>W1 7% better<br>W2 11% better | **0 of 2 worse**<br>W1 7% better<br>W2 12% better | **0 of 2 worse**<br>W1 7% better<br>W2 8% better | **0 of 2 worse**<br>W1 11% better<br>W2 21% better | **0 of 2 worse**<br>W1 17% better<br>W2 28% better |
| Housing | **0 of 3 worse**<br>H1 13% better<br>H2 2% better<br>H3 1% better | **1 of 3 worse**<br>H1 12% better<br>H2 9% worse<br>H3 2% better | **2 of 3 worse**<br>H1 9% better<br>H2 19% worse<br>H3 1% worse | **2 of 3 worse**<br>H1 25% better<br>H2 20% worse<br>H3 2% worse | **2 of 3 worse**<br>H1 23% better<br>H2 27% worse<br>H3 8% worse | **2 of 3 worse**<br>H1 9% better<br>H2 31% worse<br>H3 6% worse |
| Family formation | **no data** (1 without data)<br>F1 no data | **no data** (1 without data)<br>F1 no data | **no data** (1 without data)<br>F1 no data | **no data** (1 without data)<br>F1 no data | **no data** (1 without data)<br>F1 no data | **no data** (1 without data)<br>F1 no data |
| Education | **2 of 2 worse**<br>E1 19% worse<br>E3 12% worse | **2 of 2 worse**<br>E1 30% worse<br>E3 24% worse | **2 of 2 worse**<br>E1 61% worse<br>E3 72% worse | **2 of 2 worse**<br>E1 90% worse<br>E3 129% worse | **2 of 2 worse**<br>E1 99% worse<br>E3 156% worse | **2 of 2 worse**<br>E1 77% worse<br>E3 146% worse |
| Health | **no data** (2 without data)<br>M1 no data<br>M2 no data | **no data** (2 without data)<br>M1 no data<br>M2 no data | **no data** (2 without data)<br>M1 no data<br>M2 no data | **no data** (2 without data)<br>M1 no data<br>M2 no data | **no data** (2 without data)<br>M1 no data<br>M2 no data | **no data** (2 without data)<br>M1 no data<br>M2 no data |
| Time | **1 of 1 worse**<br>T1 7% worse | **1 of 1 worse**<br>T1 10% worse | **1 of 1 worse**<br>T1 9% worse | **1 of 1 worse**<br>T1 11% worse | **1 of 1 worse**<br>T1 17% worse | **1 of 1 worse**<br>T1 15% worse |
| Financial security | **0 of 1 worse** (1 without data)<br>S4 no data<br>S5 4% better | **0 of 1 worse** (1 without data)<br>S4 no data<br>S5 1% better | **1 of 1 worse** (1 without data)<br>S4 no data<br>S5 14% worse | **1 of 1 worse** (1 without data)<br>S4 no data<br>S5 36% worse | **1 of 1 worse** (1 without data)<br>S4 no data<br>S5 40% worse | **0 of 1 worse** (1 without data)<br>S4 no data<br>S5 4% better |
| Mobility | **0 of 1 worse**<br>P1 no change | **0 of 1 worse**<br>P1 2% better | **1 of 1 worse**<br>P1 5% worse | **1 of 1 worse**<br>P1 12% worse | **no data** (1 without data)<br>P1 no data | **no data** (1 without data)<br>P1 no data |
| Leisure and goods | **0 of 1 worse**<br>L1 26% better | **0 of 1 worse**<br>L1 60% better | **0 of 1 worse**<br>L1 84% better | **0 of 1 worse**<br>L1 95% better | **0 of 1 worse**<br>L1 98% better | **0 of 1 worse**<br>L1 99% better |

## Change by subject vs people born in 1970

### Ages 30-39

| Subject | born 1975 | born 1980 | born 1985 |
|---|---|---|---|
| Headline economy | **1 of 2 worse**<br>W1 no change<br>W2 1% worse | **0 of 2 worse**<br>W1 2% better<br>W2 3% better | **0 of 2 worse**<br>W1 7% better<br>W2 12% better |
| Housing | **2 of 3 worse**<br>H1 8% better<br>H2 5% worse<br>H3 2% worse | **2 of 3 worse**<br>H1 15% better<br>H2 8% worse<br>H3 5% worse | **2 of 3 worse**<br>H1 6% better<br>H2 13% worse<br>H3 7% worse |
| Family formation | **1 of 1 worse**<br>F1 8% worse | **1 of 1 worse**<br>F1 13% worse | **1 of 1 worse**<br>F1 10% worse |
| Education | **2 of 2 worse**<br>E1 21% worse<br>E3 35% worse | **2 of 2 worse**<br>E1 34% worse<br>E3 64% worse | **2 of 2 worse**<br>E1 29% worse<br>E3 70% worse |
| Health | **1 of 2 worse**<br>M1 28% worse<br>M2 4% better | **1 of 2 worse**<br>M1 51% worse<br>M2 3% better | **2 of 2 worse**<br>M1 51% worse<br>M2 9% worse |
| Time | **1 of 1 worse**<br>T1 1% worse | **1 of 1 worse**<br>T1 4% worse | **1 of 1 worse**<br>T1 6% worse |
| Financial security | **1 of 2 worse**<br>S4 13% better<br>S5 19% worse | **1 of 2 worse**<br>S4 33% better<br>S5 33% worse | **1 of 2 worse**<br>S4 31% better<br>S5 12% worse |
| Mobility | **1 of 1 worse**<br>P1 7% worse | **1 of 1 worse**<br>P1 13% worse | **no data** (1 without data)<br>P1 no data |
| Leisure and goods | **0 of 1 worse**<br>L1 63% better | **0 of 1 worse**<br>L1 89% better | **0 of 1 worse**<br>L1 96% better |

### Ages 30-34

| Subject | born 1975 | born 1980 | born 1985 | born 1990 |
|---|---|---|---|---|
| Headline economy | **0 of 2 worse**<br>W1 no change<br>W2 1% better | **1 of 2 worse**<br>W1 no change<br>W2 3% worse | **0 of 2 worse**<br>W1 4% better<br>W2 9% better | **0 of 2 worse**<br>W1 10% better<br>W2 16% better |
| Housing | **3 of 3 worse**<br>H1 2% worse<br>H2 10% worse<br>H3 3% worse | **2 of 3 worse**<br>H1 16% better<br>H2 10% worse<br>H3 4% worse | **2 of 3 worse**<br>H1 13% better<br>H2 17% worse<br>H3 10% worse | **3 of 3 worse**<br>H1 2% worse<br>H2 21% worse<br>H3 8% worse |
| Family formation | **1 of 1 worse**<br>F1 9% worse | **1 of 1 worse**<br>F1 16% worse | **1 of 1 worse**<br>F1 19% worse | **1 of 1 worse**<br>F1 11% worse |
| Education | **2 of 2 worse**<br>E1 24% worse<br>E3 38% worse | **2 of 2 worse**<br>E1 46% worse<br>E3 84% worse | **2 of 2 worse**<br>E1 54% worse<br>E3 106% worse | **2 of 2 worse**<br>E1 37% worse<br>E3 98% worse |
| Health | **1 of 2 worse**<br>M1 30% worse<br>M2 3% better | **1 of 2 worse**<br>M1 64% worse<br>M2 7% better | **1 of 2 worse**<br>M1 83% worse<br>M2 2% better | **2 of 2 worse**<br>M1 64% worse<br>M2 17% worse |
| Time | **0 of 1 worse**<br>T1 1% better | **1 of 1 worse**<br>T1 1% worse | **1 of 1 worse**<br>T1 6% worse | **1 of 1 worse**<br>T1 5% worse |
| Financial security | **2 of 2 worse**<br>S4 9% worse<br>S5 15% worse | **1 of 2 worse**<br>S4 26% better<br>S5 36% worse | **1 of 2 worse**<br>S4 34% better<br>S5 40% worse | **0 of 2 worse**<br>S4 22% better<br>S5 3% better |
| Mobility | **1 of 1 worse**<br>P1 7% worse | **1 of 1 worse**<br>P1 13% worse | **no data** (1 without data)<br>P1 no data | **no data** (1 without data)<br>P1 no data |
| Leisure and goods | **0 of 1 worse**<br>L1 60% better | **0 of 1 worse**<br>L1 89% better | **0 of 1 worse**<br>L1 96% better | **0 of 1 worse**<br>L1 98% better |

## Rows

Values are 30-39 averages for cohorts born 1960-1985 and 30-34
averages for 1990, 1995. `k/n` marks a window with k of n years of data.
Change columns: born 1985 (30-39) and born 1990 (30-34), each vs 1960 and 1970.

### Headline economy

| ID | Row | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| W1 | Real median weekly earnings, full-time workers (1982-84 dollars per week) | 316.7 | 327.6 | 336.4 | 336.2 | 343.1 | 359.5 | 369.0 | – | 14% better | 7% better | 17% better | 10% better |
| W2 | Real median household income (current-year dollars, CPI-U-RS adjusted (Census)) | 67,593 | 71,124 | 72,648 | 71,597 | 74,604 | 81,362 | 83,652 | 87,460 (1/5) | 20% better | 12% better | 28% better | 16% better |

### Housing

| ID | Row | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | Mortgage payment on the median house, share of median household income (percent of gross income) | 31.9 | 30.0 | 30.5 | 28.1 | 25.8 | 28.5 | 30.8 | 32.7 (1/5) | 11% better | 6% better | 9% better | 2% worse |
| H2 | Down payment on the median house, in months of median household income (months of gross income) | 4.8 | 5.0 | 5.5 | 5.8 | 5.9 | 6.2 | 6.3 | 5.7 (1/5) | 30% worse | 13% worse | 31% worse | 21% worse |
| H3 | Rent price relative to median full-time earnings (index, 1990 = 100) | 98.5 | 97.6 | 98.7 | 100.8 | 104.0 | 106.0 | 105.3 | – | 8% worse | 7% worse | 6% worse | 8% worse |
| H4 | Homeownership rate, householders under 35 | *pending R-04* | | | | | | | | | | | |
| H5 | Median gross rent at fixed unit size, share of renter income | *pending R-03* | | | | | | | | | | | |

### Family formation

| ID | Row | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F1 | Day care and preschool price relative to median full-time earnings (index, 1990 = 100) | 106.6 (9/10) | 113.5 | 122.3 | 131.8 | 137.6 | 134.7 | 130.4 | – | – | 10% worse | – | 11% worse |
| F2 | Annual center-based infant care price, share of median household income | *pending R-02* | | | | | | | | | | | |
| F3 | Gap between ideal and actual number of children | *pending R-16* | | | | | | | | | | | |

### Education

| ID | Row | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E1 | College tuition and fees (sticker) relative to median full-time earnings (index, 1990 = 100) | 124.4 | 141.2 | 164.8 | 198.7 | 220.3 | 213.4 | 201.1 | – | 72% worse | 29% worse | 77% worse | 37% worse |
| E2 | Net price of a public four-year college, in weeks of median earnings | *pending R-05* | | | | | | | | | | | |
| E3 | Families headed by someone 30-39 holding education debt (percent of families) | 16.5 | 18.4 | 23.1 | 31.2 | 37.8 | 39.2 | 38.4 | 35.7 (1/5) | 137% worse | 70% worse | 146% worse | 98% worse |

- E3: SCF triennial microdata (R-18), filled linearly between surveys (A-026).

### Health

| ID | Row | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M1 | Worker premium contribution for family coverage, share of median full-time earnings (percent of earnings) | 5.5 (1/10) | 6.5 (6/10) | 7.7 | 9.9 | 11.7 | 11.7 | 11.0 | – | – | 51% worse | – | 64% worse |
| X3 | Total family premium (employer plus worker), share of median full-time earnings (percent of earnings) | 20.4 (1/10) | 24.7 (6/10) | 29.6 | 36.3 | 40.8 | 42.1 | 41.8 | – | context | context | context | context |
| M2 | Death rate, ages 25-54, age-adjusted (deaths per 100,000) | 236.6 (1/10) | 240.7 (6/10) | 238.4 | 229.8 | 230.4 | 259.5 | 282.5 | – | – | 9% worse | – | 17% worse |
| X4 | Drug overdose death rate, ages 25-54, age-adjusted (deaths per 100,000) | 11.2 (1/10) | 13.9 (6/10) | 17.4 | 21.9 | 29.2 | 43.1 | 51.1 | – | context | context | context | context |
| X1 | CPI health insurance index relative to earnings (index, 1990 = 100) | – | – | 101.7 (4/10) | 99.4 (9/10) | 100.1 | 103.4 | 104.0 | – | context | context | context | context |

- M1: KFF series starts 1999, so there is no 1990 grade. Deductibles (single coverage, 2006 onward) are in the R-01 findings and not yet added to this row.
- X3: Not graded. Employers pay most of the premium, and economists generally find workers bear it through lower wages; this row shows how much compensation health coverage absorbs.
- M2: CDC WONDER D76 (1999-2017) and D158 (2018-2024); the two agree exactly for 2018-2020. 2020-2022 are pandemic years and sit inside the 1985 cohort window. WONDER did not mark 2024 as final.
- X4: Not graded; a cause within M2. CDC WONDER D76 and D158 (R-07).
- X1: Not graded. BLS prices health insurance by the retained-earnings method, which tracks insurer margins rather than premiums (A-013).

### Time

| ID | Row | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T1 | Commute hours per year, on-site worker (hours per year) | 190.4 | 199.6 | 202.1 | 203.4 | 210.3 | 213.8 | 212.2 | 219.2 (1/5) | 12% worse | 6% worse | 15% worse | 5% worse |
| T2 | Average weekly hours, production and nonsupervisory workers (hours per week) | 34.3 | 34.1 | 33.8 | 33.6 | 33.6 | 33.8 | 34.0 | 33.7 (1/5) | context | context | context | context |

- T1: Decennial census means for 1990 and 2000, ACS 1-year means from 2006, filled linearly between (A-021, A-026). Both exclude people who work from home (A-015).
- T2: Not graded. Fewer hours can mean more free time or lost income; the series alone cannot tell which.

### Financial security

| ID | Row | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 | Household debt payments, share of disposable income (percent) | – | – | 15.3 (5/10) | 13.9 | 12.1 | 11.1 | 10.5 | 11.2 (1/5) | context | context | context | context |
| S2 | Adults 30-39 who could cover a $400 emergency with cash or equivalent | *pending R-09* | | | | | | | | | | | |
| S3 | Median net worth, families headed by someone under 35 (thousands of 2025 dollars) | 21,555 | 21,848 | 20,541 | 16,494 | 15,158 | 25,872 | 35,748 | 32,820 (1/5) | context | context | context | context |
| S4 | Credit card balances flowing into serious delinquency, ages 30-39 (percent of balances, Q4) | – | 8.4 (5/10) | 8.8 | 7.7 | 5.9 | 6.1 | 6.5 | 8.6 (1/5) | – | 31% better | – | 22% better |
| S5 | Accessible net worth (excluding retirement accounts and home equity), families headed by someone 30-39 (2025 dollars) | 20,472 | 20,539 | 18,678 | 15,053 | 12,518 | 16,484 | 20,851 | 17,900 (1/5) | 19% worse | 12% worse | 4% better | 3% better |

- S1: Not graded. Covers all households, dominated by older owners with locked-in rates (A-014).
- S3: Not graded. Includes retirement accounts and home equity, which young families cannot spend; S5 is the graded version (A-024, A-027).
- S4: NY Fed series starts in 2000, so there is no 1990 grade (A-025).
- S5: SCF triennial microdata, filled linearly between surveys (A-026). Education and other debts are subtracted (A-027). Computed by tools/research/r18_scf_accessible.py.

### Mobility

| ID | Row | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 | Children earning more than their parents at about age 30 (percent of birth cohort) | 59.0 | 58.8 | 60.2 | 56.0 | 52.1 | – | – | – | – | – | – | – |

- P1: Indexed by birth year; a cohort is the mean of its five birth years (A-022). Data end with the 1984 birth cohort. Chetty et al. (2017).

### Leisure and goods

| ID | Row | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L1 | Television price relative to median full-time earnings (index, 1990 = 100) | 79.0 | 52.0 | 25.6 | 9.4 | 2.8 | 1.1 | 0.7 | – | 99% better | 96% better | 99% better | 98% better |
| X2 | CPI internet services index relative to earnings (index, 1990 = 100) | 93.0 (2/10) | 85.7 (7/10) | 71.9 | 56.2 | 48.6 | 42.6 | 39.3 | – | context | context | context | context |
| L2 | Discretionary income left after the required basket, in goods-price dollars | *pending R-17* | | | | | | | | | | | |

- X2: Not graded. BLS adjusts internet prices for speed, so a flat bill for a faster plan reads as a price drop (A-003). Actual bills are research task R-13.

