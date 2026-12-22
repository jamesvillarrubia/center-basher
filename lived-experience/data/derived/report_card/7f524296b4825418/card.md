# Report card: Americans in their 30s, by birth cohort (DRAFT)

Generated 2026-12-08 by `python -m pipeline run`; do not edit by hand. Method:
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
| Bottom line | **0 of 3 worse**<br>B3 about the same (1% better)<br>L2 about the same (2% better)<br>B4 about the same (3% better) | **0 of 3 worse**<br>B3 about the same (4% worse)<br>L2 about the same (4% worse)<br>B4 about the same (4% worse) | **3 of 3 worse**<br>B3 15% worse<br>L2 17% worse<br>B4 22% worse | **3 of 3 worse**<br>B3 15% worse<br>L2 18% worse<br>B4 24% worse | **3 of 3 worse**<br>B3 7% worse<br>L2 8% worse<br>B4 12% worse |
| Housing | **0 of 4 worse**<br>H8 about the same (4% worse)<br>H3 about the same (1% better)<br>R1 6% better<br>R2 about the same (4% better) | **1 of 4 worse**<br>H8 16% worse<br>H3 no change<br>R1 about the same (5% better)<br>R2 5% better | **1 of 3 worse** (1 without data)<br>H8 23% worse<br>H3 about the same (2% worse)<br>R1 no data<br>R2 about the same (1% worse) | **3 of 3 worse** (1 without data)<br>H8 26% worse<br>H3 6% worse<br>R1 no data<br>R2 9% worse | **4 of 4 worse**<br>H8 29% worse<br>H3 8% worse<br>R1 38% worse<br>R2 8% worse |
| Family formation | **1 of 1 worse**<br>F2 7% worse | **1 of 1 worse**<br>F2 18% worse | **1 of 1 worse**<br>F2 33% worse | **1 of 1 worse**<br>F2 36% worse | **1 of 1 worse**<br>F2 27% worse |
| Education | **2 of 2 worse**<br>E1 14% worse<br>E4 51% worse | **2 of 2 worse**<br>E1 32% worse<br>E4 112% worse | **2 of 2 worse**<br>E1 60% worse<br>E4 150% worse | **2 of 2 worse**<br>E1 77% worse<br>E4 167% worse | **2 of 2 worse**<br>E1 72% worse<br>E4 157% worse |
| Health | **no data** (2 without data)<br>M1 no data<br>M2 no data | **no data** (2 without data)<br>M1 no data<br>M2 no data | **no data** (2 without data)<br>M1 no data<br>M2 no data | **no data** (2 without data)<br>M1 no data<br>M2 no data | **no data** (2 without data)<br>M1 no data<br>M2 no data |
| Time | **0 of 1 worse**<br>T1 about the same (5% worse) | **1 of 1 worse**<br>T1 6% worse | **1 of 1 worse**<br>T1 7% worse | **1 of 1 worse**<br>T1 10% worse | **1 of 1 worse**<br>T1 12% worse |
| Credit and savings | **0 of 2 worse** (1 without data)<br>C1 no data<br>S5 no change<br>S6 about the same (4% better) | **1 of 2 worse** (1 without data)<br>C1 no data<br>S5 9% worse<br>S6 no change | **2 of 2 worse** (1 without data)<br>C1 no data<br>S5 26% worse<br>S6 33% worse | **2 of 2 worse** (1 without data)<br>C1 no data<br>S5 39% worse<br>S6 59% worse | **2 of 2 worse** (1 without data)<br>C1 no data<br>S5 19% worse<br>S6 42% worse |
| Mobility | **0 of 2 worse**<br>P1 no change<br>J1 about the same (4% better) | **0 of 2 worse**<br>P1 about the same (2% better)<br>J1 about the same (2% better) | **0 of 2 worse**<br>P1 about the same (5% worse)<br>J1 about the same (5% worse) | **2 of 2 worse**<br>P1 12% worse<br>J1 10% worse | **1 of 1 worse** (1 without data)<br>P1 no data<br>J1 15% worse |
| Leisure and goods | **0 of 1 worse**<br>L1 34% better | **0 of 1 worse**<br>L1 68% better | **0 of 1 worse**<br>L1 88% better | **0 of 1 worse**<br>L1 96% better | **0 of 1 worse**<br>L1 99% better |

### Ages 30-34

| Subject | born 1965 | born 1970 | born 1975 | born 1980 | born 1985 | born 1990 |
|---|---|---|---|---|---|---|
| Bottom line | **0 of 3 worse**<br>B3 about the same (3% better)<br>L2 about the same (4% better)<br>B4 about the same (5% better) | **0 of 3 worse**<br>B3 about the same (3% better)<br>L2 about the same (3% better)<br>B4 5% better | **3 of 3 worse**<br>B3 7% worse<br>L2 8% worse<br>B4 8% worse | **3 of 3 worse**<br>B3 19% worse<br>L2 22% worse<br>B4 30% worse | **3 of 3 worse**<br>B3 8% worse<br>L2 10% worse<br>B4 13% worse | **1 of 3 worse**<br>B3 about the same (2% worse)<br>L2 about the same (3% worse)<br>B4 5% worse |
| Housing | **0 of 4 worse**<br>H8 about the same (1% better)<br>H3 about the same (1% better)<br>R1 about the same (2% better)<br>R2 about the same (3% better) | **1 of 4 worse**<br>H8 8% worse<br>H3 about the same (2% better)<br>R1 11% better<br>R2 8% better | **1 of 4 worse**<br>H8 22% worse<br>H3 about the same (1% worse)<br>R1 no change<br>R2 7% better | **2 of 3 worse** (1 without data)<br>H8 23% worse<br>H3 about the same (2% worse)<br>R1 no data<br>R2 5% worse | **4 of 4 worse**<br>H8 27% worse<br>H3 8% worse<br>R1 35% worse<br>R2 9% worse | **3 of 4 worse**<br>H8 30% worse<br>H3 6% worse<br>R1 37% worse<br>R2 about the same (5% worse) |
| Family formation | **1 of 1 worse**<br>F2 6% worse | **1 of 1 worse**<br>F2 15% worse | **1 of 1 worse**<br>F2 28% worse | **1 of 1 worse**<br>F2 45% worse | **1 of 1 worse**<br>F2 36% worse | **1 of 1 worse**<br>F2 26% worse |
| Education | **2 of 2 worse**<br>E1 19% worse<br>E4 49% worse | **2 of 2 worse**<br>E1 30% worse<br>E4 128% worse | **2 of 2 worse**<br>E1 61% worse<br>E4 199% worse | **2 of 2 worse**<br>E1 90% worse<br>E4 222% worse | **2 of 2 worse**<br>E1 99% worse<br>E4 242% worse | **2 of 2 worse**<br>E1 77% worse<br>E4 198% worse |
| Health | **no data** (2 without data)<br>M1 no data<br>M2 no data | **no data** (2 without data)<br>M1 no data<br>M2 no data | **no data** (2 without data)<br>M1 no data<br>M2 no data | **no data** (2 without data)<br>M1 no data<br>M2 no data | **no data** (2 without data)<br>M1 no data<br>M2 no data | **no data** (2 without data)<br>M1 no data<br>M2 no data |
| Time | **1 of 1 worse**<br>T1 7% worse | **1 of 1 worse**<br>T1 10% worse | **1 of 1 worse**<br>T1 9% worse | **1 of 1 worse**<br>T1 11% worse | **1 of 1 worse**<br>T1 17% worse | **1 of 1 worse**<br>T1 15% worse |
| Credit and savings | **0 of 2 worse** (1 without data)<br>C1 no data<br>S5 about the same (4% better)<br>S6 about the same (4% worse) | **0 of 2 worse** (1 without data)<br>C1 no data<br>S5 about the same (1% better)<br>S6 8% better | **2 of 2 worse** (1 without data)<br>C1 no data<br>S5 14% worse<br>S6 14% worse | **2 of 2 worse** (1 without data)<br>C1 no data<br>S5 36% worse<br>S6 59% worse | **2 of 2 worse** (1 without data)<br>C1 no data<br>S5 40% worse<br>S6 67% worse | **1 of 2 worse** (1 without data)<br>C1 no data<br>S5 about the same (4% better)<br>S6 25% worse |
| Mobility | **0 of 2 worse**<br>P1 no change<br>J1 7% better | **0 of 2 worse**<br>P1 about the same (2% better)<br>J1 8% better | **0 of 2 worse**<br>P1 about the same (5% worse)<br>J1 about the same (2% better) | **2 of 2 worse**<br>P1 12% worse<br>J1 5% worse | **1 of 1 worse** (1 without data)<br>P1 no data<br>J1 10% worse | **1 of 1 worse** (1 without data)<br>P1 no data<br>J1 14% worse |
| Leisure and goods | **0 of 1 worse**<br>L1 26% better | **0 of 1 worse**<br>L1 60% better | **0 of 1 worse**<br>L1 84% better | **0 of 1 worse**<br>L1 95% better | **0 of 1 worse**<br>L1 98% better | **0 of 1 worse**<br>L1 99% better |

## Change by subject vs people born in 1970

### Ages 30-39

| Subject | born 1975 | born 1980 | born 1985 |
|---|---|---|---|
| Bottom line | **3 of 3 worse**<br>B3 11% worse<br>L2 13% worse<br>B4 17% worse | **3 of 3 worse**<br>B3 11% worse<br>L2 14% worse<br>B4 20% worse | **1 of 3 worse**<br>B3 about the same (3% worse)<br>L2 about the same (4% worse)<br>B4 8% worse |
| Housing | **2 of 3 worse** (1 without data)<br>H8 6% worse<br>H3 about the same (2% worse)<br>R1 no data<br>R2 6% worse | **3 of 3 worse** (1 without data)<br>H8 9% worse<br>H3 5% worse<br>R1 no data<br>R2 13% worse | **4 of 4 worse**<br>H8 12% worse<br>H3 7% worse<br>R1 44% worse<br>R2 13% worse |
| Family formation | **1 of 1 worse**<br>F2 12% worse | **1 of 1 worse**<br>F2 15% worse | **1 of 1 worse**<br>F2 8% worse |
| Education | **2 of 2 worse**<br>E1 21% worse<br>E4 18% worse | **2 of 2 worse**<br>E1 34% worse<br>E4 26% worse | **2 of 2 worse**<br>E1 29% worse<br>E4 21% worse |
| Health | **1 of 2 worse**<br>M1 28% worse<br>M2 about the same (4% better) | **1 of 2 worse**<br>M1 51% worse<br>M2 about the same (3% better) | **1 of 2 worse**<br>M1 51% worse<br>M2 about the same (1% worse) |
| Time | **0 of 1 worse**<br>T1 about the same (1% worse) | **0 of 1 worse**<br>T1 about the same (4% worse) | **1 of 1 worse**<br>T1 6% worse |
| Credit and savings | **2 of 3 worse**<br>C1 about the same (1% better)<br>S5 19% worse<br>S6 33% worse | **2 of 3 worse**<br>C1 about the same (1% worse)<br>S5 33% worse<br>S6 58% worse | **3 of 3 worse**<br>C1 21% worse<br>S5 12% worse<br>S6 42% worse |
| Mobility | **2 of 2 worse**<br>P1 7% worse<br>J1 6% worse | **2 of 2 worse**<br>P1 13% worse<br>J1 12% worse | **1 of 1 worse** (1 without data)<br>P1 no data<br>J1 16% worse |
| Leisure and goods | **0 of 1 worse**<br>L1 63% better | **0 of 1 worse**<br>L1 89% better | **0 of 1 worse**<br>L1 96% better |

### Ages 30-34

| Subject | born 1975 | born 1980 | born 1985 | born 1990 |
|---|---|---|---|---|
| Bottom line | **3 of 3 worse**<br>B3 10% worse<br>L2 11% worse<br>B4 13% worse | **3 of 3 worse**<br>B3 22% worse<br>L2 25% worse<br>B4 37% worse | **3 of 3 worse**<br>B3 11% worse<br>L2 13% worse<br>B4 19% worse | **3 of 3 worse**<br>B3 5% worse<br>L2 6% worse<br>B4 11% worse |
| Housing | **2 of 4 worse**<br>H8 12% worse<br>H3 about the same (3% worse)<br>R1 12% worse<br>R2 about the same (1% worse) | **2 of 3 worse** (1 without data)<br>H8 14% worse<br>H3 about the same (4% worse)<br>R1 no data<br>R2 12% worse | **4 of 4 worse**<br>H8 18% worse<br>H3 10% worse<br>R1 52% worse<br>R2 15% worse | **4 of 4 worse**<br>H8 20% worse<br>H3 8% worse<br>R1 54% worse<br>R2 11% worse |
| Family formation | **1 of 1 worse**<br>F2 12% worse | **1 of 1 worse**<br>F2 26% worse | **1 of 1 worse**<br>F2 18% worse | **1 of 1 worse**<br>F2 10% worse |
| Education | **2 of 2 worse**<br>E1 24% worse<br>E4 31% worse | **2 of 2 worse**<br>E1 46% worse<br>E4 41% worse | **2 of 2 worse**<br>E1 54% worse<br>E4 50% worse | **2 of 2 worse**<br>E1 37% worse<br>E4 31% worse |
| Health | **1 of 2 worse**<br>M1 30% worse<br>M2 about the same (3% better) | **1 of 2 worse**<br>M1 64% worse<br>M2 7% better | **1 of 2 worse**<br>M1 83% worse<br>M2 about the same (2% better) | **1 of 2 worse**<br>M1 64% worse<br>M2 about the same (4% worse) |
| Time | **0 of 1 worse**<br>T1 about the same (1% better) | **0 of 1 worse**<br>T1 about the same (1% worse) | **1 of 1 worse**<br>T1 6% worse | **0 of 1 worse**<br>T1 about the same (5% worse) |
| Credit and savings | **2 of 3 worse**<br>C1 about the same (5% worse)<br>S5 15% worse<br>S6 24% worse | **2 of 3 worse**<br>C1 about the same (3% better)<br>S5 36% worse<br>S6 73% worse | **3 of 3 worse**<br>C1 9% worse<br>S5 40% worse<br>S6 82% worse | **2 of 3 worse**<br>C1 40% worse<br>S5 about the same (3% better)<br>S6 36% worse |
| Mobility | **1 of 2 worse**<br>P1 7% worse<br>J1 about the same (5% worse) | **2 of 2 worse**<br>P1 13% worse<br>J1 12% worse | **1 of 1 worse** (1 without data)<br>P1 no data<br>J1 16% worse | **1 of 1 worse** (1 without data)<br>P1 no data<br>J1 20% worse |
| Leisure and goods | **0 of 1 worse**<br>L1 60% better | **0 of 1 worse**<br>L1 89% better | **0 of 1 worse**<br>L1 96% better | **0 of 1 worse**<br>L1 98% better |

## Rows

Values are 30-39 averages for cohorts born 1950-1985 and 30-34
averages for 1990, 1995. `k/n` marks a window with k of n years of data.
Change columns: born 1985 (30-39) and born 1990 (30-34), each vs 1960 and 1970.

### Bottom line

| ID | Row | 1950 | 1955 | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B3 | A young family's basket (housing, health, transport, education, childcare at 1990s amounts, plus student loan payments at each year's borrowing), share of householder income (percent of income) | 53.2 | 53.3 | 53.7 | 52.9 | 55.6 | 61.5 | 61.8 | 57.4 | 55.9 | – | 7% worse | about the same (3% worse) | about the same (2% worse) | 5% worse |
| L2 | Share of income left after the young family's basket, householders 25-44 (percent of income) | 46.8 | 46.7 | 46.3 | 47.1 | 44.4 | 38.5 | 38.2 | 42.6 | 44.1 | – | 8% worse | about the same (4% worse) | about the same (3% worse) | 6% worse |
| B4 | The young family's basket at the 20th income percentile, householders 30-39 (percent of income) | 104.2 | 108.5 | 110.4 | 107.6 | 114.7 | 134.5 | 137.4 | 123.4 | 119.0 | – | 12% worse | 8% worse | 5% worse | 11% worse |
| B5 | The young family's basket at the 80th income percentile, householders 30-39 (percent of income) | 33.1 | 32.2 | 31.5 | 30.2 | 30.6 | 33.0 | 33.0 | 30.3 | 29.2 | – | context | context | context | context |
| B1 | The 1990s basket of housing, health care, transportation and education, share of householder income (percent of income) | 49.0 | 48.0 | 47.6 | 45.8 | 46.7 | 50.1 | 48.9 | 45.0 | 44.2 | – | context | context | context | context |
| B2 | What households actually spent on the same four items, share of income (percent of income) | 50.5 (6/10) | 49.3 | 48.5 | 48.1 | 46.8 | 46.3 | 46.1 | 44.7 | 43.7 | 40.3 (1/5) | context | context | context | context |
| W1 | Real median weekly earnings, full-time workers (1982-84 dollars per week) | 319.2 | 319.8 | 316.7 | 327.6 | 336.4 | 336.2 | 343.1 | 359.5 | 369.0 | – | context | context | context | context |
| W2 | Real median household income (current-year dollars, CPI-U-RS adjusted (Census)) | 65,217 (6/10) | 65,527 | 67,593 | 71,124 | 72,648 | 71,597 | 74,604 | 81,362 | 83,652 | 87,460 (1/5) | context | context | context | context |

- B3: Weights: what married couples whose oldest child is under 6 spent in 1990-1999 (BLS CE), plus childcare at the share paying families spent in the 1990s (SIPP, about 7%). Prices: rent, utilities, household furnishings and operations, transportation, tuition and day care CPIs, with CE housing split into those three parts and its babysitting and day care removed so childcare is counted once (A-047); health uses the medical CPI through 1999 and the worker's family premium contribution (KFF) after (A-038). Income: median income of householders 25-44. Day care prices for 1990 come from the broader CPI for tuition, school fees and child care, joined at 1991. Student loan payments are added at each year's level (share of 30-39 families carrying debt times the estimated payment), because the BLS education line counts only tuition paid that year (A-040).
- L2: 100 minus the young-family basket's share of median householder income (B3). What remains for food, savings, everything else. A raise counts only as far as these costs did not rise with it (A-042, A-046).
- B4: The same basket as B3, in the same dollars, against household income at the 20th percentile for householders 30-39 (CPS ASEC via IPUMS, R-29). Over 100% means the household could not buy the 1990s young-family basket on its income; many such families get Medicaid, CHIP or childcare subsidies or buy less (A-049).
- B5: The same basket as B3 against household income at the 80th percentile for householders 30-39 (R-29). Not graded: shown beside B4 to show how the same costs land on higher-income families (A-049).
- B1: Fixed quantities: the amounts households headed by 25-44-year-olds bought in 1990-1999 (CE), priced with each item's CPI (housing split into rent, utilities and household goods, A-047) and divided by median income of householders 25-44 (Census H-10), both relative to 1990-1999. It answers 'what would the 1990s basket cost now'; B2 shows what families actually spent. Leaves out childcare, food and the employer share of premiums; the CPIs adjust for quality (A-029). Detail: the young-family basket (B3) is the graded one.
- B2: BLS CE, households headed by 25-44-year-olds. Falls when families buy less (less housing, less education) or prices fall (cars).
- W1: Pay is the denominator for the cost rows, so it is shown but not counted as better or worse (A-032).
- W2: Pay is the denominator for the cost rows, so it is shown but not counted as better or worse (A-032).

### Housing

| ID | Row | 1950 | 1955 | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H8 | Median house price, in years of householder income (ages 25-44) (years of income) | 3.1 | 3.4 | 3.5 | 3.6 | 4.0 | 4.3 | 4.4 | 4.5 | 4.5 | 4.0 (1/5) | 29% worse | 12% worse | 30% worse | 20% worse |
| H1 | Mortgage payment on the median house, share of income of householders 25-44 (percent of gross income) | 36.6 | 31.3 | 27.8 | 26.0 | 26.6 | 24.9 | 22.7 | 24.6 | 26.4 | 27.4 (1/5) | context | context | context | context |
| H2 | Down payment on the median house, in months of income of householders 25-44 (months of gross income) | 3.8 | 4.1 | 4.2 | 4.3 | 4.8 | 5.1 | 5.2 | 5.4 | 5.4 | 4.8 (1/5) | context | context | context | context |
| H3 | Rent price relative to median full-time earnings (index, 1990 = 100) | 96.1 | 98.7 | 98.5 | 97.6 | 98.7 | 100.8 | 104.0 | 106.0 | 105.3 | – | 8% worse | 7% worse | 6% worse | 8% worse |
| H6 | Housing cost actually paid, share of income, householders 30-39 (renters and owners) (percent of income) | 21.3 (5/10) | 21.5 | 21.4 | 21.3 | 22.8 | 24.2 | 23.5 | 22.9 | 22.9 | – | context | context | context | context |
| H7 | Housing spending, share of income, households headed by 25-44-year-olds (percent of income) | 28.8 (6/10) | 28.4 | 28.2 | 27.8 | 27.6 | 27.7 | 26.9 | 26.0 | 25.4 | 24.4 (1/5) | context | context | context | context |
| R1 | Adults 25-34 living in a parent's home (percent of adults) | 11.0 (7/10) | 11.6 | 11.8 | 11.2 | 11.3 | 12.8 (9/10) | 15.1 (9/10) | 16.3 | 16.4 | – | 38% worse | 44% worse | 37% worse | 54% worse |
| R2 | Householders 30-39 who own their home (percent of householders) | 59.6 (8/10) | 57.6 | 57.4 | 59.6 | 60.5 | 56.8 | 52.4 | 52.6 | 53.8 | 52.1 (1/5) | 8% worse | 13% worse | about the same (5% worse) | 11% worse |
| H4 | Homeownership rate, householders under 35 | *pending R-04* | | | | | | | | | | | | | |
| H5 | Median gross rent at fixed unit size, share of renter income | *pending R-03* | | | | | | | | | | | | | |

- H8: Median sales price of houses sold (new homes, Census/HUD) over median income of householders 25-44 (Census H-10). The price of entry before interest rates; a 10% down payment is a tenth of it (H2).
- H1: Detail, not graded (A-041): rate-driven and buyers only. It looked better in millennials' 30s because the 30-year rate averaged 4.5% in 2015-2024 (8.1% in the 1990s); with rates back near 7% it was 35.0% (2022), 37.3% (2023), 35.2% (2024), above any 1990s year.
- H2: Detail, not graded: a 10% down payment is a tenth of the price-to-income ratio (H8), so grading both would count price twice.
- H6: American Housing Survey, every other year 1985-2023, filled between surveys (A-026) and extended to 2024 by the ACS change (A-036). Realized spending: it falls when families double up or buy less house, so it is shown, not graded (A-030). Renters alone rose from 24.3% (1985) to 28.8% (2023) of income; owners fell (R-22). Detail: what families paid after adjusting (doubling up, smaller homes, fewer buyers).
- H7: BLS Consumer Expenditure Survey, back to 1984. Realized spending, shown beside the crowding rows (A-030).
- R1: Census CPS table AD-1. Census flags population-control breaks in some years (R-20). Graded as an outcome of housing availability (A-041); later marriage and childbearing also shift living with a parent.
- R2: Census CPS/HVS Table 12, annual from 1982 (R-22). Runs 0-3 points above the ACS owner share in 2005-2024. Graded as an outcome of housing availability (A-041); later marriage and childbearing also shift owning a home.

### Family formation

| ID | Row | 1950 | 1955 | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F1 | Day care and preschool price relative to median full-time earnings (index, 1990 = 100) | – | 102.5 (4/10) | 106.6 (9/10) | 113.5 | 122.3 | 131.8 | 137.6 | 134.7 | 130.4 | – | context | context | context | context |
| F2 | Childcare payments, share of family income, anchored to the 1990s survey level (percent of family income) | 5.0 | 6.1 | 7.0 | 7.5 | 8.2 | 9.3 | 9.5 | 8.9 | 8.6 | – | 27% worse | 8% worse | 26% worse | 10% worse |
| X5 | Center infant care price, share of median family income (DOL county data) (percent of family income) | – | – | – | – | 11.6 (2/10) | 12.0 (7/10) | 12.4 | 12.6 (8/10) | 12.4 (3/5) | – | context | context | context | context |
| R3 | Married couples with a child under 6 where both parents work (percent of couples) | – | – | 57.6 (5/10) | 56.0 | 54.6 | 54.3 | 55.6 | 59.0 | 60.7 | 62.2 (1/5) | context | context | context | context |
| R4 | Mothers of children under 6 in the labor force (percent of mothers) | 52.6 | 57.0 | 61.2 | 63.8 | 63.5 | 63.8 | 64.8 | 66.7 | 68.4 | 68.9 (1/5) | context | context | context | context |
| F3 | Gap between ideal and actual number of children | *pending R-16* | | | | | | | | | | | | | |
| R5 | Median age at first marriage, women (years) | 23.0 | 23.9 | 24.6 | 25.1 | 25.4 | 26.1 | 27.1 | 28.0 | 28.4 | 28.4 (1/5) | context | context | context | context |
| R6 | Mother's mean age at first birth (years) | 23.5 | 24.1 | 24.5 | 24.9 | 25.1 | 25.5 | 26.3 | 27.1 | 27.4 | – | context | context | context | context |

- F1: Not graded: F2 uses the same day care price index, so grading both would count childcare twice (A-032).
- F2: Starts from what paying families with employed mothers spent in the 1990s (SIPP, about 7% of income) and moves it with the CPI day care index relative to median income of householders 25-44. A modeled series (A-035). It runs above the survey's own later readings: 8.2% modeled vs 6.4% measured in 2005, 9.7% vs 7.2% in 2011, so paying families appear to have bought less or cheaper care. DOL infant center prices were 11.4% (2008) and 12.0% (2022) of median family income (X5). Day care prices before 1991 come from the broader CPI for tuition, school fees and child care.
- X5: Balanced panel of counties, 2008-2022 (R-02). A check on F2, not graded.
- R3: BLS, from 1995 (R-23). More two-earner families means more families paying for childcare, and household income that grew partly through a second job. Shown, not graded: it can mean opportunity or necessity. Composition caveat (author, 2026-12-07): people now have children later, so parents of under-6s are older, more educated and further into careers than in the 1990s; part of this rise reflects who has young children, not only the need to pay for care.
- R4: BLS databook 1975-2021, extended to 2025 by the change in a second BLS table (A-037). Shown, not graded. Composition caveat (author, 2026-12-07): people now have children later, so parents of under-6s are older, more educated and further into careers than in the 1990s; part of this rise reflects who has young children, not only the need to pay for care.
- R5: Census Table MS-2 (R-31). Not graded: later marriage can be a choice or a cost; shown as context.
- R6: NCHS National Vital Statistics Reports, 1970-2024 (R-31). Not graded: later first births can be a choice or a cost; shown as context.

### Education

| ID | Row | 1950 | 1955 | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E1 | College tuition and fees (sticker) relative to median full-time earnings (index, 1990 = 100) | 79.8 | 101.0 | 124.4 | 141.2 | 164.8 | 198.7 | 220.3 | 213.4 | 201.1 | – | 72% worse | 29% worse | 77% worse | 37% worse |
| E2 | Net price of a public four-year college, in weeks of median earnings | *pending R-05* | | | | | | | | | | | | | |
| E3 | Families headed by someone 30-39 holding education debt (percent of families) | 14.6 (1/10) | 15.4 (6/10) | 16.5 | 18.4 | 23.1 | 31.2 | 37.8 | 39.2 | 38.4 | 35.7 (1/5) | context | context | context | context |
| E4 | Student loan payments, share of income, households 30-39 that carry student debt (estimated) (percent of income) | 1.3 (1/10) | 1.2 (6/10) | 1.5 | 2.3 | 3.3 | 3.8 | 4.1 | 4.0 | 3.7 | 3.6 (1/5) | 157% worse | 21% worse | 198% worse | 31% worse |

- E3: Not graded: holding education debt is a response to tuition (E1) and to access to grants and loans.
- E4: Median balance among 30-39 families with education debt (Fed SCF), repaid over 10 years at 6%, over median income of householders 25-44 (A-040). An estimate: income-driven plans lower actual payments, and 2020-2023 was a payment pause. The share carrying student debt rose from about 15% (1989) to 36-39% (2019-2025) (E3).

### Health

| ID | Row | 1950 | 1955 | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M1 | Worker premium contribution for family coverage, share of median full-time earnings (percent of earnings) | – | – | 5.5 (1/10) | 6.5 (6/10) | 7.7 | 9.9 | 11.7 | 11.7 | 11.0 | – | – | 51% worse | – | 64% worse |
| X3 | Total family premium (employer plus worker), share of median full-time earnings (percent of earnings) | – | – | 20.4 (1/10) | 24.7 (6/10) | 29.6 | 36.3 | 40.8 | 42.1 | 41.8 | – | context | context | context | context |
| M2 | Death rate, ages 25-54, age-adjusted, excluding 2020-2022 (deaths per 100,000) | – | – | 236.6 (1/10) | 240.7 (6/10) | 238.4 | 229.8 | 230.4 | 240.9 | 251.7 | – | – | about the same (1% worse) | – | about the same (4% worse) |
| X4 | Drug overdose death rate, ages 25-54, age-adjusted (deaths per 100,000) | – | – | 11.2 (1/10) | 13.9 (6/10) | 17.4 | 21.9 | 29.2 | 43.1 | 51.1 | – | context | context | context | context |
| X1 | CPI health insurance index relative to earnings (index, 1990 = 100) | – | – | – | – | 101.7 (4/10) | 99.4 (9/10) | 100.1 | 103.4 | 104.0 | – | context | context | context | context |

- M1: KFF series starts 1999, so there is no 1990 grade. Deductibles (single coverage, 2006 onward) are in the R-01 findings and not yet added to this row.
- X3: Not graded. Employers pay most of the premium, and economists generally find workers bear it through lower wages; this row shows how much compensation health coverage absorbs.
- M2: CDC WONDER 1999-2024. Graded without the pandemic years 2020-2022 (A-034); with them, the 1985 cohort's decade is 9% worse than Gen X's, without them about the same. Overdose deaths at these ages roughly tripled (X4).
- X4: Not graded; a cause within M2. CDC WONDER D76 and D158 (R-07).
- X1: Not graded. BLS prices health insurance by the retained-earnings method, which tracks insurer margins rather than premiums (A-013).

### Time

| ID | Row | 1950 | 1955 | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T1 | Commute hours per year, on-site worker (hours per year) | 176.1 | 180.8 | 190.4 | 199.6 | 202.1 | 203.4 | 210.3 | 213.8 | 212.2 | 219.2 (1/5) | 12% worse | 6% worse | 15% worse | about the same (5% worse) |
| T2 | Average weekly hours, production and nonsupervisory workers (hours per week) | 34.8 | 34.5 | 34.3 | 34.1 | 33.8 | 33.6 | 33.6 | 33.8 | 34.0 | 33.7 (1/5) | context | context | context | context |
| T3 | Unpaid housework and childcare, couple with a child under 6, hours per week (hours per week) | – | – | – | 56.0 (2/10) | 54.7 (7/10) | 54.3 | 55.8 | 59.4 | 61.6 | – | context | context | context | context |

- T1: Decennial census means for 1990 and 2000, ACS 1-year means from 2006, filled linearly between (A-021, A-026). Both exclude people who work from home (A-015).
- T2: Not graded. Fewer hours can mean more free time or lost income; the series alone cannot tell which.
- T3: BLS American Time Use Survey, 2003-2024: mother's average plus father's average, partnered parents 25-44. The work did not go away as more mothers took paid jobs: the couple total rose from 56 (2003) to 63 (2024) hours, all of it from fathers. Older diary studies for parents of children under 18 put couples at about 42 hours (1985) and 48 (2000) (Bianchi, Robinson and Milkie, read from Pew 2013 charts); those are a different survey and group and are not joined to this row (A-044). Not graded: the survey starts in 2003, so only millennials' 30s are fully covered.

### Credit and savings

| ID | Row | 1950 | 1955 | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 | Household debt payments, share of disposable income (percent) | – | – | – | – | 15.3 (5/10) | 13.9 | 12.1 | 11.1 | 10.5 | 11.2 (1/5) | context | context | context | context |
| S2 | Adults 30-39 who could cover a $400 emergency with cash or equivalent | *pending R-09* | | | | | | | | | | | | | |
| S3 | Median net worth, families headed by someone under 35 (thousands of 2025 dollars) | 20,510 (1/10) | 21,608 (6/10) | 21,555 | 21,848 | 20,541 | 16,494 | 15,158 | 25,872 | 35,748 | 32,820 (1/5) | context | context | context | context |
| C1 | Credit-card interest rate on accounts paying interest (percent per year) | – | – | 15.5 (5/10) | 14.6 | 14.0 | 13.8 | 14.1 | 17.0 | 19.1 | 22.3 (1/5) | – | 21% worse | – | 40% worse |
| S4 | Credit card balances flowing into serious delinquency, ages 30-39 (percent of balances, Q4) | – | – | – | 8.4 (5/10) | 8.8 | 7.7 | 5.9 | 6.1 | 6.5 | 8.6 (1/5) | context | context | context | context |
| S5 | Accessible net worth (excluding retirement accounts and home equity), families headed by someone 30-39 (2025 dollars) | 18,419 (1/10) | 19,767 (6/10) | 20,472 | 20,539 | 18,678 | 15,053 | 12,518 | 16,484 | 20,851 | 17,900 (1/5) | 19% worse | 12% worse | about the same (4% better) | about the same (3% better) |
| S6 | Families headed by someone 30-39 with negative net worth (percent of families) | 13.9 (1/10) | 11.4 (6/10) | 11.1 | 10.7 | 11.2 | 14.8 | 17.7 | 15.8 | 13.6 | 13.7 (1/5) | 42% worse | 42% worse | 25% worse | 36% worse |

- S1: Not graded. Covers all households, dominated by older owners with locked-in rates (A-014).
- S3: Not graded. Includes retirement accounts and home equity, which young families cannot spend; S5 is the graded version (A-024, A-027).
- C1: Fed G.19, from 1994. Rates were flat from 2000 to 2019 and rose after 2022 (R-21).
- S4: Not graded: a household response, not a condition (A-031). Lower delinquency can reflect tighter lending after the 2009 CARD Act, stimulus in 2020-2021, or more careful borrowing; the data cannot tell these apart.
- S5: SCF triennial microdata, filled linearly between surveys (A-026). Education and other debts are subtracted (A-027). Computed by tools/research/r18_scf_accessible.py.
- S6: Federal Reserve Survey of Consumer Finances summary extract, every three years from 1989, filled between surveys (A-026). The early-boomer window rests on the 1989 survey alone (R-31).

### Mobility

| ID | Row | 1950 | 1955 | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 | Children earning more than their parents at about age 30 (percent of birth cohort) | 74.0 | 67.3 | 59.0 | 58.8 | 60.2 | 56.0 | 52.1 | – | – | – | – | – | – | – |
| J1 | Workers 30-39 in a family-supporting job (full-time, full-year, over the 1990s median wage, own employer health and retirement plans) (percent of wage and salary workers) | 25.4 | 24.2 | 23.8 | 24.7 | 24.2 | 22.7 | 21.3 | 20.3 | 19.8 | – | 15% worse | 16% worse | 14% worse | 20% worse |

- P1: Indexed by birth year; a cohort is the mean of its five birth years (A-022). Data end with the 1984 birth cohort. Chetty et al. (2017).
- J1: CPS ASEC via IPUMS (R-28). Line: 56,180 dollars (2025), the 1990s median wage of full-year full-time workers 30-39. Health question changed in 1987 (early-boomer level not fully comparable); retirement plan scaled for the 2014 redesign (A-048).

### Leisure and goods

| ID | Row | 1950 | 1955 | 1960 | 1965 | 1970 | 1975 | 1980 | 1985 | 1990 (30-34) | 1995 (30-34) | 1985 vs 1960 | 1985 vs 1970 | 1990 (30-34) vs 1960 | 1990 (30-34) vs 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L1 | Television price relative to median full-time earnings (index, 1990 = 100) | 156.2 | 105.8 | 79.0 | 52.0 | 25.6 | 9.4 | 2.8 | 1.1 | 0.7 | – | 99% better | 96% better | 99% better | 98% better |
| X2 | CPI internet services index relative to earnings (index, 1990 = 100) | – | – | 93.0 (2/10) | 85.7 (7/10) | 71.9 | 56.2 | 48.6 | 42.6 | 39.3 | – | context | context | context | context |

- X2: Not graded. BLS adjusts internet prices for speed, so a flat bill for a faster plan reads as a price drop (A-003). Actual bills are research task R-13.

