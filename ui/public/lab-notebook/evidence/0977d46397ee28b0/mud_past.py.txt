"""Replay prior water to get matched pre-issue western salinity, excluding later readings."""

import sys, json
from unittest.mock import patch
import numpy as np
from sherman import SCR, HERE, save
from coupled import package, history
import warm
from meter_ec import digest


def prepare(c):
    old, proof = history(c)
    w0, _, g0, i, end, tr0, clock = old[:7]
    receipt = json.loads((HERE / (c + "-blind-map.json")).read_bytes())
    points = receipt["points"]
    rec = {"issue": int(clock[i]), "locations": points}

    def take(w, src, g, first, last, initial, origin, *args):
        assert origin == clock[i] and first == 0 and last == end
        for field in ("flow", "volume", "opening_flow", "pool_volume"):
            np.testing.assert_array_equal(getattr(w, field), getattr(w0, field))
        p = [(g.channel_ids.index(ch), x) for label, ch, x in points]
        result = []

        def collect(k, tr, *_):
            assert 0 <= k <= i
            if k > i - 2016:
                result.append(
                    [
                        k,
                        *[tr.at(j, x) for j, x in p],
                        *[tr.at(j, x, operator="channel_cell") for j, x in p],
                    ]
                )

        _, _, tr, budget = warm.qd.run(
            w,
            src,
            g,
            first,
            i,
            [],
            every=last + 1,
            start=warm.solve.snapshot(initial),
            tally=collect,
        )
        state = warm.driver.state_digest(tr)
        assert state == warm.driver.state_digest(tr0)
        y = np.array(result)
        np.testing.assert_array_equal(y[:, 0], np.arange(i - 2015, i + 1))
        assert np.isfinite(y).all()
        np.savez_compressed(
            SCR / (c + "-mud-past.npz"),
            t=clock[i - 2015 : i + 1],
            sample=y[:, 1:5],
            cells=y[:, 5:],
        )
        rec.update(sample=digest(y[:, 1:5]), cells=digest(y[:, 5:]), prior=state)
        return {}

    base = package(c)
    sparse = c == "nov19"
    folder = "20261119T1200Z-asof" if sparse else "run"
    settings = (
        {}
        if sparse
        else dict(
            origin=int(clock[i]),
            end=int(clock[-1]),
            warmup_days=7,
            conditional_observed_boundaries=True,
        )
    )
    with patch.object(warm.driver, "paired", take):
        warm.driver.run(
            base / "region",
            base / folder,
            base / "gauges.sqlite",
            "own",
            21,
            dsstool=base / "runtime/dsstool",
            **settings,
        )
    assert "prior" in rec
    save(c + "-mud-past.json", rec)
    print(c, rec["prior"], flush=True)


if __name__ == "__main__":
    prepare(sys.argv[1])
