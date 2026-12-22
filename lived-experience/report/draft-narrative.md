# Draft narrative: Americans in their 30s, by birth cohort

Version: 2026-12-07, fourth pass, from the card in [report-card.md](report-card.md).
The card compares birth cohorts across their 30s (A-006) and shows percent
changes, not letter grades. People born in 1985 (millennials) lived their
30s in 2015-2024; people born in 1970 (Gen X) in 2000-2009; people born in
1960 (late boomers) in 1990-1999. People born in 1990 are compared on ages
30-34 (2020-2024).

## Eighth pass: housing graded on price, cost and availability (2026-12-07)

The mortgage-share row read as housing being better for millennials. The only row
saying so was the mortgage-payment share, which fell because the 30-year rate
averaged 4.5% in 2015-2024 (8.1% in the 1990s), covers only buyers, and ran
35-37% of income in 2022-2024 once rates rose. Housing is now graded on:

| Row | Late boomers' 30s | Gen X | Millennials |
|---|---|---|---|
| Median house price, years of householder income (H8) | 3.46 | 4.00 | 4.47 |
| Rent relative to pay (H3, 1990 = 100) | 98.5 | 98.7 | 106.0 |
| Owning at 30-39 (R2) | 57.4% | 60.5% | 52.6% |
| Adults 25-34 living with a parent (R1) | 11.8% | 11.3% | 16.3% |

Housing grades F against late boomers and D against Gen X. The mortgage
share, the down payment and housing actually paid are detail rows. None of
the housing rows controls for the number of earners; for young families
(married couple, child under 6) the BLS reports 1.7 earners per household in
1990, 2005 and 2025. Born 1985 vs born 1970, ages 30-39: 11 of 13 graded
measures are 5% or more worse.

## Seventh pass: the young-family basket (2026-12-07)

The average-household basket (B1) stayed flat because transportation got
cheaper and the costs that rose most for young families were not in it.
The young-family basket (B3) weights what married couples whose oldest child
is under 6 spent in the 1990s, adds childcare at the share paying families
spent, and prices health by the worker's family premium from 1999.

| Basket | Late boomers' 30s | Gen X | Millennials |
|---|---|---|---|
| Young family (B3) | 56.4% | 59.0% | 62.0% |
| Average household (B1) | 48.6% | 48.8% | 49.1% |

Millennials' young-family basket is 10% worse than late boomers' and 5% worse
than Gen X's. Late boomers to millennials, in points of householder income:
health coverage +4.1 (the worker's premium contribution rose 2.2 times as
fast as income), housing +2.1, childcare +1.9, education +0.4,
transportation -2.9 (`report/analysis/basket_contributions.csv`).

## Sixth pass: review fixes, housing history, childcare (2026-12-07)

An adversarial review found no arithmetic errors and several framing problems;
the fixes are in `tools/merges/2026-12-07_review-fixes.py`. Counts now use a
5% band ("about the same") and come from the data; childcare is graded once;
working-age deaths are compared without 2020-2022; the basket uses the median
income of householders 25-44 and sits beside what families actually spent.

Born 1985 vs born 1970, ages 30-39: **8 of 11 graded measures are 5% or more
worse.** Better: the monthly mortgage share (6%) and TV prices. About the same:
working-age deaths outside the pandemic years (1%).

**The basket (B1, B2).** The 1990s basket of housing, health care,
transportation and education costs 48.6% of householder income at late
boomers' prices, 48.8% at Gen X's and 49.1% at millennials'. What families
actually spent on those items fell from 48.5% to 46.8% to 44.7%. By item,
millennials vs late boomers: housing about the same price relative to income
but about 6% less bought; health care 9% more expensive and 23% more bought;
transportation 25% cheaper and 9% more bought; education 56% more expensive
and 24% less bought (`report/analysis/basket_decomposition.csv`).

**Housing, all three generations (H6, R1, R2).** Housing cost actually paid by
householders 30-39: 21.4%, 22.8%, 22.9% of income (AHS). Owning at 30-39:
57.4%, 60.5%, 52.6%. Adults 25-34 living with a parent: 11.8%, 11.3%, 16.3%.
Renters alone went from 24.3% (1985) to 28.8% (2023) of income.

**Childcare (F2, R3, R4).** Paying families with employed mothers spent about
7% of family income on care in the 1990s (SIPP). Moved by day care prices
relative to householder income, that becomes 8.1% for Gen X and 8.8% for
millennials, 8% worse; the survey's own later readings are lower (6.4% in
2005, 7.2% in 2011). Mothers of children under 6 in the labor force: 61.2%,
63.5%, 66.7%. Married couples with a child under 6 where both work: 54.6%
(Gen X's 30s), 59.0% (millennials'). More families pay for care, and part of
household income growth comes from the second job.

## Fifth pass: conditions, outcomes and responses (2026-12-07)

The author objected that related rows were counted separately, that the mortgage
row covers only buyers, that cheaper rent can mean more roommates, and that
credit-card delinquency is a household response. The card now separates:

- **Conditions** (graded): prices and terms families face. Rent relative to
  pay, the down payment, day care, tuition, the worker's health premium,
  commute time, the credit-card interest rate, TV prices.
- **Outcomes** (graded): working-age deaths, mobility, spendable savings.
- **Responses** (shown, not graded): housing cost actually paid, adults living
  with parents, homeownership, education-debt holding, credit-card delinquency.
- **Pay** (shown, not graded): the denominator.

> **[Claude: honest correction]** A fixed basket of housing, health care,
> transportation and education, weighted by what 25-44-year-old households
> spent in the 1990s, took 49.1% of household income across late boomers'
> 30s, 49.3% across Gen X's and 50.3% across millennials' (B1). Rent rose
> 3.0 times and medical prices 3.5 times since 1990, against 2.8 times for
> median household income; transportation rose 2.3 times and carries a 16%
> weight, which offsets most of the rest. The basket leaves out childcare and
> the employer share of health premiums, and its transportation and medical
> price indexes adjust for quality (A-029). Suggested line: "Across the basics
> as a whole, the bill held steady; the strain sits in specific items:
> health premiums, tuition, the down payment, childcare and credit."

> **[Claude: honest correction]** Housing cost actually paid by householders
> 30-39 fell from 24.3% of income (2005) to 22.3% (2024), and CE housing
> spending for 25-44-year-olds fell from 28.2% (1990s) to 26.0% (2015-2024).
> Over the same years adults 25-34 living with a parent rose from 11.3%
> (Gen X's 30s) to 16.3% (millennials') and owner-occupancy among 30-39
> householders fell from 59% (2005) to 53% (2024). The lower spending shares
> fit the author's point that families bought less or shared more; the data do not
> show which.

> **[Claude: honest correction]** The credit-card interest rate on accounts
> paying interest was flat from 2000 (14.9%) to 2019 and rose to 22.3% by
> 2025 (C1, 21% worse for millennials' 30s than Gen X's). Rejection rates for
> applicants 40 and under fell from 26.3% (2013) to 17.0% (2026) (NY Fed SCE,
> R-21), so tighter approval is not visible in that series. The CARD Act did
> cut cards to under-21s (CFPB 2013: new cards to under-21s fell to 43.5% of
> 2007 levels).

Graded measures, born 1985 vs born 1970: 9 of 10 worse (all but TV prices).

## Born 1985 vs born 1970, averaged over ages 30-39

"Worse" means a higher cost or a lower income for a family.

| Subject | Row | Change |
|---|---|---|
| Headline economy | W1 real median full-time weekly earnings | 7% better |
| | W2 real median household income | 12% better |
| Housing | H1 mortgage payment, share of income | 6% better |
| | H2 down payment, months of income | 13% worse |
| | H3 same-unit rent relative to pay | 7% worse |
| Family formation | F1 day care price relative to pay | 10% worse |
| Education | E1 sticker tuition relative to pay | 29% worse |
| | E3 families 30-39 holding education debt | 70% worse (23% to 39% of families) |
| Health | M1 worker's family premium, share of pay | 51% worse (7.7% to 11.7%) |
| | M2 death rate, ages 25-54 | 9% worse (238 to 260 per 100,000) |
| Time | T1 commute hours per year | 6% worse (202 to 214 hours) |
| Financial security | S4 credit-card delinquency, ages 30-39 | 31% better (8.8% to 6.1%) |
| | S5 accessible net worth, families 30-39 | 12% worse ($18,700 to $16,500) |
| Leisure and goods | L1 TV price relative to pay | 96% better |

All 14 rows with data for both cohorts moved. Five improved (the two pay
rows, the monthly mortgage share, credit-card delinquency, and TV prices),
and nine got worse. Mobility (P1) has no data for the 1985 cohort; against
the 1960 cohort, 52% of people born in 1980-1984 out-earned their parents,
against 59% of those born in 1960-1964 (12% worse).

## Findings

1. **Pay rose, and health coverage took a larger share of it.** Real
   full-time earnings rose 7% between the two cohorts' 30s, while the
   worker's family premium contribution rose from 7.7% to 11.7% of those
   earnings (M1). The full family premium, employer share included, rose
   from 29.6% to 42.1% of median full-time earnings (X3, context).
2. **Education debt became common.** 39% of families headed by someone 30-39
   carried education debt across the 1985 cohort's 30s, against 23% for the
   1970 cohort and 17% for the 1960 cohort (E3).
3. **Working-age deaths rose.** The death rate at ages 25-54 averaged 260 per
   100,000 across the 1985 cohort's 30s, against 238 for the 1970 cohort
   (M2). The 2020-2022 pandemic years fall in that window (330 in 2021), and
   so do overdoses: the overdose death rate at these ages averaged 43 per
   100,000, against 17 (X4, context). In 2024 the all-cause rate was back to
   240.
4. **Spendable savings fell.** Median net worth excluding retirement accounts
   and home equity averaged $16,500 for families 30-39 across the 1985
   cohort's 30s, against $18,700 (1970 cohort) and $20,500 (1960 cohort)
   (S5, SCF microdata, R-18).
5. **Down payments, rent, childcare, and commutes all moved the wrong way**
   by 6% to 13% (H2, H3, F1, T1).

## Net worth (The author's question, 2026-12-07)

SCF figures are inflation-adjusted to 2025 dollars, and SCF net worth
subtracts all debts, education loans included. The rise in total net worth
for families under 35 ($21,070 in 1992, $32,820 in 2025) sits mostly in
retirement accounts and home equity: the share of under-35 families with a
retirement account rose from 32% to 49%, and their homeownership stayed near
36%. The card shows total net worth as context (S3) and compares accessible
net worth (S5).

> **[Claude: honest correction]** The monthly mortgage payment on the median
> new house averaged 28.5% of median household income across the 1985
> cohort's 30s, against 30.5% for the 1970 cohort and 31.9% for the 1960
> cohort (H1). Mortgage rates averaged 4.5% in 2015-2024 and 8.1% in
> 1990-1999. People born in 1990 are at 30.8% for ages 30-34, 2% worse than
> the 1970 cohort. Higher prices show up in the down payment (H2) more than
> the monthly payment.

> **[Claude: honest correction]** Credit-card balances of 30-39-year-olds
> going 90+ days delinquent averaged 6.1% across the 1985 cohort's 30s,
> against 8.8% for the 1970 cohort (S4). The 1970 cohort's 30s include the
> 2008-2009 crisis, and the 1985 cohort's include the 2020-2021 stimulus
> years. The 2025 value (8.6%) is above the 1985 cohort's average.

> **[Claude: honest correction]** Accessible net worth for people born in
> 1990, ages 30-34, averaged $20,900, 3% above the 1970 cohort at the same
> ages (S5). The 2022 survey, inside that window, was the highest on record
> for young families.

## Gaps before this goes to an outside reader

- Homeownership by age (R-04), infant-care prices (R-02), college net price
  (R-05), fertility gap (R-16), mobility after the 1984 birth cohort (R-08).
- Rent at fixed size (R-03), blocked on a Census API key.
- Counterarguments (R-11) in the register.
- Sensitivity runs (spec §5.5).
