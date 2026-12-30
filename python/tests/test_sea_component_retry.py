"""Recovery checks on synthetic hourly subsets. No production data or network."""
import json

import numpy as np
import pytest

from fdmr_runner import sea
from test_sea import REGION, T0, Toolbox, h5py

H = sea.HOUR


@pytest.fixture
def window(tmp_path, monkeypatch):
    cfg = dict(sea.load(REGION), box=[3.0, 51.6, 3.3, 51.8], days_back=0)
    monkeypatch.setattr(sea, "load", lambda _: cfg)
    work, out = tmp_path / "work", tmp_path / "out"
    tb = Toolbox(T0 + sea.DAY)

    def publish(h, deadline=None):
        return sea.run_once(REGION, work, out, "cm", deadline, run=tb, now=T0 + h * H)

    old = publish(0)
    assert (out / "latest").resolve() == old.resolve()
    return work, out, old, tb, publish


def failures(monkeypatch, gaps):
    original = sea.cmems.subset

    def incomplete(cmd, ds, names, box, path, *args, **kwargs):
        original(cmd, ds, names, box, path, *args, **kwargs)
        with h5py.File(path, "r+") as data:
            for name, mode in gaps.items():
                if name not in names:
                    continue
                if mode == "all":
                    data[name][...] = -999.
                elif mode == "surface":
                    data[name][-1, 0, 4, 5] = -999.
                elif mode == "column":
                    data[name][0, :, 4, 5] = -999.
                else:
                    data[name][0, 4, 5] = -999.

    monkeypatch.setattr(sea.cmems, "subset", incomplete)


def rejected(publish, hour):
    with pytest.raises(ValueError, match="missing fields"):
        publish(hour)


@pytest.mark.parametrize("gaps,expected", [
    ({"vo": "all"}, {"currents"}),
    ({"uo": "surface"}, {"currents"}),
    ({"so": "column"}, {"salinity"}),
    ({"thetao": "surface"}, {"temperature"}),
    ({"zos": "single"}, {"level"}),
    ({"uo": "surface", "so": "column"}, {"currents", "salinity"}),
])
def test_retry_only_unsupported_files(window, monkeypatch, gaps, expected):
    work, out, old, tb, publish = window
    tb.end += sea.DAY
    previous = (old / "reach.json").read_bytes()
    # Expire the prior inputs, then leave a wet cell or a whole component missing.
    with monkeypatch.context() as transient:
        failures(transient, gaps)
        rejected(publish, 10)
    assert (out / "latest").resolve() == old.resolve()
    assert (old / "reach.json").read_bytes() == previous
    cfg = sea.load(REGION)
    hours = sea.wanted(cfg, T0, tb.end)
    todo = sea.to_fetch(cfg, sea.ledger(work), hours, T0 + 11 * H)
    assert {k for k, _, _ in todo} == expected
    assert all((a, b) == (T0, tb.end) for _, a, b in todo)
    n = len(tb.calls)
    new = publish(11)
    assert sum(c[1] == "subset" for c in tb.calls[n:]) == len(expected)
    entry = json.loads((new / "reach.json").read_bytes())
    assert entry["sea_checked"] == T0 + 10 * H
    assert entry["sea_end"] == tb.end
    assert not sea.to_fetch(cfg, sea.ledger(work), hours, T0 + 11 * H)
    assert (old / "reach.json").read_bytes() == previous


@pytest.mark.parametrize("both_windows", [True, False])
def test_preexisting_bad_forecast_extension_retries_without_shortening_or_faking_age(window, monkeypatch, both_windows):
    work, out, old, tb, publish = window
    cfg = sea.load(REGION)
    end = tb.end
    tb.end += sea.DAY
    # A previous job fetched the extension in files of its own. Hour records
    # all exist even though the provider returned no northward velocity.
    todo = [(k, end + H, tb.end) for k in sea.KINDS]
    with monkeypatch.context() as transient:
        failures(transient, {"vo": "all"})
        assert sea.fetch(cfg, work, "cm", todo, None, tb, T0 + 9 * H) == 4
    # Missing data may affect only the new extension, or both subsets.
    # Keep the originally tested two-bad-subset case as a separate control.
    if both_windows:
        with monkeypatch.context() as transient:
            failures(transient, {"vo": "all"})
            rejected(publish, 10)
    else:
        rejected(publish, 10)
    with monkeypatch.context() as transient:
        failures(transient, {"vo": "all"})
        for t in [11, 12]:
            assert sea.to_fetch(cfg, sea.ledger(work), sea.wanted(cfg, T0, tb.end), T0 + t * H) == [
                ("currents", T0 if both_windows else end + H, tb.end)]
            rejected(publish, t)
            assert (out / "latest").resolve() == old.resolve()
    n = len(tb.calls)
    assert publish(13, deadline=1.0) is None
    assert not any(c[1] == "subset" for c in tb.calls[n:])
    assert (out / "latest").resolve() == old.resolve()
    new = publish(14)
    assert sum(c[1] == "subset" for c in tb.calls[n:]) == 1
    assert (out / "latest").resolve() == new.resolve()
    entry = json.loads((new / "reach.json").read_bytes())
    assert (entry["sea_checked"], entry["sea_end"]) == (T0 + 9 * H, tb.end)
    g = sea.prepare_grid(cfg, work, "cm")
    fields = sea.assemble(cfg, work, g, sea.mesh.build(g), sea.wanted(cfg, T0, tb.end), T0 + 14 * H)
    assert len(fields) == 49
    assert all(np.isfinite(a).all() for data in fields.values() for a in data.values())
