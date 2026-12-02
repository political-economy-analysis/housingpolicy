"""Find parcels owned by the City of Providence and related public bodies.

Reads the 2026 property tax roll, identifies publicly owned parcels by owner
name (and, for blank owner names, by a mailing address at City Hall), places
each parcel in its neighborhood, and writes:

    public_parcels_2026.csv   one row per publicly owned parcel

"Land only" means the roll records a building value of $0. That includes
parks, playgrounds and slivers, so it is not the same as buildable land.

It also prints summary tables by owner and by neighborhood.

Standard library only. Run from the repo root (needs the same two inputs as
make_neighborhood_map.py):
    python3 find_public_parcels.py

Owner groups:
    City of Providence           "CITY OF PROVIDENCE", "CITY PROVIDENCE", the
                                 Board of Park Commissioners, joint city
                                 holdings, and blank owner names that mail to
                                 City Hall (25 Dorrance St)
    Not matched on purpose       I-195 Redevelopment District (state), private
                                 companies with "Redevelopment" in the name, and
                                 the RI Public Buildings Authority (state)
    Public Buildings Authority   Providence Public Buildings Authority (city
                                 financing body; mostly schools)
    Redevelopment Agency         Providence Redevelopment Agency (PRA)
    Housing Authority            Providence Housing Authority (a separate public
                                 body, not a city department; mails to 100 Broad St)
    Water Board                  Providence Water Board

Owner names are typed by hand in the roll, so check new spellings with the
"unmatched owners" printout before relying on the counts.
"""

import collections
import csv
import json
import re

from make_neighborhood_map import (
    BOUNDARIES, ROLL, SNAP_METERS, bbox, in_feature, meters_to_boundary,
    parse_point, polygons_of,
)

OUT_CSV = "public_parcels_2026.csv"

GROUPS = [
    ("Housing Authority", re.compile(r"HOUSING AUTHORITY")),  # before City: "CITY OF PROVIDENCE/HOUSING AUTHORITY"
    ("Public Buildings Authority", re.compile(r"PROVIDENCE PUBLIC (BLDG|BUILDINGS) AUTHORITY")),
    ("Redevelopment Agency", re.compile(r"PROVIDENCE REDEVELOPMENT AGENCY")),
    ("Water Board", re.compile(r"PROVIDENCE WATER (BOARD|SUPPLY)")),
    ("City of Providence", re.compile(r"^(THE )?CITY (OF )?PROVIDENCE\b|BOARD OF PARK COMMISSIONERS")),
]

# Simplified use categories from the tax roll's CLASS code
USE = {
    "13": "Vacant land (residential)",
    "14": "Vacant land (commercial/industrial)",
    "1": "Housing", "2": "Housing", "23": "Housing", "03-610": "Housing", "03-11+": "Housing",
    "04-05U": "Housing", "04-610": "Housing", "04-11+": "Housing",
    "79": "School",
    "78": "Municipal (exempt)",
}


def owner_name(row):
    return " ".join(row["OWNER"].upper().split())


def mailing(row):
    return " | ".join(row[f"MAILING_{i}"] for i in range(2, 7) if row.get(f"MAILING_{i}")).upper()


def owner_group(row):
    name = owner_name(row)
    for group, pattern in GROUPS:
        if pattern.search(name):
            return group
    m = mailing(row)
    mails_to_city_hall = "CITY HALL" in m or ("25" in m and "DORRANCE" in m)
    if not name and mails_to_city_hall:
        return "City of Providence"
    return None


def main():
    with open(BOUNDARIES, encoding="utf-8") as f:
        hoods = []
        for feat in json.load(f)["features"]:
            polys = polygons_of(feat["geometry"])
            hoods.append({"name": feat["properties"]["LNAME"], "polys": polys, "bbox": bbox(polys)})

    def neighborhood(pt):
        if pt is None:
            return ""
        x, y = pt
        for h in hoods:
            x0, y0, x1, y1 = h["bbox"]
            if x0 <= x <= x1 and y0 <= y <= y1 and in_feature(x, y, h["polys"]):
                return h["name"]
        dist, name = min((meters_to_boundary(x, y, h["polys"]), h["name"]) for h in hoods)
        return name if dist <= SNAP_METERS else ""

    out = []
    near_miss = collections.Counter()
    with open(ROLL, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            group = owner_group(row)
            name = owner_name(row)
            if group is None:
                if re.search(r"PROVIDENCE|PROV\b|REDEVELOP", name) and re.search(r"CITY|AUTH|AGENCY|BOARD|DEPT|COMMISSION|DISTRICT|REDEVELOP", name):
                    near_miss[name] += 1
                continue
            pt = parse_point(row["Property Location"])
            bldg = int(float(row["BLDG_VALUE"] or 0))
            out.append({
                "owner_group": group,
                "owner_name": name,
                "address": row["FORMATED_ADDRESS"],
                "plat_lot": row["TAX_MAP"],
                "map_par_id": row["TAX_MAP"].replace("-", ""),  # join key for the city GIS parcel layer
                "tax_class": row["CLASS DESCRIP"],
                "use": USE.get(row["CLASS"].strip(), "Other building or land"),
                "land_only": bldg == 0 and row["CLASS"].strip() != "23",
                "land_value": int(float(row["LAND_VALUE"] or 0)),
                "building_value": bldg,
                "assessed_value": int(float(row["TOTAL_ASSMT"] or 0)),
                "neighborhood": neighborhood(pt),
                "lon": pt[0] if pt else "",
                "lat": pt[1] if pt else "",
            })

    out.sort(key=lambda r: (r["owner_group"], r["neighborhood"], r["address"]))
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)

    # Summary 1: owner group x use
    uses = ["Housing", "Vacant land (residential)", "Vacant land (commercial/industrial)", "School", "Municipal (exempt)", "Other building or land"]
    print(f"Wrote {OUT_CSV}: {len(out)} publicly owned parcels\n")
    print(f'{"Owner":28}' + "".join(f"{u[:14]:>16}" for u in uses) + f'{"Total":>8}{"Land only":>11}{"Assessed $M":>13}')
    for group, _ in GROUPS:
        rows = [r for r in out if r["owner_group"] == group]
        if not rows:
            continue
        counts = collections.Counter(r["use"] for r in rows)
        value = sum(r["assessed_value"] for r in rows) / 1e6
        lo = sum(1 for r in rows if r["land_only"])
        print(f"{group:28}" + "".join(f"{counts[u]:>16}" for u in uses) + f"{len(rows):>8}{lo:>11}{value:>13.1f}")

    # Summary 2: land-only parcels held by the City and PRA, by neighborhood
    vac = [r for r in out if r["land_only"] and r["owner_group"] in ("City of Providence", "Redevelopment Agency")]
    print(f"\nLand-only parcels (no building value) owned by the City or PRA: {len(vac)}")
    for hood, n in collections.Counter(r["neighborhood"] or "(no location)" for r in vac).most_common():
        print(f"  {hood:26}{n:>4}")

    if near_miss:
        print("\nUnmatched owners that look public (check these):")
        for name, n in near_miss.most_common():
            print(f"  {n:>4}  {name}")


if __name__ == "__main__":
    main()
