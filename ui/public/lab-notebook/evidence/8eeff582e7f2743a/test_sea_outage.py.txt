"""Recovery during a synthetic feed outage, with no provider access."""

import json

import pytest
import test_sea_component_retry as retry
from fdmr_runner import sea
from test_sea import REGION, T0, h5py

window = retry.window
H = sea.HOUR


def test_persistent_bad_retries_keep_one_sample_and_never_replace_the_good_output(
    window, monkeypatch
):
    work, out, old, tb, publish = window
    tb.end += sea.DAY
    receipt = (old / "reach.json").read_bytes()
    files = None
    for t in range(10, 17):
        with monkeypatch.context() as m:
            retry.failures(m, {"vo": "surface" if t % 2 else "all", "so": "column"})
            retry.rejected(publish, t)
        entries = sea.ledger(work)
        current = {p.name: p.stat().st_size for p in (work / "files").glob("*.nc")}
        if files is None:
            files = current
        assert files == current
        assert set(current) == {e["file"] for e in entries}
        assert [e["kind"] for e in entries if "missing_on_mesh" in e] == [
            "currents",
            "salinity",
        ]
        assert (out / "latest").resolve() == old.resolve()
        assert (old / "reach.json").read_bytes() == receipt
    start = len(tb.calls)
    new = publish(17)
    assert sum(call[1] == "subset" for call in tb.calls[start:]) == 2
    assert json.loads((new / "reach.json").read_bytes())["sea_checked"] == T0 + 10 * H


@pytest.mark.parametrize(
    "name,kind",
    [
        ("uo", "currents"),
        ("vo", "currents"),
        ("so", "salinity"),
        ("thetao", "temperature"),
        ("zos", "level"),
    ],
)
@pytest.mark.parametrize("cached", [False, True])
def test_missing_variable_only_retries_the_affected_component(
    window, monkeypatch, name, kind, cached
):
    work, out, old, tb, publish = window
    tb.end += sea.DAY
    cfg = sea.load(REGION)

    def omit(file):
        with h5py.File(file, "r+") as f:
            f.move(name, "unexpected")

    if cached:
        assert (
            sea.fetch(
                cfg,
                work,
                "cm",
                [(k, T0, tb.end) for k in sea.KINDS],
                None,
                tb,
                T0 + 9 * H,
            )
            == 4
        )
        entry = next(
            e
            for e in sea.ledger(work)
            if e["kind"] == kind and e["fetched"] == T0 + 9 * H
        )
        omit(work / "files" / entry["file"])
        retry.rejected(publish, 10)
    else:
        original = sea.cmems.subset

        def bad(cmd, ds, names, box, path, *args, **kwargs):
            original(cmd, ds, names, box, path, *args, **kwargs)
            if name in names:
                omit(path)

        with monkeypatch.context() as m:
            m.setattr(sea.cmems, "subset", bad)
            assert publish(10) is None
    assert (out / "latest").resolve() == old.resolve()
    assert sea.to_fetch(
        cfg, sea.ledger(work), sea.wanted(cfg, T0, tb.end), T0 + 11 * H
    ) == [(kind, T0, tb.end)]
    start = len(tb.calls)
    new = publish(11)
    assert sum(call[1] == "subset" for call in tb.calls[start:]) == 1
    metadata = json.loads((new / "reach.json").read_bytes())
    assert metadata["sea_end"] == tb.end
    assert metadata["sea_checked"] == T0 + (9 if cached else 10) * H
