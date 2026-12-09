"""Draw rent against renter income in Providence, 2010-2025, after inflation.

Reads acs_income_rent_providence.csv (from fetch_acs_income.py) and writes
docs/figures/income_vs_rent.svg: median rent and median renter income in 2025 dollars, indexed to 2010 = 100,
so the lines show growth on one scale. The renter income line carries its 90% margin
of error as a band. Hover a point for the dollar value.

Standard library only. Run from the repo root:
    python3 make_income_rent_figure.py
"""

import csv
import os

IN_FILE = "acs_income_rent_providence.csv"
OUT_FILE = os.path.join("docs", "figures", "income_vs_rent.svg")

SERIES = [
    # (column in 2025 dollars, margin column or None, label, line color, label text color, suffix)
    ("median_gross_rent_2025usd", None, "Median rent", "#A51E23", "#84161A", "/mo"),
    ("median_income_renters_2025usd", "moe_median_income_renters", "Median renter income", "#3655AB", "#3655AB", "/yr"),
]
FIRST, LAST = 2010, 2025
Y_MIN, Y_MAX, Y_STEP = 80, 180, 10

W, H = 760, 520
LEFT, RIGHT, TOP, BOTTOM = 64, 200, 92, 110
PLOT_W = W - LEFT - RIGHT
PLOT_H = H - TOP - BOTTOM
FONT = 'font-family="Open Sans, Helvetica, Arial, sans-serif"'


def x_pos(year):
    return LEFT + (year - FIRST) / (LAST - FIRST) * PLOT_W


def y_pos(v):
    return TOP + (Y_MAX - v) / (Y_MAX - Y_MIN) * PLOT_H


def runs_of(years):
    runs, run = [], []
    for y in years:
        if run and y != run[-1] + 1:
            runs.append(run)
            run = []
        run.append(y)
    return runs + [run] if run else runs


def main():
    rows = {int(r["year"]): r for r in csv.DictReader(open(IN_FILE, newline="", encoding="utf-8"))}
    years = sorted(y for y in rows if FIRST <= y <= LAST)
    runs = runs_of(years)
    base = {col: float(rows[years[0]][col]) for col, *_ in SERIES}
    idx = lambda y, col: 100 * float(rows[y][col]) / base[col]
    # Margin in 2025 dollars: scale the nominal margin by the same CPI factor as the estimate
    def moe_2025(y, moe, col):
        nominal_col = col.replace("_2025usd", "")
        return float(rows[y][moe]) * float(rows[y][col]) / float(rows[y][nominal_col])

    last = years[-1]
    desc = "; ".join(f"{lab} {idx(last, col) - 100:+.0f}% from {years[0]} to {last}" for col, _, lab, *_ in SERIES)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="ir-title ir-desc">',
        f'<title id="ir-title">Rent and renter income in Providence after inflation, {years[0]}-{last}</title>',
        f'<desc id="ir-desc">Line chart indexed to {years[0]} = 100, in 2025 dollars. {desc}. '
        f'Rent was nearly flat through 2019, then rose sharply; median renter income rose through 2021, then slipped.</desc>',
        f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
        f'<clipPath id="ir-plot"><rect x="{LEFT}" y="{TOP}" width="{PLOT_W}" height="{PLOT_H}"/></clipPath>',
        f'<text x="{LEFT}" y="34" {FONT} font-size="19" font-weight="bold" fill="#3655AB">'
        f'Rents were flat in the 2010s, then outran renter incomes after 2021</text>',
        f'<text x="{LEFT}" y="58" {FONT} font-size="14" fill="#555">'
        f'Providence, after inflation (2025 dollars), indexed so {years[0]} = 100</text>',
    ]
    for v in range(Y_MIN, Y_MAX + 1, Y_STEP):
        y = y_pos(v)
        stroke = "#b9bfcc" if v == 100 else "#e8e8ee"
        parts.append(f'<line x1="{LEFT}" y1="{y:.1f}" x2="{LEFT + PLOT_W}" y2="{y:.1f}" stroke="{stroke}" stroke-width="1"/>')
        parts.append(f'<text x="{LEFT - 10}" y="{y + 4:.1f}" {FONT} font-size="12.5" fill="#5B6474" text-anchor="end">{v}</text>')
    parts.append(f'<text x="{LEFT + PLOT_W - 4}" y="{y_pos(100) - 6:.1f}" {FONT} font-size="11.5" fill="#5B6474" '
                 f'text-anchor="end">{years[0]} level</text>')
    b = TOP + PLOT_H
    for year in range(FIRST, LAST + 1):
        if year % 5 == 0 or year == LAST:
            label = "2020*" if year == 2020 else str(year)
            parts.append(f'<text x="{x_pos(year):.1f}" y="{b + 22}" {FONT} font-size="12.5" fill="#5B6474" text-anchor="middle">{label}</text>')
        parts.append(f'<line x1="{x_pos(year):.1f}" y1="{b}" x2="{x_pos(year):.1f}" y2="{b + 4}" stroke="#bbb"/>')

    for col, moe, lab, color, *_ in SERIES:
        if not moe:
            continue
        for run in runs:
            hi = [(x_pos(y), y_pos(100 * (float(rows[y][col]) + moe_2025(y, moe, col)) / base[col])) for y in run]
            lo = [(x_pos(y), y_pos(100 * (float(rows[y][col]) - moe_2025(y, moe, col)) / base[col])) for y in reversed(run)]
            parts.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in hi + lo)}" fill="{color}" fill-opacity="0.10" clip-path="url(#ir-plot)"/>')
    for col, moe, lab, color, *_ in SERIES:
        for a, c in zip(runs, runs[1:]):
            parts.append(f'<line x1="{x_pos(a[-1]):.1f}" y1="{y_pos(idx(a[-1], col)):.1f}" x2="{x_pos(c[0]):.1f}" '
                         f'y2="{y_pos(idx(c[0], col)):.1f}" stroke="{color}" stroke-width="1.5" stroke-dasharray="2 4" opacity="0.7"/>')
        for run in runs:
            pts = " ".join(f"{x_pos(y):.1f},{y_pos(idx(y, col)):.1f}" for y in run)
            parts.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
    for col, moe, lab, color, _, suffix in SERIES:
        for y in years:
            v = float(rows[y][col])
            extra = f" (± ${moe_2025(y, moe, col):,.0f})" if moe else ""
            tip = f"{lab}, {y}: ${v:,.0f}{suffix} in 2025 dollars{extra}; index {idx(y, col):.0f}"
            cx, cy = x_pos(y), y_pos(idx(y, col))
            parts.append(f'<g><circle cx="{cx:.1f}" cy="{cy:.1f}" r="10" fill="transparent"/>'
                         f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4" fill="{color}" stroke="#ffffff" stroke-width="2"/>'
                         f'<title>{tip}</title></g>')

    # Direct end labels, nudged apart so they never overlap
    ends = sorted(((y_pos(idx(last, col)), col, lab, tc, suffix) for col, _, lab, _, tc, suffix in SERIES))
    placed = []
    for y, col, lab, tc, suffix in ends:
        y = max(y, placed[-1] + 36) if placed else y
        placed.append(y)
        lx = x_pos(last) + 12
        parts.append(f'<text x="{lx:.1f}" y="{y - 3:.1f}" {FONT} font-size="13" font-weight="bold" fill="{tc}">{lab}'
                     f'<tspan x="{lx:.1f}" dy="16" font-weight="normal" fill="#2F3A4A">'
                     f'{idx(last, col):.0f} (${float(rows[last][col]):,.0f}{suffix})</tspan></text>')

    notes = [
        "Source: U.S. Census Bureau, ACS 1-year estimates for Providence city: median gross rent (B25064) and median",
        "renter household income (B25119); BLS CPI-U, U.S. city average, for inflation. Retrieved Dec. 9, 2026.",
        "*No 1-year ACS release for 2020. The band is the 90% margin of error on renter income. Each year describes whoever",
        "rented that year, not the same households over time. The 2021 survey followed pandemic aid, which raised incomes.",
    ]
    for i, t in enumerate(notes):
        parts.append(f'<text x="{LEFT}" y="{H - 64 + 16 * i}" {FONT} font-size="11.5" fill="#666">{t}</text>')
    parts.append("</svg>")
    os.makedirs(os.path.dirname(OUT_FILE), exist_ok=True)
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(parts) + "\n")
    print(f"Wrote {OUT_FILE}")


if __name__ == "__main__":
    main()
