"""Download parcel outlines for the publicly owned parcels.

Reads public_parcels_2026.csv (from find_public_parcels.py) and asks the City
of Providence GIS parcel layer (Parcels_with_CAMA) for the outline of each
parcel. The join key is the tax roll's TAX_MAP with the dashes removed, which
equals the GIS layer's MAP_PAR_ID (e.g. 090-0149-0000 -> 09001490000).

Output:
    public_parcel_shapes.geojson   outline, lot size and zoning for each parcel found

Standard library only; needs internet access, no API key. Run from the repo root:
    python3 fetch_parcel_shapes.py
"""

import csv
import json
import urllib.parse
import urllib.request

LAYER = ("https://services6.arcgis.com/wv9mHoqblhTsnqdG/arcgis/rest/services/"
         "Parcels_with_CAMA/FeatureServer/0/query")
IN_CSV = "public_parcels_2026.csv"
OUT = "public_parcel_shapes.geojson"
BATCH = 100


def query(ids):
    where = "MAP_PAR_ID IN (" + ",".join(f"'{i}'" for i in ids) + ")"
    body = urllib.parse.urlencode({
        "where": where,
        "outFields": "MAP_PAR_ID,AreaSF,ZONING,MuniUseCodeDesc",
        "returnGeometry": "true",
        "outSR": "4326",
        "f": "geojson",
    }).encode()
    req = urllib.request.Request(LAYER, data=body, headers={"User-Agent": "housingpolicy-course-project"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)["features"]


def main():
    with open(IN_CSV, newline="", encoding="utf-8") as f:
        ids = sorted({r["map_par_id"] for r in csv.DictReader(f) if r["map_par_id"]})
    features = []
    for i in range(0, len(ids), BATCH):
        features += query(ids[i:i + BATCH])
    found = {ft["properties"]["MAP_PAR_ID"] for ft in features}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"type": "FeatureCollection", "features": features}, f)
    print(f"Requested {len(ids)} parcels; got outlines for {len(found)} ({len(ids) - len(found)} missing).")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
