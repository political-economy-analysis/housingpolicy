"""Pull ACS 1-year income and rent measures for Providence city, 2010-2025, and adjust for inflation.

Usage: CENSUS_API_KEY=... python3 fetch_acs_income.py

Writes acs_income_rent_providence.csv, one row per year (no 2020 1-year release):
  median household income: all households, owners and renters (B25119)
  household income quintile upper limits and the top-5% lower limit (B19080)
  median gross rent (B25064) and median gross rent as a share of renter income (B25071)
  each dollar figure also in 2025 dollars, using the BLS CPI-U, U.S. city average,
  all items (series CUUR0000SA0), annual average of monthly values (2025 averages
  11 months: BLS published no October 2025 index).
No key is needed for the BLS step.
"""
import csv, json, os, urllib.request

KEY = os.environ["CENSUS_API_KEY"]
YEARS = [y for y in range(2010, 2026) if y != 2020]
GEO = "for=place:59000&in=state:44"
VARS = {
    "B25119_001E": "median_income_all",
    "B25119_002E": "median_income_owners",
    "B25119_003E": "median_income_renters",
    "B19080_001E": "q1_upper_limit",
    "B19080_002E": "q2_upper_limit",
    "B19080_003E": "q3_upper_limit",
    "B19080_004E": "q4_upper_limit",
    "B19080_005E": "top5pct_lower_limit",
    "B25064_001E": "median_gross_rent",
    "B25071_001E": "median_rent_pct_income",
}
MOES = {"B25119_003M": "moe_median_income_renters", "B25064_001M": "moe_median_gross_rent"}
DOLLARS = [v for v in VARS.values() if v != "median_rent_pct_income"]


def cpi_annual(first, last):
    """Annual-average CPI-U from the BLS public API (v1 allows 10 years per request)."""
    out = {}
    for start in range(first, last + 1, 10):
        end = min(start + 9, last)
        req = urllib.request.Request(
            "https://api.bls.gov/publicAPI/v1/timeseries/data/",
            data=json.dumps({"seriesid": ["CUUR0000SA0"], "startyear": str(start), "endyear": str(end)}).encode(),
            headers={"Content-type": "application/json"})
        d = json.load(urllib.request.urlopen(req, timeout=30))
        months = {}
        for p in d["Results"]["series"][0]["data"]:
            # BLS shows "-" for a month it did not publish (October 2025, during the shutdown)
            if p["period"].startswith("M") and p["period"] != "M13" and p["value"] not in ("-", ""):
                months.setdefault(int(p["year"]), []).append(float(p["value"]))
        for y, vals in months.items():
            if len(vals) >= 11:
                if len(vals) < 12:
                    print(f"CPI {y}: average of the {len(vals)} months published")
                out[y] = sum(vals) / len(vals)
    return out


cpi = cpi_annual(min(YEARS), max(YEARS))
base = cpi[max(YEARS)]
rows = []
for y in YEARS:
    get = ",".join(["NAME"] + list(VARS) + list(MOES))
    url = f"https://api.census.gov/data/{y}/acs/acs1?get={get}&{GEO}&key={KEY}"
    d = json.load(urllib.request.urlopen(url, timeout=30))
    r = dict(zip(d[0], d[1]))
    row = {"year": y, "cpi_u": round(cpi[y], 3)}
    for code, name in {**VARS, **MOES}.items():
        v = r.get(code)
        row[name] = float(v) if v not in (None, "") and float(v) > -1 else ""
    for name in DOLLARS:
        row[f"{name}_2025usd"] = round(row[name] * base / cpi[y]) if row[name] != "" else ""
    rows.append(row)
    print(y, row["median_income_renters"], row["median_gross_rent"], row["median_rent_pct_income"])

with open("acs_income_rent_providence.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print("Wrote acs_income_rent_providence.csv")
