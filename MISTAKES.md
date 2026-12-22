# Mistakes (center-basher)

## 2026-12-08: housing split zeroed the housing budget weight on the published page

**What happened:** The A-047 commit renamed the basket's housing item to three parts ("housing: rent", "housing: utilities", "housing: furnishings and operations"). `export_artifact.py` looked up the budget weight with `item.split(" (")[0]`, found no "housing" key, and gave every housing row a weight of 0 on artifact version 25.
**Root cause:** The rename changed a key that a second script read, and no search for the old label's consumers ran before the export.
**Consequence:** Housing rows on the published page had zero budget weight for several hours.
**Prevention:** Before renaming a component or label, `rg` for every reader of that label and rerun each one, then check a known value (housing weight about 27) in the export.

## 2026-12-08: basket priced all CE "housing" with the CPI rent index

**What happened:** The fixed basket (B1, B3) weights housing with the CE "Housing" major group and prices the whole weight with CPI rent (CUUR0000SEHA). In 1990s CE data for couples with a child under 6, that group was about 56% shelter, 16% utilities and 28% household operations, supplies and furnishings. The card, images, tweet draft and Substack draft reported housing +2.7 points of income (millennials vs early boomers). Pricing each part with its own CPI (rent, SAH2 fuels and utilities, SAH3 furnishings and operations) gives roughly 31.9% to 27.3%, a fall of about 4.6 points. CE household operations also includes babysitting and day care, which overlaps the separate SIPP childcare line.
**Root cause:** The component map paired each CE major group with one price index without checking what the group contains.
**Consequence:** The headline basket increase (+9.4 points) is overstated by about 7 points; the "kept none of the raise" claim was built on it and drafted for public posting.
**Prevention:** Each basket weight is priced at the CE subcategory level that matches its CPI index (shelter with rent, utilities with SAH2, furnishings with SAH3), and childcare inside CE household operations is removed when childcare is added separately. A test asserts the housing weight sums its subcategories.

## 2026-12-07: report card gave Financial security an A vs 1990 from a single row

**What happened:** The lived-experience card graded Financial security A against 1990. Two of its three rows (debt service ratio, credit-card delinquency) have no data before 2000, so the A rested on median net worth alone. Against 2005, two A rows outvoted an F row (credit-card delinquency up 27%) and produced a B. The author read the grade as wrong.
**Root cause:** `subject_grade` (A-008) averaged whatever rows had data and printed a letter even when one row stood in for the subject. The card printed the row count beside the grade, but the count covered all years, not the baseline being graded.
**Consequence:** A headline grade contradicted the subject's own worst row and undercut trust in the card.
**Prevention:** A subject gets a letter only when every computed row in it has a grade for that comparison; otherwise the card prints "incomplete" (A-008, `subject_grade(require_all=True)`). Single-year baselines (1990's 10% mortgage rate) also distort rows; grade cohorts over an age window instead.
