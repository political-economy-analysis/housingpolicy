"""Draw a small static preview of the public land map for the homepage card.

Neighborhood outlines come from docs/data/neighborhoods.js and the vacant
properties from docs/data/property_layers.js, so the preview shows the same
data as the full map. Writes docs/img/map-preview.svg.

Usage: python3 make_map_preview.py
"""
import json
import math
from pathlib import Path

DOCS = Path(__file__).parent / "docs"
W, H, PAD = 480, 300, 14


def load_js_object(path):
    text = path.read_text()
    return json.loads(text[text.index("{"):text.rindex("}") + 1])


hoods = load_js_object(DOCS / "data" / "neighborhoods.js")
layers = load_js_object(DOCS / "data" / "property_layers.js")


def rings(geom):
    if geom["type"] == "Polygon":
        return [geom["coordinates"][0]]
    return [poly[0] for poly in geom["coordinates"]]


all_pts = [pt for f in hoods["features"] for r in rings(f["geometry"]) for pt in r]
lon0, lon1 = min(p[0] for p in all_pts), max(p[0] for p in all_pts)
lat0, lat1 = min(p[1] for p in all_pts), max(p[1] for p in all_pts)
kx = math.cos(math.radians((lat0 + lat1) / 2))  # shrink longitude to keep shapes true
scale = min((W - 2 * PAD) / ((lon1 - lon0) * kx), (H - 2 * PAD) / (lat1 - lat0))
ox = (W - (lon1 - lon0) * kx * scale) / 2
oy = (H - (lat1 - lat0) * scale) / 2


def xy(lon, lat):
    return ox + (lon - lon0) * kx * scale, oy + (lat1 - lat) * scale


paths = []
for f in hoods["features"]:
    for r in rings(f["geometry"]):
        d = "M" + "L".join("%.1f,%.1f" % xy(*p[:2]) for p in r) + "Z"
        paths.append(d)

dots = []
for v in layers["vacant"]:
    if v.get("lat") and v.get("lon"):
        x, y = xy(v["lon"], v["lat"])
        if 0 <= x <= W and 0 <= y <= H:
            dots.append('<circle cx="%.1f" cy="%.1f" r="2"/>' % (x, y))

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Outline of Providence's 25 neighborhoods with a dot for each of the city's {len(layers['vacant'])} vacant properties">
<rect width="{W}" height="{H}" fill="#fff"/>
<path d="{''.join(paths)}" fill="#F2F5FD" stroke="#7493EA" stroke-width="1" stroke-linejoin="round"/>
<g fill="#84161A" fill-opacity=".7">{''.join(dots)}</g>
</svg>
"""
(DOCS / "img" / "map-preview.svg").write_text(svg)
print(f"Wrote docs/img/map-preview.svg: {len(paths)} outlines, {len(dots)} vacant properties")
