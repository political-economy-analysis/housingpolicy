"""Neighborhood housing statistics for the project website map.

Places every parcel in the 2026 Providence property tax roll inside one of the
city's 25 neighborhoods (point-in-polygon on the parcel's location), then
computes housing statistics for each neighborhood.

Inputs (both in the repo root):
    2026_Property_Tax_Roll.csv        Providence Open Data, dataset p9dd-mw2m
                                      (fiscal year 2026; published October 20, 2026)
    providence_neighborhoods.geojson  City of Providence GIS neighborhood layer

Outputs:
    providence_neighborhood_stats_2026.csv   one row per neighborhood
    docs/data/neighborhoods.js               boundaries + statistics for the web map

Standard library only. Run from the repo root:
    python3 make_neighborhood_map.py

Definitions:
    Classes are matched on the CLASS code, which is stable across years (the
    class descriptions were reworded between the 2025 and 2026 rolls).
    Residential parcel   Class 1 Single Family, 2 2-5 Family or 23 Residential Condo.
    Not owner-occupied   Levy code NO01 or NOO2-5, i.e. the parcel does not get
                         the owner-occupied tax rate. This is a proxy for rental
                         property, not a count of rented units.
    Apartment building   Class 03-610, 03-11+, 04-610 or 04-11+ (6 or more units).
    Assessed values are the city's TOTAL_ASSMT for fiscal year 2026.
    Edge parcels     The boundary file is simplified. Parcels up to SNAP_METERS
                     outside every boundary go to the nearest neighborhood;
                     parcels farther out (bad coordinates) are skipped.
"""

import csv
import json
import math
import os
import statistics

ROLL = "2026_Property_Tax_Roll.csv"
BOUNDARIES = "providence_neighborhoods.geojson"
OUT_CSV = "providence_neighborhood_stats_2026.csv"
OUT_JS = os.path.join("docs", "data", "neighborhoods.js")

SINGLE_FAMILY = "1"
TWO_TO_FIVE = "2"
CONDO = "23"
RESIDENTIAL = {SINGLE_FAMILY, TWO_TO_FIVE, CONDO}
APARTMENTS = {"03-610", "03-11+", "04-610", "04-11+"}
NOT_OWNER_OCCUPIED = {"NO01", "NOO2-5"}

# The boundary file is simplified, so some parcels on a neighborhood's outer edge
# fall just outside it. Parcels within this distance of a boundary go to the
# nearest neighborhood; parcels farther away (bad coordinates) are left out.
SNAP_METERS = 150


def point_in_ring(x, y, ring):
    """Ray casting: is (x, y) inside the closed ring [[x, y], ...]?"""
    inside = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i][0], ring[i][1]
        xj, yj = ring[j][0], ring[j][1]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def polygons_of(geometry):
    if geometry["type"] == "Polygon":
        return [geometry["coordinates"]]
    if geometry["type"] == "MultiPolygon":
        return geometry["coordinates"]
    raise ValueError(f"Unsupported geometry: {geometry['type']}")


def in_feature(x, y, polys):
    for rings in polys:
        if point_in_ring(x, y, rings[0]) and not any(point_in_ring(x, y, h) for h in rings[1:]):
            return True
    return False


def bbox(polys):
    xs = [p[0] for rings in polys for p in rings[0]]
    ys = [p[1] for rings in polys for p in rings[0]]
    return min(xs), min(ys), max(xs), max(ys)


def meters_to_boundary(x, y, polys):
    """Shortest distance in meters from (lon, lat) to any edge of the polygons."""
    k = math.cos(math.radians(y))  # shrink longitude to match latitude scale
    best = float("inf")
    for rings in polys:
        for ring in rings:
            for (ax, ay), (bx, by) in zip(ring, ring[1:]):
                px, ax2, bx2 = x * k, ax * k, bx * k
                dx, dy = bx2 - ax2, by - ay
                seg = dx * dx + dy * dy
                t = 0 if seg == 0 else max(0, min(1, ((px - ax2) * dx + (y - ay) * dy) / seg))
                best = min(best, math.hypot(px - ax2 - t * dx, y - ay - t * dy))
    return best * 111320


def parse_point(text):
    # "POINT (-71.43223 41.80401)"
    if not text.startswith("POINT"):
        return None
    lon, lat = text[text.index("(") + 1:text.index(")")].split()
    return float(lon), float(lat)


def round_coords(obj, places=5):
    if isinstance(obj, list):
        if obj and isinstance(obj[0], (int, float)):
            return [round(v, places) for v in obj]
        return [round_coords(o, places) for o in obj]
    return obj


def median_or_none(values):
    return round(statistics.median(values)) if values else None


def main():
    with open(BOUNDARIES, encoding="utf-8") as f:
        features = json.load(f)["features"]
    hoods = []
    for feat in features:
        polys = polygons_of(feat["geometry"])
        hoods.append({"name": feat["properties"]["LNAME"], "geometry": feat["geometry"],
                      "polys": polys, "bbox": bbox(polys)})

    acc = {h["name"]: {"sf": [], "res": [], "res_n": 0, "noo": 0, "two5": 0, "condo": 0, "apt": 0}
           for h in hoods}
    no_location = unmatched = snapped = 0

    with open(ROLL, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            kind = row["CLASS"].strip()
            if kind not in RESIDENTIAL and kind not in APARTMENTS:
                continue
            pt = parse_point(row["Property Location"])
            if pt is None:
                no_location += 1
                continue
            x, y = pt
            hood = None
            for h in hoods:
                x0, y0, x1, y1 = h["bbox"]
                if x0 <= x <= x1 and y0 <= y <= y1 and in_feature(x, y, h["polys"]):
                    hood = h["name"]
                    break
            if hood is None:
                dist, name = min((meters_to_boundary(x, y, h["polys"]), h["name"]) for h in hoods)
                if dist > SNAP_METERS:
                    unmatched += 1
                    continue
                hood = name
                snapped += 1
            a = acc[hood]
            if kind in APARTMENTS:
                a["apt"] += 1
                continue
            value = float(row["TOTAL_ASSMT"] or 0)
            a["res_n"] += 1
            if value > 0:
                a["res"].append(value)
            if kind == SINGLE_FAMILY and value > 0:
                a["sf"].append(value)
            if kind == TWO_TO_FIVE:
                a["two5"] += 1
            if kind == CONDO:
                a["condo"] += 1
            if row["LEVY_CODE_1"] in NOT_OWNER_OCCUPIED:
                a["noo"] += 1

    stats = []
    for h in hoods:
        a = acc[h["name"]]
        n = a["res_n"]
        stats.append({
            "neighborhood": h["name"],
            "residential_parcels": n,
            "single_family_parcels": len(a["sf"]),
            "two_to_five_family_parcels": a["two5"],
            "condo_parcels": a["condo"],
            "apartment_buildings_6plus": a["apt"],
            "median_value_single_family": median_or_none(a["sf"]),
            "median_value_residential": median_or_none(a["res"]),
            "pct_not_owner_occupied": round(100 * a["noo"] / n, 1) if n else None,
            "pct_two_to_five_family": round(100 * a["two5"] / n, 1) if n else None,
        })
    stats.sort(key=lambda s: s["neighborhood"])

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(stats[0]))
        w.writeheader()
        w.writerows(stats)

    by_name = {s["neighborhood"]: s for s in stats}
    collection = {"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": by_name[h["name"]],
         "geometry": {"type": h["geometry"]["type"],
                      "coordinates": round_coords(h["geometry"]["coordinates"])}}
        for h in hoods]}
    os.makedirs(os.path.dirname(OUT_JS), exist_ok=True)
    with open(OUT_JS, "w", encoding="utf-8") as f:
        f.write("// Generated by make_neighborhood_map.py from the 2026 Providence property tax roll.\n")
        f.write("const NEIGHBORHOODS = ")
        json.dump(collection, f, separators=(",", ":"))
        f.write(";\n")

    total = sum(s["residential_parcels"] + s["apartment_buildings_6plus"] for s in stats)
    print(f"Matched {total} residential parcels to {len(stats)} neighborhoods.")
    print(f"{snapped} of them lay within {SNAP_METERS} m outside a boundary and went to the nearest neighborhood.")
    print(f"Skipped {no_location} with no location and {unmatched} more than {SNAP_METERS} m outside the city.")
    print(f"Wrote {OUT_CSV} and {OUT_JS}")


if __name__ == "__main__":
    main()
