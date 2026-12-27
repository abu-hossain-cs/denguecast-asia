import json
from pathlib import Path

from denguecast.features.asof import REGIONS
from denguecast.models.experiment import TASKS, key

ROOT = Path(__file__).resolve().parents[1]


def test_demo_is_fictional_and_complete():
    base = ROOT / "site/demo"
    data = json.loads((base / "latest.json").read_bytes())
    html = (base / "index.html").read_text(encoding="utf8")
    assert "DEMO - SYNTHETIC DATA" in html and data["banner"] == "DEMO - SYNTHETIC DATA"
    assert data["dataset"] == "SYNTHETIC_ONLY"
    assert set(data["tasks"]) == {key(t) for t in TASKS}
    assert not any(
        "schedule:" in f.read_text() for f in (ROOT / ".github/workflows").glob("*.yml")
    )
    for task in data["tasks"].values():
        assert len(task["areas"]) == 6
        for r in task["areas"]:
            assert r["name"] in REGIONS and r["issue"] < r["end"] < "2025-01-01"
            assert 0 <= r["prob"] <= 1
            assert len(r["history"]) == 12
            assert r["quantiles"] == sorted(r["quantiles"])
            assert r["quantiles"][0] >= 0
            assert len(r["components"]) == 3
