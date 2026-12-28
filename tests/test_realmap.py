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


def test_public_isolation_and_weekly_shutdown():
    code = "\n".join(
        (WEB / name).read_text() for name in ("index.html", "core.mjs", "map.mjs", "offline.js")
    )
    for token in (
        "latest.json",
        "contract.mjs",
        "SYNTHETIC_ONLY",
        "Juniper Bay",
        "localStorage",
        "sessionStorage",
        "sendBeacon",
        "watchPosition",
        "google-analytics",
        "gtag(",
    ):
        assert token not in code
    assert code.count("getCurrentPosition(") == 1
    assert "No verified dengue forecast yet - awaiting official data" in code
    assert "https://api.open-meteo.com" in code
    assert "DEMO - SYNTHETIC DATA" in Path("site/demo/index.html").read_text()
    for w in Path(".github/workflows").glob("*.y*ml"):
        assert "schedule:" not in w.read_text()


def test_translation_keys():
    subprocess.run(
        [
            "node",
            "--input-type=module",
            "-e",
            """
    import {languages} from './site/live/words.mjs';
    import fs from 'node:fs';
    const doc=fs.readFileSync('site/live/index.html','utf8');
    for(const l of ['bn','ms']){
      for(const [,key] of doc.matchAll(/data-i="([^"]*)"/g)){
        if(!languages[l][key])throw Error(key)
      }
    }
    """,
        ],
        check=True,
    )


def test_demo_link_is_inside_published_project():
    import re
    from urllib.parse import urljoin

    root = "https://abu-hossain-cs.github.io/denguecast-asia/"
    link = re.search(r'href="([^"]*demo/)"', (WEB / "index.html").read_text())
    assert link and urljoin(root, link[1]) == root + "demo/"
