import json
import subprocess
from pathlib import Path

import shapely as sh
from shapely.geometry import shape

WEB = Path("site/live")


def test_coverage_and_weather_normals():
    normals = json.loads((WEB / "monthly.json").read_text())
    for iso, n in [("MYS", 16), ("BGD", 8)]:
        data = json.loads((WEB / f"{iso}.geojson").read_text())
        assert "odbl" in data["license"]
        geos = [shape(f["geometry"]) for f in data["features"]]
        assert len(geos) == n and sh.coverage_is_valid(geos)
        for f, g in zip(data["features"], geos, strict=True):
            a = f["properties"]
            assert g.contains(sh.Point(a["point"]))
            assert len(normals[a["id"]]["months"]) == 12
            assert set(a) == {"point", "id", "sourceID", "name"}


def test_node_privacy_and_climate():
    subprocess.run(["node", "--test", "tests/map.test.mjs"], check=True)
