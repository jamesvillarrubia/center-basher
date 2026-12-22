# Report card: Americans in their 30s, by birth cohort (DRAFT)

Generated 2026-12-07 by `python -m pipeline run`; do not edit by hand. Method:
[reqts/spec.md](../reqts/spec.md). Assumptions: [assumptions/REGISTER.md](../assumptions/REGISTER.md).

Each value is the average over the years a birth cohort was 30 to 39 (or 30 to 34
for cohorts whose 30s are not finished). Each cohort is graded against people born
in 1960 (30s in 1990-1999) and in 1970 (30s in 2000-2009). A = 15% or more better,
C = within 5%, F = 25% or more worse (A-007). A window counts only when every year
has data (A-019). A subject gets a letter only when every computed row in it has a
grade for that comparison; `inc.` means at least one row lacks data (A-008).
Context rows are shown and never graded. Subjects with several rows list each
row's grade in parentheses.

**Draft.** Most rows use national series for all ages (A-017); rows built on
age-specific data say so in their label.

## Subject grades vs people born in 1960

### Ages 30-39

| Subject | born 1965 | born 1970 | born 1975 | born 1980 | born 1985 |
|---|---|---|---|---|---|
| Headline economy | **B** (W1 C, W2 B) | **B** (W1 B, W2 B) | **B** (W1 B, W2 B) | **B** (W1 B, W2 B) | **A** (W1 B, W2 A) |
| Housing | **C** (H1 B, H2 C, H3 C) | **C** (H1 C, H2 D, H3 C) | **C** (H1 B, H2 D, H3 C) | **C** (H1 A, H2 D, H3 D) | **D** (H1 B, H2 F, H3 D) |
| Family formation | inc. | inc. | inc. | inc. | inc. |
| Education | **D** (E1 D, E3 D) | **F** (E1 F, E3 F) | **F** (E1 F, E3 F) | **F** (E1 F, E3 F) | **F** (E1 F, E3 F) |
| Health | inc. (M1 –, M2 –) | inc. (M1 –, M2 –) | inc. (M1 –, M2 –) | inc. (M1 –, M2 –) | inc. (M1 –, M2 –) |
| Time | **C** | **D** | **D** | **D** | **D** |
| Financial security | inc. (S4 –, S5 C) | inc. (S4 –, S5 D) | inc. (S4 –, S5 F) | inc. (S4 –, S5 F) | inc. (S4 –, S5 D) |
| Mobility | **C** | **C** | **C** | **D** | inc. |
| Leisure and goods | **A** | **A** | **A** | **A** | **A** |

### Ages 30-34

| Subject | born 1965 | born 1970 | born 1975 | born 1980 | born 1985 | born 1990 |
|---|---|---|---|---|---|---|
| Headline economy | **B** (W1 C, W2 B) | **B** (W1 B, W2 B) | **B** (W1 B, W2 B) | **B** (W1 B, W2 B) | **A** (W1 B, W2 A) | **A** (W1 A, W2 A) |
| Housing | **C** (H1 B, H2 C, H3 C) | **C** (H1 B, H2 D, H3 C) | **C** (H1 B, H2 D, H3 C) | **C** (H1 A, H2 D, H3 C) | **C** (H1 A, H2 F, H3 D) | **D** (H1 B, H2 F, H3 D) |
| Family formation | inc. | inc. | inc. | inc. | inc. | inc. |
| Education | **D** (E1 D, E3 D) | **D** (E1 F, E3 D) | **F** (E1 F, E3 F) | **F** (E1 F, E3 F) | **F** (E1 F, E3 F) | **F** (E1 F, E3 F) |
| Health | inc. (M1 –, M2 –) | inc. (M1 –, M2 –) | inc. (M1 –, M2 –) | inc. (M1 –, M2 –) | inc. (M1 –, M2 –) | inc. (M1 –, M2 –) |
| Time | **D** | **D** | **D** | **D** | **D** | **D** |
| Financial security | inc. (S4 –, S5 C) | inc. (S4 –, S5 C) | inc. (S4 –, S5 D) | inc. (S4 –, S5 F) | inc. (S4 –, S5 F) | inc. (S4 –, S5 C) |
| Mobility | **C** | **C** | **C** | **D** | inc. | inc. |
| Leisure and goods | **A** | **A** | **A** | **A** | **A** | **A** |

## Subject grades vs people born in 1970

### Ages 30-39

| Subject | born 1975 | born 1980 | born 1985 |
|---|---|---|---|
| Headline economy | **C** (W1 C, W2 C) | **C** (W1 C, W2 C) | **B** (W1 B, W2 B) |
| Housing | **C** (H1 B, H2 C, H3 C) | **C** (H1 A, H2 D, H3 D) | **C** (H1 B, H2 D, H3 D) |
| Family formation | **D** | **D** | **D** |
| Education | **D** (E1 D, E3 F) | **F** (E1 F, E3 F) | **F** (E1 F, E3 F) |
| Health | **D** (M1 F, M2 C) | **D** (M1 F, M2 C) | inc. (M1 F, M2 –) |
| Time | **C** | **C** | **D** |
| Financial security | **C** (S4 B, S5 D) | **C** (S4 A, S5 F) | **B** (S4 A, S5 D) |
| Mobility | **D** | **D** | inc. |
| Leisure and goods | **A** | **A** | **A** |

### Ages 30-34

| Subject | born 1975 | born 1980 | born 1985 | born 1990 |
|---|---|---|---|---|
| Headline economy | **C** (W1 C, W2 C) | **C** (W1 C, W2 C) | **B** (W1 C, W2 B) | **A** (W1 B, W2 A) |
| Housing | **C** (H1 C, H2 D, H3 C) | **C** (H1 A, H2 D, H3 C) | **C** (H1 B, H2 D, H3 D) | **D** (H1 C, H2 D, H3 D) |
| Family formation | **D** | **D** | **D** | **D** |
| Education | **D** (E1 D, E3 F) | **F** (E1 F, E3 F) | **F** (E1 F, E3 F) | **F** (E1 F, E3 F) |
| Health | **D** (M1 F, M2 C) | **C** (M1 F, M2 B) | **D** (M1 F, M2 C) | inc. (M1 F, M2 –) |
| Time | **C** | **C** | **D** | **C** |
| Financial security | **D** (S4 D, S5 D) | **C** (S4 A, S5 F) | **C** (S4 A, S5 F) | **B** (S4 A, S5 C) |
| Mobility | **D** | **D** | inc. | inc. |
| Leisure and goods | **A** | **A** | **A** | **A** |

## Rows

Values are 30-39 averages for cohorts born 1960-1985 and 30-34
averages for 1990, 1995. `k/n` marks a window with k of n years of data.
Grade columns: born 1985 (30-39) and born 1990 (30-34), each vs 1960 and 1970.

### Headline economy

| ID | Row | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| W1 | Real median weekly earnings, full-time workers (1982-84 dollars per week) | 316.7 | 327.6 | 336.4 | 336.2 | 343.1 | 359.5 | 369.0 | – | **B** (+14%) | **B** (+7%) | **A** (+17%) | **B** (+10%) |
| W2 | Real median household income (current-year dollars, CPI-U-RS adjusted (Census)) | 67,593 | 71,124 | 72,648 | 71,597 | 74,604 | 81,362 | 83,652 | 87,460 (1/5) | **A** (+20%) | **B** (+12%) | **A** (+28%) | **A** (+16%) |

### Housing

| ID | Row | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | Mortgage payment on the median house, share of median household income (percent of gross income) | 31.9 | 30.0 | 30.5 | 28.1 | 25.8 | 28.5 | 30.8 | 32.7 (1/5) | **B** (-11%) | **B** (-6%) | **B** (-9%) | **C** (+2%) |
| H2 | Down payment on the median house, in months of median household income (months of gross income) | 4.8 | 5.0 | 5.5 | 5.8 | 5.9 | 6.2 | 6.3 | 5.7 (1/5) | **F** (+30%) | **D** (+13%) | **F** (+31%) | **D** (+21%) |
| H3 | Rent price relative to median full-time earnings (index, 1990 = 100) | 98.5 | 97.6 | 98.7 | 100.8 | 104.0 | 106.0 | 105.3 | – | **D** (+8%) | **D** (+7%) | **D** (+6%) | **D** (+8%) |
| H4 | Homeownership rate, householders under 35 | *pending R-04* | | | | | | | | | | | |
| H5 | Median gross rent at fixed unit size, share of renter income | *pending R-03* | | | | | | | | | | | |

### Family formation

| ID | Row | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F1 | Day care and preschool price relative to median full-time earnings (index, 1990 = 100) | 106.6 (9/10) | 113.5 | 122.3 | 131.8 | 137.6 | 134.7 | 130.4 | – | – | **D** (+10%) | – | **D** (+11%) |
| F2 | Annual center-based infant care price, share of median household income | *pending R-02* | | | | | | | | | | | |
| F3 | Gap between ideal and actual number of children | *pending R-16* | | | | | | | | | | | |

### Education

| ID | Row | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E1 | College tuition and fees (sticker) relative to median full-time earnings (index, 1990 = 100) | 124.4 | 141.2 | 164.8 | 198.7 | 220.3 | 213.4 | 201.1 | – | **F** (+72%) | **F** (+29%) | **F** (+77%) | **F** (+37%) |
| E2 | Net price of a public four-year college, in weeks of median earnings | *pending R-05* | | | | | | | | | | | |
| E3 | Families headed by someone 30-39 holding education debt (percent of families) | 16.5 | 18.4 | 23.1 | 31.2 | 37.8 | 39.2 | 38.4 | 35.7 (1/5) | **F** (+137%) | **F** (+70%) | **F** (+146%) | **F** (+98%) |

- E3: SCF triennial microdata (R-18), filled linearly between surveys (A-026).

### Health

| ID | Row | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M1 | Worker premium contribution for family coverage, share of median full-time earnings (percent of earnings) | 5.5 (1/10) | 6.5 (6/10) | 7.7 | 9.9 | 11.7 | 11.7 | 11.0 | – | – | **F** (+51%) | – | **F** (+64%) |
| X3 | Total family premium (employer plus worker), share of median full-time earnings (percent of earnings) | 20.4 (1/10) | 24.7 (6/10) | 29.6 | 36.3 | 40.8 | 42.1 | 41.8 | – | ctx | ctx | ctx | ctx |
| M2 | Death rate, ages 25-54, age-adjusted (deaths per 100,000) | 236.6 (1/10) | 240.7 (6/10) | 238.4 | 229.8 | 230.4 | 236.5 (5/10) | – | – | – | – | – | – |
| X1 | CPI health insurance index relative to earnings (index, 1990 = 100) | – | – | 101.7 (4/10) | 99.4 (9/10) | 100.1 | 103.4 | 104.0 | – | ctx | ctx | ctx | ctx |

- M1: KFF series starts 1999, so there is no 1990 grade. Deductibles (single coverage, 2006 onward) are in the R-01 findings and not yet added to this row.
- X3: Not graded. Employers pay most of the premium, and economists generally find workers bear it through lower wages; this row shows how much compensation health coverage absorbs.
- M2: CDC WONDER D76 covers 1999-2020; values after 2019 are excluded (A-020), so windows ending after 2019 are partial. Overdose deaths at ages 25-54 rose from 11.3 to 37.8 per 100,000 from 1999 to 2019 while cardiometabolic deaths fell (R-07).
- X1: Not graded. BLS prices health insurance by the retained-earnings method, which tracks insurer margins rather than premiums (A-013).

### Time

| ID | Row | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T1 | Commute hours per year, on-site worker (hours per year) | 190.4 | 199.6 | 202.1 | 203.4 | 210.3 | 213.8 | 212.2 | 219.2 (1/5) | **D** (+12%) | **D** (+6%) | **D** (+15%) | **C** (+5%) |
| T2 | Average weekly hours, production and nonsupervisory workers (hours per week) | 34.3 | 34.1 | 33.8 | 33.6 | 33.6 | 33.8 | 34.0 | 33.7 (1/5) | ctx | ctx | ctx | ctx |

- T1: Decennial census means for 1990 and 2000, ACS 1-year means from 2006, filled linearly between (A-021, A-026). Both exclude people who work from home (A-015).
- T2: Not graded. Fewer hours can mean more free time or lost income; the series alone cannot tell which.

### Financial security

| ID | Row | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 | Household debt payments, share of disposable income (percent) | – | – | 15.3 (5/10) | 13.9 | 12.1 | 11.1 | 10.5 | 11.2 (1/5) | ctx | ctx | ctx | ctx |
| S2 | Adults 30-39 who could cover a $400 emergency with cash or equivalent | *pending R-09* | | | | | | | | | | | |
| S3 | Median net worth, families headed by someone under 35 (thousands of 2025 dollars) | 21,555 | 21,848 | 20,541 | 16,494 | 15,158 | 25,872 | 35,748 | 32,820 (1/5) | ctx | ctx | ctx | ctx |
| S4 | Credit card balances flowing into serious delinquency, ages 30-39 (percent of balances, Q4) | – | 8.4 (5/10) | 8.8 | 7.7 | 5.9 | 6.1 | 6.5 | 8.6 (1/5) | – | **A** (-31%) | – | **A** (-22%) |
| S5 | Accessible net worth (excluding retirement accounts and home equity), families headed by someone 30-39 (2025 dollars) | 20,472 | 20,539 | 18,678 | 15,053 | 12,518 | 16,484 | 20,851 | 17,900 (1/5) | **D** (-19%) | **D** (-12%) | **C** (+4%) | **C** (+3%) |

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
| L1 | Television price relative to median full-time earnings (index, 1990 = 100) | 79.0 | 52.0 | 25.6 | 9.4 | 2.8 | 1.1 | 0.7 | – | **A** (-99%) | **A** (-96%) | **A** (-99%) | **A** (-98%) |
| X2 | CPI internet services index relative to earnings (index, 1990 = 100) | 93.0 (2/10) | 85.7 (7/10) | 71.9 | 56.2 | 48.6 | 42.6 | 39.3 | – | ctx | ctx | ctx | ctx |
| L2 | Discretionary income left after the required basket, in goods-price dollars | *pending R-17* | | | | | | | | | | | |

- X2: Not graded. BLS adjusts internet prices for speed, so a flat bill for a faster plan reads as a price drop (A-003). Actual bills are research task R-13.

