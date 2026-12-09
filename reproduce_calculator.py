"""Reproduce the vacancy tax calculator's results without a browser.

This is a line-by-line Python port of compute() in docs/calculator.js. It reads the
same data file the website uses (docs/data/property_layers.js, built by
make_property_map.py) and prints the year-by-year table for the calculator's default
inputs, which are the numbers quoted in Step 5 of the website and README
(90 households lifted in year 1, 267 by year 10, burden rate 53.4% -> 52.7%).

Usage:
    python3 reproduce_calculator.py                 # website defaults
    python3 reproduce_calculator.py --rate 3        # Vancouver's rate
    python3 reproduce_calculator.py --help          # all inputs

If you change the model in docs/calculator.js, change it here too.
"""
import argparse
import json
import math
from pathlib import Path

DATA = Path(__file__).parent / "docs" / "data" / "property_layers.js"

# Renter households in Providence, ACS 2024 1-year, table B25070 (acs_rent_burden_providence.csv).
# The denominator leaves out the 1,978 households whose rent share could not be computed.
RENTERS = 43560
COMPUTED = RENTERS - 1978
BURDENED = 22192

RES_USES = {"Single Family", "2-5 Family", "Residential Condo", "Apartments", "Combination"}
EXEMPT_USES = {"Vote of City", "School", "Church", "Charitable", "Municipal"}


def load_vacant():
    text = DATA.read_text()
    data = json.loads(text[text.index("{"): text.rindex("}") + 1])
    return data["vacant"]


def taxable_properties(vacant):
    """Same filters, in the same order, as calculator.js."""
    seen, taxable = set(), []
    for v in vacant:
        if not v.get("total"):
            continue
        if v.get("use") in EXEMPT_USES or v.get("use") == "TSA":
            continue
        key = f"{v.get('addr')}|{v.get('total')}"
        if key in seen:
            continue
        seen.add(key)
        taxable.append(v)
    return taxable


def js_round(x):
    """JavaScript Math.round (halves round up)."""
    return math.floor(x + 0.5)


def compute(p, taxable):
    res = [v for v in taxable if v.get("use") in RES_USES]
    res_value = sum(v.get("total") or 0 for v in res)
    res_units = sum(v.get("units") or 0 for v in res)
    lst = res if p.scope == "res" else taxable
    other_value = 0 if p.scope == "res" else sum(v.get("total") or 0 for v in lst) - res_value
    value_per_home = res_value / res_units if res_units else 0
    rate, collect = p.rate / 100, min(100, p.collect) / 100
    take, sub_share = min(100, p.take) / 100, min(100, p.sub_share) / 100
    city_share = min(100, max(1, p.city_share)) / 100
    covenant, years = max(1, p.covenant), min(30, max(1, p.years))

    returned = js_round(res_units * take)
    affordable = p.income * 0.3 / 12
    gap = max(0, p.rent - affordable)
    burdened = gap > 0
    vacant, bank = res_units - returned, 0.0
    renovated, rows = [], []
    for t in range(1, years + 1):
        value = other_value + vacant * value_per_home
        revenue = value * rate * collect
        sub_funds = revenue * sub_share
        bank += revenue - sub_funds
        subsidized = math.floor(sub_funds / (gap * 12)) if burdened else 0
        city_cost = p.rehab * city_share
        new_reno = min(vacant, math.floor(bank / city_cost)) if city_cost > 0 else 0
        bank -= new_reno * city_cost
        active = sum(renovated[max(0, t - 1 - covenant): t - 1])
        renovated.append(new_reno)
        vacant -= new_reno
        lifted = min(BURDENED, subsidized + (active if burdened else 0))
        rows.append((t, revenue, subsidized, new_reno, active, lifted, (BURDENED - lifted) / COMPUTED))
    return len(lst), res_units, returned, rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rate", type=float, default=2, help="tax rate, %% of assessed value per year (default 2)")
    ap.add_argument("--scope", choices=["res", "all"], default="res", help="res = vacant homes only (default)")
    ap.add_argument("--collect", type=float, default=100, help="%% of tax collected (default 100)")
    ap.add_argument("--take", type=float, default=25, help="%% of vacant homes owners rent at market rent (default 25)")
    ap.add_argument("--income", type=float, default=48760, help="household income (default: median renter, $1,219/mo x 40)")
    ap.add_argument("--rent", type=float, default=2396, help="monthly rent (default: RIHousing avg 2-bed, $2,396)")
    ap.add_argument("--sub-share", type=float, default=50, help="%% of revenue to rent subsidies (default 50)")
    ap.add_argument("--rehab", type=float, default=100000, help="renovation cost per home (default 100,000)")
    ap.add_argument("--city-share", type=float, default=50, help="%% of renovation the city pays (default 50)")
    ap.add_argument("--covenant", type=float, default=30, help="years a converted home stays affordable (default 30)")
    ap.add_argument("--years", type=int, default=10, help="years to project (default 10)")
    p = ap.parse_args()

    taxable = taxable_properties(load_vacant())
    n_taxed, res_units, returned, rows = compute(p, taxable)
    print(f"Properties taxed: {n_taxed}; vacant homes in tax base: {res_units:.0f}; "
          f"returned to market by owners: {returned}")
    print(f"Burden rate now: {BURDENED / COMPUTED:.1%}")
    print(f"{'Year':>4} {'Revenue':>12} {'Subsidized':>10} {'Converted':>9} {'In use':>6} {'Lifted':>6} {'Burden':>7}")
    for t, rev, sub, new, act, lifted, br in rows:
        print(f"{t:>4} {'$' + format(js_round(rev), ','):>12} {sub:>10} {new:>9.0f} {act:>6.0f} {lifted:>6.0f} {br:>7.1%}")


if __name__ == "__main__":
    main()
