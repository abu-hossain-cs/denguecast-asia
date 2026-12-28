"""Build the public map only from pinned geography and retrospective monthly weather."""

import csv
import hashlib
import json
import sys
from pathlib import Path

import pandas as pd
import shapely as sh
from shapely.geometry import shape

GEO = Path("data/geography")
LAND = "e874b27a51d146452be360cafb3cc50c86001074a67d534113e6534682f9826b"
ODBL = "https://opendatacommons.org/licenses/odbl/1-0/"
SOURCE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_land.geojson"


def build(cache, out):
    with (GEO / "sources.csv").open() as f:
        inventory = {r["asset"]: r for r in csv.DictReader(f)}

    def features(name):
        body = (cache / name).read_bytes()
        expected = LAND if name == "land2.geojson" else inventory[name]["sha256"]
        if hashlib.sha256(body).hexdigest() != expected:
            raise ValueError("Unrecognised map asset")
        return json.loads(body)["features"]

    def save(name, obj):
        (out / name).write_text(
            json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n"
        )

    out.mkdir(exist_ok=True, parents=True)
    extent = sh.box(70, -12, 133, 39)
    land = [
        g.intersection(extent)
        for f in features("land2.geojson")
        if (g := shape(f["geometry"])).intersects(extent)
    ]
    geometry = sh.union_all(land).simplify(0.018)
    save("land.geojson", json.loads(sh.to_geojson(sh.set_precision(geometry, 0.001))))
    normals = {}
    for code, count, first in [("MYS", 16, 2014), ("BGD", 8, 2020)]:
        areas = features(code + ".geojson")
        if len(areas) != count:
            raise ValueError("Unexpected area count")
        geoms = [shape(f["geometry"]) for f in areas]
        if not sh.coverage_is_valid(geoms):
            raise ValueError("Broken source coverage")
        simple = sh.coverage_simplify(geoms, tolerance=0.0025)
        simple = sh.set_precision(simple, 0.00001)
        if not sh.coverage_is_valid(simple) or not sh.is_valid(simple).all():
            raise ValueError("Simplification changed topology")
        df = pd.read_parquet(GEO / (code + "_climate.parquet"))
        df = df[df.unit == "month"]
        result = []
        for f, g, original in zip(areas, simple, geoms, strict=True):
            props = f["properties"]
            name, idx, iso = (props[x] for x in ("shapeName", "shapeID", "shapeISO"))
            # Use centre of the largest inscribed circle, independent of any visitor.
            point = sh.maximum_inscribed_circle(g, tolerance=0.001).coords[0]
            point = [round(x, 4) for x in point]
            if not all(poly.contains(sh.Point(point)) for poly in (g, original)):
                raise ValueError("Point outside area")
            result.append(
                dict(
                    type="Feature",
                    properties=dict(id=iso, name=name, point=point, sourceID=idx),
                    geometry=json.loads(sh.to_geojson(g)),
                )
            )
            monthly = df[df.shape_id == idx].sort_values("end")
            expected = [(y, m) for y in range(first, 2026) for m in range(1, 13)]
            if [(d.year, d.month) for d in monthly.end] != expected:
                raise ValueError("Incomplete baseline")
            cols = ["tmean_c", "precipitation_mm", "rh_pct"]
            normals[iso] = dict(
                first=first,
                last=2025,
                months=monthly.groupby(monthly.end.map(lambda x: x.month))[cols]
                .mean()
                .round(3)
                .values.tolist(),
            )
        save(
            code + ".geojson",
            dict(
                type="FeatureCollection",
                license=ODBL,
                attribution=(
                    "© OpenStreetMap contributors via Wambacher, geoBoundaries"
                    if code == "MYS"
                    else "geoBoundaries and Wikimedia Commons, CC0 source"
                ),
                source=inventory[code + ".geojson"]["url"],
                features=result,
            ),
        )
    save("monthly.json", normals)


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path("site/live"))
