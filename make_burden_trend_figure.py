"""Draw the cost-burdened and severely burdened renter counts for Providence, 2010-2025.

Reads acs_rent_burden_providence.csv and writes docs/figures/burden_trend.svg: two lines
(households paying 30% or more, and 50% or more, of income on rent and utilities), each
with its 90% margin of error as a shaded band. Hover a point for the count, its margin
and the share of renter households.

Standard library only. Run from the repo root:
    python3 make_burden_trend_figure.py
"""

import csv
import os

IN_FILE = "acs_rent_burden_providence.csv"
OUT_FILE = os.path.join("docs", "figures", "burden_trend.svg")
GEO = "Providence city, Rhode Island"

SERIES = [
    # (count column, margin column, share column, label, line color, label text color)
    # Site colors: royal #3655AB, and the City Council seal red for the most severe burden.
    # #A51E23 is a lighter step of the seal red (#84161A) so the line passes the palette check; labels use #84161A.
    ("cost_burdened_30plus", "moe_cost_burdened_30plus", "pct_cost_burdened",
     "Cost burdened (30%+)", "#3655AB", "#3655AB"),
    ("severely_burdened_50plus", "moe_severely_burdened_50plus", "pct_severely_burdened",
     "Severely burdened (50%+)", "#A51E23", "#84161A"),
]

FIRST, LAST = 2010, 2025
Y_MAX, Y_STEP = 30000, 5000

W, H = 760, 500
LEFT, RIGHT, TOP, BOTTOM = 70, 190, 92, 92
PLOT_W = W - LEFT - RIGHT
PLOT_H = H - TOP - BOTTOM
FONT = 'font-family="Open Sans, Helvetica, Arial, sans-serif"'


def x_pos(year):
    return LEFT + (year - FIRST) / (LAST - FIRST) * PLOT_W


def y_pos(v):
    return TOP + (Y_MAX - v) / Y_MAX * PLOT_H


def segments(years):
    """Split the years into runs with no gap (there is no 2020 release)."""
    runs, run = [], []
    for y in years:
        if run and y != run[-1] + 1:
            runs.append(run)
            run = []
        run.append(y)
    if run:
        runs.append(run)
    return runs


def main():
    rows = {}
    with open(IN_FILE, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["geography"] == GEO and r.get("moe_cost_burdened_30plus"):
                rows[int(r["year"])] = r
    years = sorted(y for y in rows if FIRST <= y <= LAST)
    runs = segments(years)
    first, last = rows[years[0]], rows[years[-1]]

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" '
        f'aria-labelledby="bt-title bt-desc">',
        f'<title id="bt-title">Cost-burdened renter households in Providence, {years[0]}-{years[-1]}</title>',
        f'<desc id="bt-desc">Line chart of Providence renter households paying 30% or more of income on rent '
        f'({int(first["cost_burdened_30plus"]):,} in {years[0]}, {int(last["cost_burdened_30plus"]):,} in {years[-1]}) '
        f'and 50% or more ({int(first["severely_burdened_50plus"]):,} in {years[0]}, '
        f'{int(last["severely_burdened_50plus"]):,} in {years[-1]}), with 90% margins of error. '
        f'Both fell from the early 2010s to a low around 2018-2021, then rose again.</desc>',
        f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
        f'<text x="{LEFT}" y="34" {FONT} font-size="19" font-weight="bold" fill="#3655AB">'
        f'Cost burden fell in the 2010s and has climbed back since 2021</text>',
        f'<text x="{LEFT}" y="58" {FONT} font-size="14" fill="#555">'
        f'Providence renter households paying 30%+ and 50%+ of income on rent; bands show the 90% margin of error</text>',
    ]

    # Gridlines and y labels (compact, since the axis reaches 10,000)
    for v in range(0, Y_MAX + 1, Y_STEP):
        y = y_pos(v)
        parts.append(f'<line x1="{LEFT}" y1="{y:.1f}" x2="{LEFT + PLOT_W}" y2="{y:.1f}" stroke="#e8e8ee" stroke-width="1"/>')
        label = "0" if v == 0 else f"{v // 1000}K"
        parts.append(f'<text x="{LEFT - 10}" y="{y + 4:.1f}" {FONT} font-size="12.5" fill="#5B6474" text-anchor="end">{label}</text>')
    parts.append(f'<text transform="translate(20 {TOP + PLOT_H / 2:.1f}) rotate(-90)" {FONT} font-size="12.5" '
                 f'fill="#333" text-anchor="middle">Renter households</text>')

    base = TOP + PLOT_H
    for year in range(FIRST, LAST + 1):
        if year % 5 == 0 or year == LAST or year == 2020:
            label = "2020*" if year == 2020 else str(year)
            parts.append(f'<text x="{x_pos(year):.1f}" y="{base + 22}" {FONT} font-size="12.5" fill="#5B6474" '
                         f'text-anchor="middle">{label}</text>')
        parts.append(f'<line x1="{x_pos(year):.1f}" y1="{base}" x2="{x_pos(year):.1f}" y2="{base + 4}" stroke="#bbb"/>')

    # Bands first, then lines, then markers on top
    for col, moe, pct, label, color, _ in SERIES:
        for run in runs:
            hi = [(x_pos(y), y_pos(int(rows[y][col]) + int(rows[y][moe]))) for y in run]
            lo = [(x_pos(y), y_pos(max(0, int(rows[y][col]) - int(rows[y][moe])))) for y in reversed(run)]
            pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in hi + lo)
            parts.append(f'<polygon points="{pts}" fill="{color}" fill-opacity="0.12" stroke="none"/>')
    for col, moe, pct, label, color, _ in SERIES:
        for a, b in zip(runs, runs[1:]):  # dotted bridge over 2020
            parts.append(f'<line x1="{x_pos(a[-1]):.1f}" y1="{y_pos(int(rows[a[-1]][col])):.1f}" '
                         f'x2="{x_pos(b[0]):.1f}" y2="{y_pos(int(rows[b[0]][col])):.1f}" stroke="{color}" '
                         f'stroke-width="1.5" stroke-dasharray="2 4" opacity="0.7"/>')
        for run in runs:
            pts = " ".join(f"{x_pos(y):.1f},{y_pos(int(rows[y][col])):.1f}" for y in run)
            parts.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2" '
                         f'stroke-linejoin="round" stroke-linecap="round"/>')
    for col, moe, pct, label, color, _ in SERIES:
        for y in years:
            r = rows[y]
            tip = (f"{label}, {y}: {int(r[col]):,} households (± {int(r[moe]):,}), "
                   f"{float(r[pct]):.1f}% of renter households")
            cx, cy = x_pos(y), y_pos(int(r[col]))
            parts.append(f'<g><circle cx="{cx:.1f}" cy="{cy:.1f}" r="10" fill="transparent"/>'
                         f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4" fill="{color}" stroke="#ffffff" stroke-width="2"/>'
                         f'<title>{tip}</title></g>')

    # Direct labels at the line ends (the ends sit far apart, so no legend box)
    for col, moe, pct, label, color, text_color in SERIES:
        r = rows[years[-1]]
        lx, ly = x_pos(years[-1]) + 12, y_pos(int(r[col])) - 4
        parts.append(f'<text x="{lx:.1f}" y="{ly:.1f}" {FONT} font-size="13" font-weight="bold" fill="{text_color}">'
                     f'{label}<tspan x="{lx:.1f}" dy="17" font-weight="normal" fill="#2F3A4A">'
                     f'{int(r[col]):,} in {years[-1]} ({float(r[pct]):.1f}%)</tspan></text>')

    parts.append(f'<text x="{LEFT}" y="{H - 40}" {FONT} font-size="11.5" fill="#666">'
                 f'Source: U.S. Census Bureau, ACS 1-year estimates, table B25070, Providence city (retrieved Dec. 9, 2026).</text>')
    parts.append(f'<text x="{LEFT}" y="{H - 24}" {FONT} font-size="11.5" fill="#666">'
                 f'*No 1-year ACS release for 2020. Shares exclude households whose rent share could not be computed.</text>')
    parts.append(f'<text x="{LEFT}" y="{H - 8}" {FONT} font-size="11.5" fill="#666">'
                 f'Overlapping bands mean a year-to-year change may be sampling noise rather than a real change.</text>')
    parts.append("</svg>")

    os.makedirs(os.path.dirname(OUT_FILE), exist_ok=True)
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(parts) + "\n")
    print(f"Wrote {OUT_FILE} ({years[0]}-{years[-1]}, {len(years)} years)")


if __name__ == "__main__":
    main()
