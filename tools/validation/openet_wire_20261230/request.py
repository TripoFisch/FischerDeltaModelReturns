"""Replay with a local transport. Only the pinned anonymous schema is required."""
import json
import subprocess
import types
from pathlib import Path

from fdmr_adapters import openet
from fdmr_runner import soil
from fdmr_store import Store

HERE = Path(__file__).resolve().parent
API = json.loads((HERE / "contract.json").read_text())
DAY = 86400
BASE = json.loads((HERE / "plan.json").read_text())["baseline"]
ROOT = HERE.parents[2]
START = 1798070400


def body_and_values(adapter):
    captured = []

    def fake(body, _):
        captured.append(body)
        return [{"time": t, "et": v} for t, v in [("2026-12-24", 0.), ("2026-12-25", 1.25)]]

    store = Store()
    samples = soil.openet_samples({"site": "fixture", "box": [-121.95, 37.65, -121.2, 38.55]})
    adapter = adapter.OpenEtAdapter(store, key="fixture", post=fake)
    totals = []
    for area in samples:
        assert adapter.fetch(area, START, START + 3 * DAY, repair_gaps=True) == 2
        assert store.unit("openet", area["site"], openet.PARAMETER) == "mm"
        totals.append([r.value for r in store.values("openet", area["site"], openet.PARAMETER, START, START + 4 * DAY)])
    assert len(captured) == len(samples) == 6
    for req in captured:
        assert set(API["required"]) <= req.keys()
    store.close()
    return captured, totals


def audit():
    src = subprocess.check_output(["git", "show", BASE + ":python/fdmr_adapters/openet.py"], cwd=ROOT)
    original = types.ModuleType("fdmr_adapters._frozen")
    original.__package__ = "fdmr_adapters"
    exec(compile(src, "original_openet", "exec"), original.__dict__)
    old, v1 = body_and_values(original)
    new, v2 = body_and_values(openet)
    assert v1 == v2 == [[0., 1.25]] * 6
    for a, b in zip(old, new):
        assert a.keys() == b.keys()
        for k in a:
            assert a[k] == b[k] or (k in API["options"] and a[k].lower() == b[k])
    def mismatches(body):
        return {k: body[k] for k, opts in API["options"].items() if k in body and body[k] not in opts}
    return {"original": mismatches(old[0]), "candidate": mismatches(new[0]),
            "calls_each": len(old), "unchanged_values": 12, "units": "mm"}


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
