import math

from pipeline.metrics import grade, monthly_payment, pct_change, subject_grade

THRESHOLDS = {"A": -15, "B": -5, "C": 5, "D": 25}


def test_monthly_payment_matches_standard_amortization():
    # $200,000 at 6% for 30 years: textbook value 1199.10
    assert math.isclose(monthly_payment(200_000, 0.06, 30), 1199.10, abs_tol=0.01)


def test_monthly_payment_zero_rate_is_straight_line():
    assert monthly_payment(360_000, 0.0, 30) == 1000


def test_pct_change():
    assert pct_change(100, 125) == 25


def test_grade_higher_is_worse():
    assert grade(-20, higher_is_worse=True, thresholds=THRESHOLDS) == "A"
    assert grade(-10, higher_is_worse=True, thresholds=THRESHOLDS) == "B"
    assert grade(0, higher_is_worse=True, thresholds=THRESHOLDS) == "C"
    assert grade(10, higher_is_worse=True, thresholds=THRESHOLDS) == "D"
    assert grade(40, higher_is_worse=True, thresholds=THRESHOLDS) == "F"


def test_grade_boundaries_fall_to_the_worse_band():
    assert grade(5, higher_is_worse=True, thresholds=THRESHOLDS) == "D"
    assert grade(25, higher_is_worse=True, thresholds=THRESHOLDS) == "F"
    assert grade(-5, higher_is_worse=True, thresholds=THRESHOLDS) == "C"


def test_grade_higher_is_better_flips_sign():
    assert grade(20, higher_is_worse=False, thresholds=THRESHOLDS) == "A"
    assert grade(-30, higher_is_worse=False, thresholds=THRESHOLDS) == "F"


def test_grade_missing_value():
    assert grade(None, higher_is_worse=True, thresholds=THRESHOLDS) == "n/a"


def test_subject_grade_averages_letter_points():
    assert subject_grade(["A", "F"]) == "C"
    assert subject_grade(["D", "F", "F"]) == "F"
    assert subject_grade(["n/a"]) == "n/a"
    assert subject_grade(["B", "n/a"]) == "B"


def test_annual_commute_hours_is_round_trip_times_workdays():
    from pipeline.metrics import annual_commute_hours
    assert annual_commute_hours(30, 240) == 240
    assert math.isclose(annual_commute_hours(27.4, 240), 219.2)


def test_window_mean_full_coverage():
    from pipeline.metrics import window_mean
    s = {1990: 10.0, 1991: 20.0, 1992: 30.0}
    assert window_mean(s, 1990, 1992) == (20.0, 3, 3)


def test_window_mean_reports_partial_coverage_without_interpolation():
    from pipeline.metrics import window_mean
    s = {1990: 10.0, 1992: 30.0}
    assert window_mean(s, 1990, 1993) == (20.0, 2, 4)


def test_window_mean_interpolates_inside_observed_range_only():
    from pipeline.metrics import window_mean
    s = {1989: 10.0, 1992: 40.0}  # triennial survey
    # 1990 = 20, 1991 = 30, 1992 = 40; 1993 is past the last observation
    assert window_mean(s, 1990, 1993, interpolate=True) == (30.0, 3, 4)


def test_window_mean_empty_window():
    from pipeline.metrics import window_mean
    assert window_mean({2000: 1.0}, 1990, 1994) == (None, 0, 5)


def test_subject_grade_requires_min_rows():
    assert subject_grade(["A"], min_rows=2) == "incomplete"
    assert subject_grade(["A", "n/a"], min_rows=2) == "incomplete"
    assert subject_grade(["A", "F"], min_rows=2) == "C"


def test_subject_grade_require_all_marks_missing_rows_incomplete():
    # Financial security vs 1990 on the first card: S3 graded A, S1 and S4 had no data
    assert subject_grade(["A", "n/a", "n/a"], require_all=True) == "incomplete"
    assert subject_grade(["D"], require_all=True) == "D"
    assert subject_grade(["A", "A", "F"], require_all=True) == "B"
    assert subject_grade([], require_all=True) == "n/a"


def test_subject_grade_ties_round_toward_the_worse_grade():
    # Financial security, born 1985 vs 1970: S4 A + S5 D = 2.5 -> C, not B (A-008)
    assert subject_grade(["A", "D"]) == "C"
    assert subject_grade(["B", "C"]) == "C"


def test_worse_pct_signs_change_by_direction():
    from pipeline.metrics import worse_pct
    assert worse_pct(12.0, higher_is_worse=True) == 12.0
    assert worse_pct(12.0, higher_is_worse=False) == -12.0
    assert worse_pct(None, higher_is_worse=True) is None


def test_describe_change():
    from pipeline.metrics import describe_change
    assert describe_change(12.4) == "12% worse"
    assert describe_change(-7.0) == "7% better"
    assert describe_change(0.3) == "no change"
    assert describe_change(None) == "no data"


def test_project_cohort_continues_the_rate_per_birth_year():
    from pipeline.metrics import project_cohort
    # 100 (born 1970) -> 121 (born 1985) is 1.21x over 15 years; 10 more years gives 121 * 1.21**(10/15)
    assert math.isclose(project_cohort(100, 121, 1970, 1985, 1995), 121 * 1.21 ** (10 / 15))
    assert project_cohort(None, 121, 1970, 1985, 1995) is None
    assert project_cohort(0, 121, 1970, 1985, 1995) is None


def test_project_cohort_caps_percent_shares():
    from pipeline.metrics import project_cohort
    assert project_cohort(40, 80, 1970, 1985, 1995, cap=100) == 100


def test_basket_burden_prices_a_fixed_basket_against_income():
    from pipeline.metrics import basket_burden
    w = {"housing": 30.0, "health": 5.0}  # percent of income in the base period
    # housing price doubled, health price tripled, income doubled
    assert math.isclose(basket_burden(w, {"housing": 2.0, "health": 3.0}, 2.0), 30.0 + 7.5)
    assert basket_burden(w, {"housing": 2.0, "health": None}, 2.0) is None


def test_describe_change_with_noise_band():
    from pipeline.metrics import describe_change
    assert describe_change(3.0, band=5) == "about the same (3% worse)"
    assert describe_change(-4.4, band=5) == "about the same (4% better)"
    assert describe_change(12.0, band=5) == "12% worse"


def test_chain_extend_links_later_years_by_growth():
    from pipeline.metrics import chain_extend
    base = {2021: 23.0, 2023: 22.7}
    ext = {2023: 22.0, 2024: 22.3}
    out = chain_extend(base, ext)
    assert out[2023] == 22.7 and math.isclose(out[2024], 22.7 * 22.3 / 22.0)
    assert chain_extend(base, {2024: 1.0}) == base  # no overlap year: nothing added


def test_linked_index_joins_two_price_series_at_a_year():
    from pipeline.metrics import linked_index
    early = {1997: 90.0, 1998: 95.0, 1999: 100.0, 2000: 104.0}
    late = {1999: 1000.0, 2000: 1100.0, 2001: 1210.0}
    out = linked_index(early, late, at=1999)
    assert out[1997] == 90.0 and out[1999] == 100.0
    assert math.isclose(out[2000], 110.0) and math.isclose(out[2001], 121.0)


def test_loan_burden_holders_and_all_families():
    from pipeline.metrics import loan_burden, monthly_payment
    pay = monthly_payment(30_000, 0.06, 10) * 12
    assert math.isclose(loan_burden(30_000, 100_000, 0.06, 10), pay / 100_000 * 100)
    assert math.isclose(loan_burden(30_000, 100_000, 0.06, 10, share_pct=40), pay / 100_000 * 100 * 0.4)
    assert loan_burden(None, 100_000, 0.06, 10) is None


def test_anchored_linear_projection():
    from pipeline.metrics import anchored_linear_mean
    s = {y: 10.0 + 0.5 * (y - 2010) for y in range(2010, 2026)}  # slope 0.5 a year, 2025 = 17.5
    # mean over 2025-2034 of 17.5 + 0.5*(y-2025) = 17.5 + 0.5*4.5 = 19.75
    assert math.isclose(anchored_linear_mean(s, start=2025, end=2034, trend_years=15), 19.75)


def test_anchored_linear_projection_anchors_on_latest_and_clamps():
    from pipeline.metrics import anchored_linear_mean
    s = {y: 50.0 - 5.0 * (y - 2010) for y in range(2010, 2021)}  # ends 2020 at 0, falling
    assert anchored_linear_mean(s, start=2025, end=2034, trend_years=15, lo=0.0) == 0.0
    assert anchored_linear_mean({2020: 1.0}, start=2025, end=2034, trend_years=15) is None


def test_left_share_is_income_not_taken_by_the_basket():
    from pipeline.metrics import left_share
    # A-046: the bottom line is the share of income left, so a raise counts only if costs did not rise with it
    assert math.isclose(left_share(63.6), 36.4)
    assert left_share(None) is None


def test_housing_other_excludes_shelter_utilities_and_childcare():
    from pipeline.metrics import housing_other_ex_childcare
    # CE 1995, married couples with oldest child under 6
    assert housing_other_ex_childcare(14518, 7985, 2323, 1630) == 14518 - 7985 - 2323 - 1630
    assert housing_other_ex_childcare(14518, 7985, 2323, None) is None


def test_family_supporting_job_needs_all_four_conditions():
    from pipeline.metrics import family_supporting_job
    ok = dict(weeks=52, hours=40, real_wage=60000, threshold=50000, employer_health=True, retirement_plan=True)
    assert family_supporting_job(**ok) is True
    assert family_supporting_job(**{**ok, "weeks": 40}) is False          # not full-year
    assert family_supporting_job(**{**ok, "hours": 30}) is False          # not full-time
    assert family_supporting_job(**{**ok, "real_wage": 49999}) is False   # pays under the line
    assert family_supporting_job(**{**ok, "employer_health": False}) is False
    assert family_supporting_job(**{**ok, "retirement_plan": False}) is False
    assert family_supporting_job(**{**ok, "employer_health": None}) is None  # not asked that year


def test_rescale_share_moves_a_share_to_another_income():
    from pipeline.metrics import rescale_share
    # a basket taking 57% of a $95,000 income takes 123% of $44,000
    assert abs(rescale_share(57.0, 95000, 44000) - 57.0 * 95000 / 44000) < 1e-9
    assert rescale_share(57.0, 95000, None) is None
