"""Draw the rent affordability gap figure for the project website.

Reads hfb2026_providence.csv (figures transcribed from HousingWorks RI's 2026
Housing Fact Book, Providence page, p. 64) and writes
docs/figures/affordability_gap.svg: the average two-bedroom rent next to what
households at three income levels can pay at 30 percent of income.

Standard library only. Run from the repo root:
    python3 make_affordability_figure.py
"""

import csv
import os

IN_FILE = "hfb2026_providence.csv"
OUT_FILE = os.path.join("docs", "figures", "affordability_gap.svg")

NAVY, CORAL, SKY, INK, MUTED = "#3655AB", "#CB9A18", "#DDE4FA", "#1E2A39", "#5B6474"  # Task Force report palette
RED, RED_TEXT = "#A51E23", "#84161A"  # City Council seal red: lighter step for marks, seal red for text
FONT = 'font-family="Open Sans, Helvetica, Arial, sans-serif"'


def main():
    with open(IN_FILE, newline="", encoding="utf-8") as f:
        v = {r["metric"]: float(r["value"]) for r in csv.DictReader(f)}

    rent = v["avg_2br_rent_2025"]
    bars = [
        ("Average 2-bedroom rent, 2025", rent, RED, True),
        ("Average private-sector wage", v["affordable_payment_private_sector_wage"], NAVY, False),
        ("Median renter household income", v["affordable_payment_median_renter_income"], NAVY, False),
        ("One full-time minimum-wage job", v["affordable_payment_minimum_wage"], NAVY, False),
    ]

    W, H = 760, 430
    LEFT, RIGHT, TOP = 250, 90, 104
    BAR_H, GAP = 38, 22
    plot_w = W - LEFT - RIGHT
    xmax = 2500
    x = lambda val: LEFT + val / xmax * plot_w

    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" '
         f'aria-labelledby="ag-title ag-desc">',
         '<title id="ag-title">Average two-bedroom rent compared with what Providence households can afford</title>',
         f'<desc id="ag-desc">The average two-bedroom rent in Providence is ${rent:,.0f} a month. At 30 percent of income, '
         f'a household earning the average private-sector wage can pay ${bars[1][1]:,.0f}, the median renter household '
         f'${bars[2][1]:,.0f}, and one full-time minimum-wage worker ${bars[3][1]:,.0f}.</desc>',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         f'<text x="24" y="34" {FONT} font-size="19" font-weight="bold" fill="{NAVY}">'
         f'The average two-bedroom costs about twice what the median renter can afford</text>',
         f'<text x="24" y="58" {FONT} font-size="14" fill="{MUTED}">Providence, monthly. '
         f'Blue bars: the most a household can pay for rent and utilities at 30% of income</text>']

    # Gridlines and x-axis
    base = TOP + len(bars) * (BAR_H + GAP) - GAP + 10
    for val in range(0, xmax + 1, 500):
        gx = x(val)
        p.append(f'<line x1="{gx:.1f}" y1="{TOP - 10}" x2="{gx:.1f}" y2="{base}" stroke="#e6ebf0"/>')
        p.append(f'<text x="{gx:.1f}" y="{base + 18}" {FONT} font-size="12" fill="{MUTED}" '
                 f'text-anchor="middle">${val:,}</text>')
    p.append(f'<text x="{LEFT + plot_w / 2:.1f}" y="{base + 40}" {FONT} font-size="13" fill="#333" '
             f'text-anchor="middle">Dollars per month</text>')

    # Rent reference line through all bars
    rx = x(rent)
    p.append(f'<line x1="{rx:.1f}" y1="{TOP - 14}" x2="{rx:.1f}" y2="{base}" stroke="{RED}" '
             f'stroke-width="2" stroke-dasharray="5 4"/>')

    for i, (label, val, color, is_rent) in enumerate(bars):
        y = TOP + i * (BAR_H + GAP)
        p.append(f'<text x="{LEFT - 12}" y="{y + BAR_H / 2 + 5:.1f}" {FONT} font-size="13.5" '
                 f'font-weight="{700 if is_rent else 400}" fill="{INK}" text-anchor="end">{label}</text>')
        p.append(f'<rect x="{LEFT}" y="{y}" width="{x(val) - LEFT:.1f}" height="{BAR_H}" fill="{color}" rx="2"/>')
        p.append(f'<text x="{x(val) + 8:.1f}" y="{y + BAR_H / 2 + 5:.1f}" {FONT} font-size="14" '
                 f'font-weight="bold" fill="{RED_TEXT if is_rent else INK}">${val:,.0f}</text>')
        if not is_rent:
            short = rent - val
            gx0 = x(val) + 62
            if rx - gx0 > 70:
                p.append(f'<text x="{(gx0 + rx) / 2:.1f}" y="{y + BAR_H / 2 + 5:.1f}" {FONT} font-size="12" '
                         f'fill="{MUTED}" text-anchor="middle">${short:,.0f} short</text>')

    p.append(f'<text x="24" y="{H - 30}" {FONT} font-size="11.5" fill="#666">'
             f'Source: HousingWorks RI, 2026 Housing Fact Book, p. 64. Rent: RIHousing 2025 Rent Survey (CoStar), '
             f'including utilities.</text>')
    p.append(f'<text x="24" y="{H - 13}" {FONT} font-size="11.5" fill="#666">'
             f'Wage and renter income are for Providence County; minimum wage is $15.00/hour, 37.5 hours a week.</text>')
    p.append("</svg>")

    os.makedirs(os.path.dirname(OUT_FILE), exist_ok=True)
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(p) + "\n")
    print(f"Wrote {OUT_FILE}")


if __name__ == "__main__":
    main()
