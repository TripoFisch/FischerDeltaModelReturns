"""Regression controls for the same first-run availability contract."""

import json
from contextlib import closing
from types import SimpleNamespace
from unittest.mock import patch

import pytest
import sea_cycle_fixture as fixture
from fdmr_store import Store
from proposal import candidate
from sea_cycle_fixture import MISSING, NOW, Case, seed, simulate, ui


def private_proposal(base):
    target = base / "isolated"
    target.mkdir()
    return candidate(target)


def test_two_successive_publications_clear_first_warning(tmp_path, monkeypatch):
    producer = private_proposal(tmp_path)
    region, data = seed(tmp_path, Case("initial"))
    # Reuse one entirely artificial station store for three successive cycles.
    monkeypatch.setattr(fixture, "seed", lambda *_: (region, data))
    latest = data / "publish" / region.name / "current"
    first, _ = simulate(tmp_path, Case("missing"), producer)
    original = (latest / "index.json").resolve()
    original_bytes = original.read_bytes()
    second, _ = simulate(tmp_path, Case("available", service="success"), producer)
    recovered = (latest / "index.json").resolve()
    third, _ = simulate(tmp_path, Case("held", service="interrupted"), producer)
    assert ui([first, second, third]) == [MISSING, "", ""]
    assert original.read_bytes() == original_bytes
    assert len({original, recovered, (latest / "index.json").resolve()}) == 3
    assert second["reaches"] == third["reaches"]
    assert [r["id"] for r in second["reaches"]] == ["river", "sea"]


@pytest.mark.parametrize("scope", ["manual", "hindcast", "whatif", "trial"])
def test_avoid_marking_nonscheduled_or_replay_forecasts(tmp_path, scope):
    producer = private_proposal(tmp_path)
    region, data = seed(tmp_path, Case(scope))
    if scope != "manual":
        (data / "store" / f"cycle-steps-{region.name}.json").write_text(
            json.dumps([{"step": "fetch", "ok": True}]), encoding="utf-8"
        )
    args = {
        "manual": {},
        "hindcast": {"as_of": NOW - 3600},
        "whatif": {"whatif": {"about": {"id": "fixture"}}},
        "trial": {"trial": {"name": "fixture", "maths": {}}},
    }
    with (
        closing(Store(data / "store" / "fdmr.sqlite")) as store,
        patch.object(producer, "time", SimpleNamespace(time=lambda: NOW)),
        patch.object(producer, "model_version", lambda *_: {"code": "fixture"}),
    ):
        out = producer.publish(
            region, store, data / "out", days=2, datums={}, ahead=2, **args[scope]
        )
    index = json.loads((out / "index.json").read_bytes())
    assert index["status"] == "ok" and not index.get("problems")
    assert [r["id"] for r in index["reaches"]] == ["river"]


def test_anchor_reproducibility(tmp_path, monkeypatch):
    from proposal import frozen_source, original_bytes, source

    control = frozen_source()
    proposed = source(control.decode("utf-8")).encode("utf-8")
    assert original_bytes(control) == original_bytes(proposed) == control
    preserved = tmp_path / "publish.py"
    preserved.write_bytes(proposed)
    monkeypatch.setenv("FDMR_OFFSHORE_PUBLISHER", str(preserved))
    assert frozen_source() == control
    preserved.write_bytes(control + b"\n")
    with pytest.raises(RuntimeError):
        frozen_source()
