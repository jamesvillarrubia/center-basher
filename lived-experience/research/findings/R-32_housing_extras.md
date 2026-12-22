# R-32 Housing extras

Labels: READ = number seen in a file or page fetched this session from the primary source. SECONDARY = from a web-search summary only, not opened. COMPUTED = my arithmetic on READ inputs.
Raw files: `lived-experience/data/raw/research/R-32/`

## 1. Mortgage lock-in

### Share of outstanding mortgages by rate (READ, FHFA NMDB outstanding mortgage statistics, national, all mortgages)
Source: https://www.fhfa.gov/document/d/nmdb/nmdb-outstanding-mortgage-statistics-all-quarterly.zip (series PCT_INTRATE_LT_3, _3_4, _4_5; share of loans, end of quarter). "Below 4%" and "below 5%" are COMPUTED sums of the buckets. Full quarterly series: `R-32_nmdb_rate_share.csv`.

| Quarter | <3% | <4% | <5% | >=6% |
|---|---|---|---|---|
| 2019Q4 | 3.5 | 37.4 | 76.6 | 11.1 |
| 2020Q4 | 12.8 | 51.8 | 80.9 | 9.5 |
| 2021Q4 | 24.3 | 64.2 | 84.9 | 7.8 |
| 2022Q4 | 23.4 | 61.8 | 82.1 | 8.6 |
| 2023Q4 | 22.0 | 57.7 | 76.7 | 13.5 |
| 2024Q4 | 20.8 | 53.9 | 71.8 | 18.0 |
| 2025Q4 | 19.5 | 50.1 | 67.0 | 21.9 |
| 2026Q2 (latest) | 19.2 | 49.1 | 65.6 | 22.5 |

Unit is loan count (the file also has PCT_UPB; not pulled). Peak of <4% in the series I printed (Q4 only) is 2021Q4; search summaries put the quarterly peak at 65.1% in 2022Q1 (SECONDARY, not checked in the CSV).

### Sales prevented and price effect (READ, FHFA WP 24-03, Aug 2024 revision, Batzer, Coste, Doerner, Seiler)
PDF https://www.fhfa.gov/sites/default/files/2024-08/wp2403.pdf, abstract and intro text.
- Each percentage point that market rates exceed the existing rate cuts quarterly sale probability by 18.1%.
- Lock-in prevented 1.72 million sales, 2022Q2 to 2024Q2.
- Lock-in cut sales of fixed-rate-mortgage homes by 45% in 2024Q2.
- Lock-in raised home prices by 7.0%. The paper's text I read states 7.0%; the 5.6% direct-rate price drop and the earlier March 2024 version (1.33 million sales, 5.7% price rise, 57% sales reduction in 2023Q4) are SECONDARY (search summary).
- 96% of borrowers hold fixed rates; 57% of those had a rate below 4% in 2024Q2 (READ, same PDF). The NMDB all-mortgage <4% figure for 2024Q2 is lower (about 54%), because the paper counts fixed-rate loans only.
- Sales losses are "mostly lost, not just delayed" (READ).
- The FHFA FAQ (READ, https://fhfa.gov/document/wp2403-lock-in-faqs.pdf) says the lock-in dataset has Borrower_Age. The xlsx links in the FAQ returned 404, so age breakdowns were NOT obtained.

### By age / generation
- Freddie Mac (READ, https://www.freddiemac.com/research/insight/interest-rate-dispersion-by-generation, NMDB, loans originated since 1990, active Jan 2024): "Every generation except Gen Z has at least half its mortgages with interest rates below 4%." Exact shares are in an image exhibit I could not read.
- FEDS 2024-088 (Aladangady, Krimmel, Scharlemann): lock-in explains 44% of the 2021-22 drop in mortgage-borrower mobility (SECONDARY).
- Fonseca & Liu, Journal of Finance 79(6): a 1 pp lower rate delta cuts moving rates by 0.68 pp, 9% (SECONDARY, via Wharton summary). No prevented-sales count in that paper.
- No source found giving rate share by borrower age.

## 2. Real estate by generation (READ + COMPUTED)
Source: Fed DFA, https://www.federalreserve.gov/releases/z1/dataviz/download/dfa-generation-levels.csv (series "Real estate", owner-occupied, market value; $ millions). Data through 2026Q2. Share = generation / sum of the four generations (Silent, BabyBoom, GenX, Millennial). DFA generation bounds: boomers 1946-64, Gen X 1965-80, millennials 1981-96. Files: `R-32_dfa_realestate_share_by_generation.csv`, `R-32_dfa_realestate_percapita.csv`.

| Date | Boomer | Gen X | Millennial | Silent |
|---|---|---|---|---|
| 1990Q4 | 33.6% | 1.0% | 0 | 65.4% |
| 2000Q4 | 44.9% | 10.6% | 0 | 44.4% |
| 2010Q4 | 49.2% | 20.7% | 2.5% | 27.6% |
| 2019Q4 | 43.6% | 30.6% | 11.5% | 14.2% |
| 2024Q4 | 41.0% | 29.6% | 20.0% | 9.3% |
| 2026Q2 | 41.3% | 28.7% | 22.4% | 7.6% |

Headline: boomers held 33.6% of household real estate in 1990Q4 (ages 26-44); millennials held 20.0% in 2024Q4 (ages 28-43) and 22.4% in 2026Q2. Gen X at ages 30s (2000-2009): 10.6% in 2000Q4 (ages 20-35, so early) and 30.6% in 2019Q4 (ages 39-54, not their 30s).

Per capita (COMPUTED). Population: Census intercensal 1990 (ages 26-44, Apr 1990, 77.65M; total 248.79M) and Census Vintage 2024 (ages 28-43, Jul 2024, 74.19M; total pop from AGE=999 row). Formula: generation real estate / generation population.
- Boomers 1990Q4: $30,848 per person nominal; $74,064 in 2024 dollars (CPI-U annual avg factor 2.40, FRED CPIAUCSL); 1.09 times the US average per capita.
- Millennials 2024Q4: $126,691 per person; 0.92 times the US average per capita.
- Caveats: age brackets approximate the birth-year bounds; DFA real estate covers owner-occupied housing only; DFA includes people who own nothing, so this is per head, not per owner.

## 3. Years to save a 20% down payment
Published estimates (SECONDARY, search summaries, not opened): 5.7 years in 1988 (median income $28,100) and about 7.2 years in a later Zillow analysis; HotPads 77 months at a 20% savings rate for a median-income renter; Zillow "more than 25 years" for a typical renter at the median renter savings rate; Realtor.com 7 years in 2025, 12 in 2022. Methods differ; no decade series by renter found.

Computed estimate, `R-32_downpayment_years.csv` (READ inputs):
- Median sales price of houses sold, FRED MSPUS (Census/HUD, new houses sold; mean of four quarters). https://fred.stlouisfed.org/series/MSPUS
- Median household income, FRED MEHOINUSA646N (all households, nominal; series starts 1984). https://fred.stlouisfed.org/series/MEHOINUSA646N
- Formula: years = 0.20 x price / (s x income), s = share of gross income saved. Rent is not modeled; s is the net-of-rent saving rate.

| Year | Price | Income | Price/income | s=5% | s=10% | s=15% |
|---|---|---|---|---|---|---|
| 1985 | 84,275 | 23,620 | 3.57 | 14.3 | 7.1 | 4.8 |
| 1990 | 122,300 | 29,940 | 4.08 | 16.3 | 8.2 | 5.4 |
| 1995 | 133,475 | 34,080 | 3.92 | 15.7 | 7.8 | 5.2 |
| 2000 | 167,550 | 41,990 | 3.99 | 16.0 | 8.0 | 5.3 |
| 2005 | 236,550 | 46,330 | 5.11 | 20.4 | 10.2 | 6.8 |
| 2010 | 222,700 | 49,280 | 4.52 | 18.1 | 9.0 | 6.0 |
| 2015 | 294,150 | 56,520 | 5.20 | 20.8 | 10.4 | 6.9 |
| 2020 | 328,150 | 68,010 | 4.83 | 19.3 | 9.7 | 6.4 |
| 2024 | 418,975 | 83,160 | 5.04 | 20.2 | 10.1 | 6.7 |

Gaps: median renter income and median rent were not downloaded (renter income is not on FRED). Renter income runs well below all-household income, so renter-specific years would be longer. MSPUS is new houses only; existing-home prices differ. 1980 income is not in the FRED series.
