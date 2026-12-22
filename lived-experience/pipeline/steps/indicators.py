"""Compute annual values for every `status: computed` indicator in config/indicators.yaml.

Formula types
  series          one series; options: splice (list, later wins), scale, year_shift
                  (assumption id holding year_shift), cap (assumption id holding latest_year_cap)
  ratio_index     numerator / denominator, rebased so 1990 (or first year) = 100
  share           numerator / (denominator * denominator_scale) * 100
  mortgage_share  P&I on price at rate, as % of income (A-004)
  down_payment_months  down payment as months of income (A-004)
  commute_hours   one-way minutes (spliced series) to annual hours (A-021)
"""
import pandas as pd
import yaml

from pipeline.metrics import rescale_share, annual_commute_hours, basket_burden, chain_extend, left_share, linked_index, loan_burden, monthly_payment

REBASE_YEAR = 1990  # index rows read as 1990 = 100, or the first year when later


def spliced(wide: pd.DataFrame, names: list[str]) -> pd.Series:
    out = pd.Series(dtype=float)
    for n in names:
        s = wide[n].dropna()
        out = pd.concat([out[~out.index.isin(s.index)], s]).sort_index()
    return out


def run(ctx):
    annual = pd.read_csv(ctx.input("annual") / "annual.csv")
    wide = annual.pivot(index="year", columns="series", values="value")
    config = yaml.safe_load(ctx.project_file("config/indicators.yaml").read_text())["indicators"]
    loan = ctx.assumption("A-004")

    rows = []
    computed: dict[str, pd.Series] = {}  # indicators computed so far in this step, for "residual"
    for ind in config:
        if ind["status"] != "computed":
            continue
        for aid in ind.get("assumptions", []):
            ctx.assumption(aid)  # fails if the step did not declare it or it is retired
        f = ind["formula"]
        t = f["type"]
        if t == "series":
            s = spliced(wide, f.get("splice") or [f["series"]])
            s = s * f.get("scale", 1)
            if "year_shift" in f:
                s.index = s.index + ctx.assumption(f["year_shift"])["year_shift"]
            if "cap" in f:
                s = s[s.index <= ctx.assumption(f["cap"])["latest_year_cap"]]
            if "exclude" in f:
                s = s[~s.index.isin(ctx.assumption(f["exclude"])["years"])]
        elif t == "ratio_index":
            ratio = (wide[f["numerator"]] / wide[f["denominator"]]).dropna()
            base = REBASE_YEAR if REBASE_YEAR in ratio.index else ratio.index[0]
            s = ratio / ratio[base] * 100
        elif t == "residual":
            # A-042: income left after a basket computed earlier in this step
            basket = computed[f["basket"]]
            if f.get("as_share"):  # A-046: percent of income left
                s = basket.map(left_share)
            else:
                s = (wide[f["income"]] * (1 - basket / 100)).dropna()
        elif t == "rescale":
            # A-049: a basket computed earlier in this step, restated against another household's income
            base_s = computed[f["basket"]]
            num, den = wide[f["from_income"]], wide[f["to_income"]]
            s = pd.Series({y: rescale_share(float(v), float(num[y]), float(den[y]))
                           for y, v in base_s.items() if pd.notna(num.get(y)) and pd.notna(den.get(y))}, dtype=float)
        elif t == "ratio":
            s = wide[f["numerator"]] / wide[f["denominator"]]
        elif t == "share":
            s = wide[f["numerator"]] / (wide[f["denominator"]] * f.get("denominator_scale", 1)) * 100
        elif t == "mortgage_share":
            price, rate, income = wide[f["price"]], wide[f["rate"]], wide[f["income"]]
            pay = [
                monthly_payment(p * (1 - loan["down_payment_share"]), r / 100, loan["term_years"]) * 12
                if pd.notna(p) and pd.notna(r) else float("nan")
                for p, r in zip(price, rate)
            ]
            s = pd.Series(pay, index=wide.index) / income * 100
        elif t == "down_payment_months":
            s = wide[f["price"]] * loan["down_payment_share"] / wide[f["income"]] * 12
        elif t == "basket":
            # A-029: base-period income shares, priced forward, over household income growth
            b0, b1 = f["base_years"]
            weights = {k: float(wide[w].loc[b0:b1].dropna().mean()) for k, (w, _) in f["components"].items()}

            def price_series(spec):
                # a series name, or {"link": [early, late], "at": year} joined by linked_index (A-038)
                if isinstance(spec, str):
                    return wide[spec]
                e, l_ = (wide[x].dropna().to_dict() for x in spec["link"])
                return pd.Series(linked_index(e, l_, spec["at"]), dtype=float).reindex(wide.index)

            prices = {k: price_series(p_) for k, (_, p_) in f["components"].items()}
            plus = None
            if "plus_loan" in f:  # A-040: student-loan payments at each year's borrowing, all families
                pl = f["plus_loan"]
                terms = ctx.assumption(pl["terms"])
                obs = {}
                for y in wide.index:
                    b, i_, sh = (wide[pl[k]].get(y) for k in ("balance", "income", "share"))
                    if pd.notna(b) and pd.notna(i_) and pd.notna(sh):
                        obs[y] = loan_burden(float(b), float(i_), terms["rate"], terms["years"], share_pct=float(sh))
                plus = pd.Series(obs, dtype=float).reindex(range(min(obs), max(obs) + 1)).interpolate()
                if pl.get("backfill"):  # A-045: hold the first survey value back to the given year
                    start = ctx.assumption(pl["backfill"])["backfill_to"]
                    plus = plus.reindex(range(min(start, min(obs)), max(obs) + 1)).bfill()
            inc = wide[f["income"]]
            if f.get("rebase") == "base_mean":
                base = lambda ser: float(ser.loc[b0:b1].dropna().mean())
            else:
                base = lambda ser: float(ser.get(f["rebase_year"]))
            inc0 = base(inc)
            p0 = {k: base(ser) for k, ser in prices.items()}
            vals = {}
            for y in wide.index:
                if pd.isna(inc.get(y)):
                    continue
                pr = {k: (ser.get(y) / p0[k]) if pd.notna(ser.get(y)) else None for k, ser in prices.items()}
                v = basket_burden(weights, pr, inc[y] / inc0)
                if v is not None and plus is not None:
                    v = v + plus.get(y) if pd.notna(plus.get(y)) else None
                if v is not None:
                    vals[y] = v
            s = pd.Series(vals, dtype=float)
        elif t == "chain":
            base = wide[f["base"]].dropna().to_dict()
            ext = wide[f["extend"]].dropna().to_dict()
            s = pd.Series(chain_extend(base, ext), dtype=float).sort_index()
        elif t == "sum":
            s = sum(wide[c] for c in f["series"])
        elif t == "anchored":
            # A-035: base-period level of `anchor`, moved by price relative to income
            b0, b1 = f["base_years"]
            pspec = f["price"]
            if isinstance(pspec, str):
                price = wide[pspec]
            else:  # {"link": [early, late], "at": year}
                e, l_ = (wide[x].dropna().to_dict() for x in pspec["link"])
                price = pd.Series(linked_index(e, l_, pspec["at"]), dtype=float).reindex(wide.index)
            ratio = (price / wide[f["income"]]).dropna()
            level = float(wide[f["anchor"]].loc[b0:b1].dropna().mean())
            s = level * ratio / float(ratio.loc[b0:b1].mean())
        elif t == "loan_burden":
            terms = ctx.assumption(f["terms"])
            vals = {}
            for y in wide.index:
                b, i_ = wide[f["balance"]].get(y), wide[f["income"]].get(y)
                if pd.notna(b) and pd.notna(i_):
                    vals[y] = loan_burden(float(b), float(i_), terms["rate"], terms["years"])
            s = pd.Series(vals, dtype=float)
        elif t == "commute_hours":
            workdays = ctx.assumption("A-021")["workdays"]
            s = spliced(wide, f["splice"]).map(lambda m: annual_commute_hours(m, workdays))
        else:
            raise ValueError(f"{ind['id']}: unknown formula type {t}")
        computed[ind["id"]] = s.dropna()
        for year, value in s.dropna().items():
            rows.append({"indicator": ind["id"], "year": int(year), "value": round(float(value), 4)})
    pd.DataFrame(rows).to_csv(ctx.out_dir / "indicators.csv", index=False)
