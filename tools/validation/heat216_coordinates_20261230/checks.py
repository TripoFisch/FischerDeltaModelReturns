"""Offline hourly product axes, using only the generated sea fixture."""

import json

import pytest
import test_sea_component_retry as retry
from fdmr_runner import sea
from test_sea import REGION, T0, h5py

window = retry.window
H = sea.HOUR
PRODUCTS = ("currents", "salinity", "temperature", "level")
AXES = [(k, c) for k in PRODUCTS for c in ("longitude", "latitude", "time")]
AXES += [(k, "depth") for k in PRODUCTS if k != "level"]


def _at_hour(work, kind, hour):
    return next(
        e for e in sea.ledger(work)
        if e["kind"] == kind and e["fetched"] == T0 + hour * H
    )


@pytest.mark.parametrize("kind,axis", AXES)
@pytest.mark.parametrize("cached", [False, True], ids=["response", "cached"])
def test_recover_axis(window, monkeypatch, kind, axis, cached):
    work, out, old, tb, publish = window
    tb.end += sea.DAY
    cfg = sea.load(REGION)
    prior = (old / "reach.json").read_bytes()
    ds = cfg["datasets"][kind]["id"]

    def omit(path):
        with h5py.File(path, "r+") as data:
            data.move(axis, "axis_removed_for_test")

    if cached:
        todo = [(k, T0, tb.end) for k in PRODUCTS]
        assert sea.fetch(cfg, work, "cm", todo, None, tb, T0 + 9 * H) == 4
        entry = _at_hour(work, kind, 9)
        omit(work / "files" / entry["file"])
        with pytest.raises(sea.MissingSeaFields):
            publish(10)
        assert _at_hour(work, kind, 9)["missing_on_mesh"] == T0
    else:
        subset = sea.cmems.subset

        def incomplete(cmd, dataset, names, box, path, *args, **kwargs):
            subset(cmd, dataset, names, box, path, *args, **kwargs)
            if dataset == ds:
                omit(path)

        with monkeypatch.context() as m:
            m.setattr(sea.cmems, "subset", incomplete)
            assert publish(10) is None
        assert not any(
            e["kind"] == kind and e["fetched"] == T0 + 10 * H
            for e in sea.ledger(work)
        )

    assert (out / "latest").resolve() == old.resolve()
    assert (old / "reach.json").read_bytes() == prior
    assert {p.name for p in (work / "files").glob("*.nc")} == {
        e["file"] for e in sea.ledger(work)
    }
    hours = sea.wanted(cfg, T0, tb.end)
    assert sea.to_fetch(cfg, sea.ledger(work), hours, T0 + 11 * H) == [(kind, T0, tb.end)]
    before = len(tb.calls)
    restored = publish(11)
    requests = [c for c in tb.calls[before:] if c[1] == "subset"]
    assert len(requests) == 1 and ds in requests[0]
    assert (out / "latest").resolve() == restored.resolve()
    record = json.loads((restored / "reach.json").read_bytes())
    assert record["sea_checked"] == T0 + (9 if cached else 10) * H
    assert record["sea_end"] == tb.end
    assert (old / "reach.json").read_bytes() == prior
    assert not any("missing_on_mesh" in e for e in sea.ledger(work))


def test_elevation_does_not_need_depth(window):
    work, _, old, _, _ = window
    with h5py.File(work / "files" / _at_hour(work, "level", 0)["file"]) as data:
        assert "zos" in data and "depth" not in data
    assert json.loads((old / "reach.json").read_bytes())["sea_checked"] == T0


@pytest.mark.parametrize("axis", ["longitude", "latitude", "depth"])
def test_shifted_axes_still_refused(window, axis):
    work, out, old, tb, publish = window
    cfg = sea.load(REGION)
    tb.end += sea.DAY
    todo = [(k, T0, tb.end) for k in PRODUCTS]
    assert sea.fetch(cfg, work, "cm", todo, None, tb, T0 + 9 * H) == 4
    entry = _at_hour(work, "temperature", 9)
    prior = (old / "reach.json").read_bytes()
    with h5py.File(work / "files" / entry["file"], "r+") as data:
        data[axis][1] += 0.001
    with pytest.raises(ValueError, match="coordinates differ"):
        publish(10)
    assert "missing_on_mesh" not in _at_hour(work, "temperature", 9)
    assert (out / "latest").resolve() == old.resolve()
    assert (old / "reach.json").read_bytes() == prior
