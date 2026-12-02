"""Build the data for the public property map (docs/property-map.html).

Inputs (repo root; see README steps 8 and 9):
    public_parcels_2026.csv         publicly owned parcels, owners and values from the
                                    2026 tax roll (find_public_parcels.py)
    public_parcel_shapes.geojson    their outlines from City GIS (fetch_parcel_shapes.py);
                                    parcels without an outline are drawn as a dot
    2026_Property_Tax_Roll.csv      used to re-locate mis-geocoded PRA sites
    pra_properties.geojson          Providence Redevelopment Agency sites, City GIS
    vacant_properties.geojson       vacant buildings, City GIS
    providence_neighborhoods.geojson

Output:
    docs/data/property_layers.js    const PROPERTY = {...}

Owner names of the vacant buildings (mostly private owners) are left out of the
output on purpose; the map shows the property, not who owns it.

Standard library only. Run from the repo root:
    python3 make_property_map.py
"""

import collections
import csv
import json
import os
import re

from make_neighborhood_map import (
    BOUNDARIES, ROLL, SNAP_METERS, bbox, in_feature, meters_to_boundary, parse_point, polygons_of,
    round_coords,
)

OUT_JS = os.path.join("docs", "data", "property_layers.js")


GROUP_KEY = {
    "Housing Authority": "pha",
    "Public Buildings Authority": "pba",
    "Redevelopment Agency": "pra",
    "Water Board": "city",
    "City of Providence": "city",
}


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def centroid(geom):
    ring = polygons_of(geom)[0][0]
    xs, ys = [p[0] for p in ring], [p[1] for p in ring]
    return sum(xs) / len(xs), sum(ys) / len(ys)


def norm_addr(a):
    a = (a or "").upper().replace("STREET", "ST").replace("AVENUE", "AVE")
    return re.sub(r"\s+", " ", a).strip()


def pra_status(s):
    s = (s or "").upper()
    if s.startswith("VACANT"):
        return "opportunity"
    if s.startswith("IN DEVELOPMENT"):
        return "development"
    return "occupied"


def main():
    with open(BOUNDARIES, encoding="utf-8") as f:
        hoods = [{"name": ft["properties"]["LNAME"], "polys": polygons_of(ft["geometry"])}
                 for ft in json.load(f)["features"]]
    for h in hoods:
        h["bbox"] = bbox(h["polys"])

    def hood_of(x, y):
        for h in hoods:
            x0, y0, x1, y1 = h["bbox"]
            if x0 <= x <= x1 and y0 <= y <= y1 and in_feature(x, y, h["polys"]):
                return h["name"]
        dist, name = min((meters_to_boundary(x, y, h["polys"]), h["name"]) for h in hoods)
        return name if dist <= SNAP_METERS else ""

    stats = collections.defaultdict(lambda: {"public_vacant_lots": 0, "vacant_buildings": 0})

    # Publicly owned parcels: owner and values from the 2026 tax roll,
    # outline from City GIS where available.
    shapes = {}
    with open("public_parcel_shapes.geojson", encoding="utf-8") as f:
        for ft in json.load(f)["features"]:
            if ft["geometry"]:
                shapes.setdefault(ft["properties"]["MAP_PAR_ID"], ft)
    parcels = []
    no_shape = 0
    with open("public_parcels_2026.csv", newline="", encoding="utf-8") as f:
        for p in csv.DictReader(f):
            group = GROUP_KEY[p["owner_group"]]
            land_only = p["land_only"] == "True"
            cat = {"city": "city_land" if land_only else "city_bldg"}.get(group, group)
            shape = shapes.get(p["map_par_id"])
            if shape:
                geom = {"type": shape["geometry"]["type"], "coordinates": round_coords(shape["geometry"]["coordinates"])}
                x, y = centroid(shape["geometry"])
                sf = num(shape["properties"]["AreaSF"])
                zoning = shape["properties"]["ZONING"]
            elif p["lon"]:
                x, y = float(p["lon"]), float(p["lat"])
                geom = {"type": "Point", "coordinates": [round(x, 6), round(y, 6)]}
                sf, zoning = None, None
                no_shape += 1
            else:
                continue
            hood = p["neighborhood"] or hood_of(x, y)
            if land_only and group in ("city", "pra"):
                stats[hood]["public_vacant_lots"] += 1
            parcels.append({"type": "Feature", "geometry": geom, "properties": {
                "cat": cat, "owner": p["owner_name"].title(), "addr": p["address"] or "(no street address)",
                "use": p["tax_class"], "sf": sf, "zoning": zoning,
                "land": num(p["land_value"]), "bldg": num(p["building_value"]), "total": num(p["assessed_value"]),
                "landOnly": land_only, "hood": hood, "pin": p["plat_lot"]}})

    # Redevelopment Agency sites. A few are geocoded outside the city in the
    # city's layer; those are moved to the tax roll location for the same address.
    roll_points = {}
    with open(ROLL, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            pt = parse_point(r["Property Location"])
            if pt:
                roll_points.setdefault(norm_addr(r["FORMATED_ADDRESS"]), pt)
    moved = []
    pra = []
    with open("pra_properties.geojson", encoding="utf-8") as f:
        for ft in json.load(f)["features"]:
            p = ft["properties"]
            x, y = ft["geometry"]["coordinates"][:2]
            fixed = False
            if not hood_of(x, y) and norm_addr(p["ADDRESS"]) in roll_points:
                x, y = roll_points[norm_addr(p["ADDRESS"])]
                fixed = True
                moved.append(p["ADDRESS"])
            pra.append({"lat": round(y, 6), "lon": round(x, 6), "status": pra_status(p["STATUS"]),
                        "moved": fixed,
                        "statusRaw": p["STATUS"], "addr": p["ADDRESS"], "zoning": p["ZONING_per_GIS_MAP"],
                        "sf": num(p["SQ_FOOTAGE"]), "notes": p["Notes"], "plat": p["PLAT_LOT"],
                        "hood": hood_of(x, y)})

    # Vacant buildings (owner names deliberately dropped)
    vacant = []
    with open("vacant_properties.geojson", encoding="utf-8") as f:
        for ft in json.load(f)["features"]:
            p = ft["properties"]
            if not ft["geometry"]:
                continue
            x, y = ft["geometry"]["coordinates"][:2]
            hood = hood_of(x, y)
            stats[hood]["vacant_buildings"] += 1
            yb = num(p["YearBuilt"])
            vacant.append({"lat": round(y, 6), "lon": round(x, 6), "addr": p["IN_Address"],
                           "use": p["MuniUseCodeDesc"], "units": num(p["NumUnits"]),
                           "year": int(yb) if yb else None, "zone": p["District_1"],
                           "total": num(p["AssessedValueTotal"]), "hood": hood})

    stats.pop("", None)
    data = {
        "parcels": {"type": "FeatureCollection", "features": parcels},
        "pra": pra,
        "vacant": vacant,
        "hoodStats": dict(stats),
        "sources": {
            "parcels": "City of Providence 2026 Property Tax Roll (fiscal year 2026, published Oct 20, 2026); parcel outlines from City GIS Parcels_with_CAMA",
            "pra": "City of Providence GIS, PRA_Properties (layer updated Feb 2024)",
            "vacant": "City of Providence GIS, Vacant_Properties_Layer (layer updated Aug 2023)",
            "retrieved": "December 2, 2026",
        },
    }
    os.makedirs(os.path.dirname(OUT_JS), exist_ok=True)
    with open(OUT_JS, "w", encoding="utf-8") as f:
        f.write("// Generated by make_property_map.py. Do not edit by hand.\n")
        f.write("const PROPERTY = ")
        json.dump(data, f, separators=(",", ":"))
        f.write(";\n")

    counts = collections.Counter(p["properties"]["cat"] for p in parcels)
    print("Parcels:", dict(counts), f"({no_shape} drawn as dots: no outline found)")
    print("PRA sites:", dict(collections.Counter(p["status"] for p in pra)))
    print("PRA sites moved to tax roll location:", moved)
    print("Vacant buildings:", len(vacant))
    print(f"Wrote {OUT_JS} ({os.path.getsize(OUT_JS) // 1024} KB)")


if __name__ == "__main__":
    main()
