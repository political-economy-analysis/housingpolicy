"""Draw the rent cost-burden figure for the project website.

Reads acs_rent_burden_providence.csv and writes docs/figures/cost_burden.svg:
a line chart of the share of renter households paying 30% or more of income
on rent and utilities, Providence city vs. the Providence-Warwick MSA.

Standard library only. Run from the repo root:
    python3 make_figure.py
"""

import csv
import os

IN_FILE = "acs_rent_burden_providence.csv"
OUT_FILE = os.path.join("docs", "figures", "cost_burden.svg")

SERIES = [
    # (geography in the CSV, legend label, line color, dash pattern, label text color)
    # Colors from the City Council Task Force report: royal #3655AB and gold #CB9A18.
    # The gold label text is darkened so it is readable on white.
    ("Providence city, Rhode Island", "Providence city", "#3655AB", "", "#3655AB"),
    ("Providence-Warwick, RI-MA Metro Area", "Providence-Warwick metro area", "#CB9A18", "6 4", "#8A6408"),
]

RED, RED_TEXT = "#A51E23", "#84161A"  # City Council seal red: lighter step for marks, seal red for text

YEARS = [2019, 2020, 2021, 2022, 2023, 2024]  # 2020 has no ACS 1-year release
Y_MIN, Y_MAX, Y_STEP = 35, 60, 5

W, H = 760, 480
LEFT, RIGHT, TOP, BOTTOM = 80, 210, 90, 95
PLOT_W = W - LEFT - RIGHT
PLOT_H = H - TOP - BOTTOM


def x_pos(year):
    return LEFT + (year - YEARS[0]) / (YEARS[-1] - YEARS[0]) * PLOT_W


def y_pos(pct):
    return TOP + (Y_MAX - pct) / (Y_MAX - Y_MIN) * PLOT_H


def esc(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def main():
    data = {geo: {} for geo, *_ in SERIES}
    with open(IN_FILE, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            # Only the years on this chart's axis (the CSV also holds 2010-2018 and 2025)
            if row["geography"] in data and int(row["year"]) in YEARS:
                data[row["geography"]][int(row["year"])] = float(row["pct_cost_burdened"])

    font = 'font-family="Open Sans, Helvetica, Arial, sans-serif"'
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'role="img" aria-labelledby="fig-title fig-desc">',
        f'<title id="fig-title">Share of renter households that are cost burdened, 2019-2024</title>',
        f'<desc id="fig-desc">Line chart. Providence city rose from 46.0% in 2019 to 53.4% in 2024; '
        f'the Providence-Warwick metro area rose from 48.1% to 52.6%.</desc>',
        f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
        f'<text x="{LEFT}" y="34" {font} font-size="19" font-weight="bold" fill="#3655AB">'
        f'More than half of Providence renters are now cost burdened</text>',
        f'<text x="{LEFT}" y="58" {font} font-size="14" fill="#555">'
        f'Share of renter households paying 30% or more of income on rent and utilities</text>',
    ]

    # Horizontal gridlines and y-axis labels
    for pct in range(Y_MIN, Y_MAX + 1, Y_STEP):
        y = y_pos(pct)
        parts.append(f'<line x1="{LEFT}" y1="{y:.1f}" x2="{LEFT + PLOT_W}" y2="{y:.1f}" '
                     f'stroke="#e3e3e3" stroke-width="1"/>')
        parts.append(f'<text x="{LEFT - 10}" y="{y + 4:.1f}" {font} font-size="13" '
                     f'fill="#555" text-anchor="end">{pct}%</text>')

    # x-axis labels
    base = TOP + PLOT_H
    parts.append(f'<line x1="{LEFT}" y1="{base}" x2="{LEFT + PLOT_W}" y2="{base}" stroke="#888"/>')
    for year in YEARS:
        x = x_pos(year)
        label = "2020*" if year == 2020 else str(year)
        parts.append(f'<text x="{x:.1f}" y="{base + 22}" {font} font-size="13" fill="#555" '
                     f'text-anchor="middle">{label}</text>')

    # Axis titles
    parts.append(f'<text x="{LEFT + PLOT_W / 2:.1f}" y="{base + 46}" {font} font-size="13" '
                 f'fill="#333" text-anchor="middle">Year</text>')
    parts.append(f'<text transform="translate(22 {TOP + PLOT_H / 2:.1f}) rotate(-90)" {font} '
                 f'font-size="13" fill="#333" text-anchor="middle">'
                 f'Renter households cost burdened (%)</text>')

    # Lines: break the line at 2020, where there is no data
    for geo, label, color, dash, text_color in SERIES:
        values = data[geo]
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        segment = []
        segments = []
        for year in YEARS:
            if year in values:
                segment.append((x_pos(year), y_pos(values[year])))
            elif segment:
                segments.append(segment)
                segment = []
        if segment:
            segments.append(segment)
        # Dotted connector across the 2020 gap so the trend still reads
        for a, b in zip(segments, segments[1:]):
            (x1, y1), (x2, y2) = a[-1], b[0]
            parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                         f'stroke="{color}" stroke-width="1.5" stroke-dasharray="2 4" opacity="0.7"/>')
        for seg in segments:
            if len(seg) > 1:
                pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in seg)
                parts.append(f'<polyline points="{pts}" fill="none" stroke="{color}" '
                             f'stroke-width="3"{dash_attr}/>')
        is_city = geo.startswith("Providence city")
        for year, pct in sorted(values.items()):
            # The latest city value is the headline problem: one seal-red marker, nothing else red
            hot = is_city and year == max(values)
            fill, r, ring = (RED, 6, ' stroke="#ffffff" stroke-width="2"') if hot else (color, 4.5, "")
            parts.append(f'<circle cx="{x_pos(year):.1f}" cy="{y_pos(pct):.1f}" r="{r}" '
                         f'fill="{fill}"{ring}><title>{esc(label)}, {year}: {pct:.1f}%</title></circle>')

        # Direct label at the end of each line
        last_year = max(values)
        last = values[last_year]
        # City label sits above its line, metro label below; long names wrap to two lines
        offset = -24 if geo.startswith("Providence city") else 16
        lx, ly = x_pos(last_year) + 10, y_pos(last) + offset
        if " metro" in label:
            line1, line2 = label.split(" metro", 1)
            line2 = "metro" + line2
        else:
            line1, line2 = label, ""
        line2 = f"{line2}: {last:.1f}%" if line2 else f"{last:.1f}%"
        parts.append(f'<text x="{lx:.1f}" y="{ly:.1f}" {font} font-size="13" font-weight="bold" '
                     f'fill="{text_color}">{esc(line1)}<tspan x="{lx:.1f}" dy="16"'
                     f'{f' fill="{RED_TEXT}"' if geo.startswith("Providence city") else ""}>{esc(line2)}</tspan></text>')

    # Footnote with source and date
    parts.append(f'<text x="{LEFT}" y="{H - 24}" {font} font-size="11.5" fill="#666">'
                 f'Source: U.S. Census Bureau, American Community Survey 1-year estimates, table B25070 '
                 f'(retrieved October 14, 2026).</text>')
    parts.append(f'<text x="{LEFT}" y="{H - 8}" {font} font-size="11.5" fill="#666">'
                 f'*No 1-year ACS release for 2020. Excludes households whose rent share could not be computed.</text>')
    parts.append("</svg>")

    os.makedirs(os.path.dirname(OUT_FILE), exist_ok=True)
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(parts) + "\n")
    print(f"Wrote {OUT_FILE}")


if __name__ == "__main__":
    main()
