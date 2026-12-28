"""Offline Copernicus checks using the synthetic netCDF toolbox from test_sea."""

import json

from fdmr_runner import drivers, sea
from test_sea import REGION, T0, Toolbox

H = sea.HOUR


def test_hourly_age_gate(tmp_path):
    ctx = drivers.Ctx(
        "rhine-meuse", REGION, tmp_path, tmp_path / "store", "python", T0, str(__file__)
    )
    reach = {"id": "sea"}
    latest = drivers.DRIVER["cmems-sea"].published(ctx, reach)
    latest.mkdir(parents=True)
    receipt = latest / "reach.json"
    from fdmr_runner.coast import utc

    receipt.write_text(json.dumps({"now": utc(T0), "sea_checked": T0}))
    for hours in range(14):
        ctx.asked = T0 + hours * H
        step = drivers._cmems_sea(ctx, reach, ctx.asked)
        assert bool(step.command) == (hours >= 10)
    receipt.write_text(json.dumps({"now": utc(T0)}))
    ctx.asked = T0
    assert drivers._cmems_sea(ctx, reach, T0).command


def test_partial_refresh_does_not_replace_the_last_valid_window(tmp_path, monkeypatch):
    cfg = dict(sea.load(REGION), box=[3.0, 51.6, 3.3, 51.8], days_back=0)
    monkeypatch.setattr(sea, "load", lambda _: cfg)
    work, out = tmp_path / "work", tmp_path / "out"
    tb = Toolbox(T0 + 2 * sea.DAY)

    def check(h, **kwargs):
        return sea.run_once(
            REGION, work, out, "cm", None, run=tb, now=T0 + h * H, **kwargs
        )

    original = check(0)
    before = (original / "reach.json").read_bytes()
    assert check(1) is None
    assert check(10, end=T0 + H) is None
    assert not sea.to_fetch(cfg, sea.ledger(work), sea.wanted(cfg, T0, tb.end), T0 + H)
    real = sea.cmems.subset

    def unavailable(cmd, ds, *args, **kwargs):
        if ds == cfg["datasets"]["salinity"]["id"]:
            raise sea.cmems.Failed("missing salt")
        return real(cmd, ds, *args, **kwargs)

    monkeypatch.setattr(sea.cmems, "subset", unavailable)
    assert check(10) is None
    assert (out / "latest" / "reach.json").read_bytes() == before
    monkeypatch.setattr(sea.cmems, "subset", real)
    n = len(tb.calls)
    other = check(11)
    assert other != original
    assert sum(c[1] == "subset" for c in tb.calls[n:]) == 1
    entry = json.loads((other / "reach.json").read_bytes())
    assert entry["sea_checked"] == T0 + 10 * H
    assert entry["sea_end"] == tb.end
    assert check(12, end=T0 + 35 * H) is None
    assert (out / "latest").resolve() == other.resolve()


def test_short_subset_is_retried(tmp_path, monkeypatch):
    cfg = sea.load(REGION)
    tb = Toolbox(T0 + sea.DAY)
    todo = [("level", T0, T0 + H)]
    with monkeypatch.context() as m:
        m.setattr(sea.cmems, "read", lambda *args: {"time": [T0]})
        assert sea.fetch(cfg, tmp_path, "cm", todo, None, tb, T0) == 0
    assert sea.ledger(tmp_path) == []
    assert sea.fetch(cfg, tmp_path, "cm", todo, None, tb, T0) == 1
