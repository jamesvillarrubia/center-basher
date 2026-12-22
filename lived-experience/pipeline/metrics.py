"""Pure functions behind the report card: payments, changes, and grades."""
from __future__ import annotations

import math

POINTS = {"A": 4, "B": 3, "C": 2, "D": 1, "F": 0}
LETTERS = {v: k for k, v in POINTS.items()}


def monthly_payment(principal: float, annual_rate: float, years: int) -> float:
    """Principal-and-interest payment on a fixed-rate, fully amortizing loan."""
    n = years * 12
    r = annual_rate / 12
    if r == 0:
        return principal / n
    return principal * r / (1 - (1 + r) ** -n)


def pct_change(base: float, current: float) -> float:
    return (current - base) / base * 100


def grade(change_pct: float | None, higher_is_worse: bool, thresholds: dict[str, float]) -> str:
    """Letter grade for a percent change against a baseline.

    `thresholds` holds upper bounds (exclusive) on the "worsening" change for A-D;
    anything at or above D's bound is F. A change exactly on a bound falls to the
    worse band.
    """
    if change_pct is None or (isinstance(change_pct, float) and math.isnan(change_pct)):
        return "n/a"
    worsening = change_pct if higher_is_worse else -change_pct
    for letter in ("A", "B", "C", "D"):
        if worsening < thresholds[letter]:
            return letter
    return "F"


def subject_grade(letters: list[str], min_rows: int = 1, require_all: bool = False) -> str:
    """Rounded mean on A=4..F=0 (A-008).

    "incomplete" when fewer than `min_rows` letters, or, with `require_all`, when
    any row passed in has no grade ("n/a"), so a missing row is never dropped silently.
    """
    if require_all and letters and any(g not in POINTS for g in letters):
        return "incomplete"
    pts = [POINTS[g] for g in letters if g in POINTS]
    if not pts:
        return "n/a" if min_rows <= 1 else "incomplete"
    if len(pts) < min_rows:
        return "incomplete"
    # Ties (x.5) round toward the worse grade (A-008).
    return LETTERS[math.ceil(sum(pts) / len(pts) - 0.5)]


def annual_commute_hours(one_way_minutes: float, workdays: int) -> float:
    """Round-trip commute time over a work year, in hours."""
    return one_way_minutes * 2 * workdays / 60


def window_mean(
    series: dict[int, float], start: int, end: int, interpolate: bool = False
) -> tuple[float | None, int, int]:
    """Mean of a yearly series over [start, end] and how many years it covers.

    With `interpolate`, years between two observations are filled linearly
    (sparse surveys, A-026); years before the first or after the last
    observation stay missing.
    """
    obs = {int(y): float(v) for y, v in series.items() if v is not None and not math.isnan(float(v))}
    total = end - start + 1
    vals = []
    years = sorted(obs)
    for y in range(start, end + 1):
        if y in obs:
            vals.append(obs[y])
        elif interpolate and years and years[0] < y < years[-1]:
            lo = max(k for k in years if k < y)
            hi = min(k for k in years if k > y)
            vals.append(obs[lo] + (obs[hi] - obs[lo]) * (y - lo) / (hi - lo))
    if not vals:
        return None, 0, total
    return sum(vals) / len(vals), len(vals), total


def worse_pct(change_pct: float | None, higher_is_worse: bool) -> float | None:
    """Percent change signed so that positive means worse for the family."""
    if change_pct is None or (isinstance(change_pct, float) and math.isnan(change_pct)):
        return None
    return change_pct if higher_is_worse else -change_pct


def describe_change(w: float | None, band: float = 0.5) -> str:
    """Words for a worse-signed change; within `band` percent it reads as about the same (A-033)."""
    if w is None or (isinstance(w, float) and math.isnan(w)):
        return "no data"
    if abs(w) < 0.5:
        return "no change"
    words = f"{abs(w):.0f}% {'worse' if w > 0 else 'better'}"
    return f"about the same ({words})" if abs(w) < band else words


def project_cohort(a: float | None, b: float | None, ca: int, cb: int, cz: int, cap: float | None = None) -> float | None:
    """Value for cohort cz if the per-birth-year growth rate from ca to cb continues (A-028)."""
    if a is None or b is None or a <= 0 or b <= 0:
        return None
    v = b * (b / a) ** ((cz - cb) / (cb - ca))
    return min(v, cap) if cap is not None else v


def basket_burden(weights: dict[str, float], price_rel: dict[str, float | None], income_rel: float | None) -> float | None:
    """Share of income a fixed basket takes (A-029).

    `weights` are base-period shares of income (percent); `price_rel` and
    `income_rel` are each component's price and income relative to the base
    period. Any missing input gives None.
    """
    if income_rel is None or any(price_rel.get(k) is None for k in weights):
        return None
    return sum(w * price_rel[k] for k, w in weights.items()) / income_rel


def chain_extend(base: dict[int, float], ext: dict[int, float]) -> dict[int, float]:
    """Extend `base` past its last year by `ext`'s growth from that year (A-036)."""
    out = dict(base)
    last = max(base)
    if last not in ext or not ext[last]:
        return out
    for y, v in sorted(ext.items()):
        if y > last and v is not None:
            out[y] = base[last] * v / ext[last]
    return out


def linked_index(early: dict[int, float], late: dict[int, float], at: int) -> dict[int, float]:
    """`early` through `at`, then `late`'s growth from `at` onward, on `early`'s scale (A-038)."""
    out = {y: v for y, v in early.items() if y <= at}
    for y, v in late.items():
        if y > at:
            out[y] = early[at] * v / late[at]
    return out


def loan_burden(balance: float | None, income: float | None, rate: float, years: int,
                share_pct: float | None = None) -> float | None:
    """Annual payment on `balance` (fixed-rate, fully amortizing) as a percent of `income` (A-040).

    With `share_pct`, the average across all families when only that percent carry the loan.
    """
    if balance is None or income is None or income <= 0:
        return None
    v = monthly_payment(balance, rate, years) * 12 / income * 100
    return v * share_pct / 100 if share_pct is not None else v


def anchored_linear_mean(series: dict[int, float], start: int, end: int, trend_years: int,
                         lo: float | None = None, hi: float | None = None) -> float | None:
    """Mean over [start, end] of a line anchored at the series' latest observed value (A-028).

    Slope: least squares over the last `trend_years` years of observations (at least 5 points).
    Each projected year is clamped to [lo, hi] before averaging.
    """
    obs = sorted((int(y), float(v)) for y, v in series.items() if v is not None and not math.isnan(float(v)))
    if not obs:
        return None
    last_year, anchor = obs[-1]
    pts = [(y, v) for y, v in obs if y > last_year - trend_years]
    if len(pts) < 5:
        return None
    n = len(pts)
    my = sum(y for y, _ in pts) / n
    mv = sum(v for _, v in pts) / n
    slope = sum((y - my) * (v - mv) for y, v in pts) / sum((y - my) ** 2 for y, _ in pts)
    vals = []
    for y in range(start, end + 1):
        v = anchor + slope * (y - last_year)
        if lo is not None:
            v = max(lo, v)
        if hi is not None:
            v = min(hi, v)
        vals.append(v)
    return sum(vals) / len(vals)


def left_share(basket_pct: float | None) -> float | None:
    """Percent of income left after a basket that takes `basket_pct` percent of it (A-046)."""
    if basket_pct is None or (isinstance(basket_pct, float) and math.isnan(basket_pct)):
        return None
    return 100.0 - basket_pct


def housing_other_ex_childcare(housing, shelter, utilities, personal_services):
    """CE housing spending other than shelter and utilities, minus personal services (A-047).

    The remainder is household operations, housekeeping supplies and furnishings, priced with the
    CPI household furnishings and operations index. Personal services (babysitting, day care) are
    removed because the basket adds childcare separately.
    """
    parts = (housing, shelter, utilities, personal_services)
    if any(p is None or (isinstance(p, float) and math.isnan(p)) for p in parts):
        return None
    return housing - shelter - utilities - personal_services


def family_supporting_job(weeks, hours, real_wage, threshold, employer_health, retirement_plan):
    """A-048: full-year (50+ weeks), full-time (35+ usual hours), real wage at or over the line,
    in the employer's group health plan and included in a retirement plan at work.
    None when a benefit question was not asked (so the year drops out, not counts as a no)."""
    if employer_health is None or retirement_plan is None:
        return None
    return bool(weeks >= 50 and hours >= 35 and real_wage >= threshold and employer_health and retirement_plan)


def rescale_share(share, from_income, to_income):
    """A share of `from_income` restated as a share of `to_income` (A-049): same dollars, other income."""
    if share is None or from_income is None or to_income is None or to_income == 0:
        return None
    return share * from_income / to_income
