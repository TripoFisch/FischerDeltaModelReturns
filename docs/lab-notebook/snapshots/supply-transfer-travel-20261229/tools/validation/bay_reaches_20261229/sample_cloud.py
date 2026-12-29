"""Verify original water and sample the pre-issue twenty-five hours at gauge locations."""

import sys
from unittest.mock import patch
from pathlib import Path
import numpy as np
from sherman import SCR, save
from coupled import package, history
import warm
from meter_ec import digest


def prepare(case):
    old, proof = history(case)
    ow, _, grid, i, end, oldtr, clock, stations, _, hist, stored = old
    metadata = {"issue": int(clock[i])}

    def compare(
        w,
        src,
        g,
        first,
        last,
        initial,
        origin,
        settings,
        given,
        held,
        analysis,
        verification,
    ):
        # No verification values go to the analysis.
        assert given == stations and len(given) == 35 and len(held) == 8
        assert origin == clock[i] and first == 0 and last == end
        np.testing.assert_array_equal(analysis[i - 300 : i + 1], stored)
        for field in ("flow", "volume", "opening_flow", "pool_volume"):
            np.testing.assert_array_equal(getattr(w, field), getattr(ow, field))
        y = np.empty_like(stored, dtype=float)
        cells = np.empty_like(y)
        checked = []

        def collect(k, tr, *_):
            if k >= i - 300:
                row = k - i + 300
                np.testing.assert_array_equal(warm.means(tr), hist[row])
                y[row] = [tr.at(j, x) for _, j, x in given]
                cells[row] = [tr.at(j, x, operator="channel_cell") for _, j, x in given]
                checked.append(k)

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
        assert checked == list(range(i - 300, i + 1))
        assert np.isfinite(y).all() and np.isfinite(cells).all()
        state = warm.driver.state_digest(tr)
        assert state == warm.driver.state_digest(oldtr)
        np.savez_compressed(
            SCR / (case + "-prelocation.npz"),
            points=y,
            cells=cells,
            t=clock[i - 300 : i + 1],
        )
        metadata.update(point=digest(y), cell=digest(cells), replay=state, hours=25)
        return {}

    base = package(case)
    sparse = case == "nov19"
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
    with patch.object(warm.driver, "paired", compare):
        warm.driver.run(
            base / "region",
            base / folder,
            base / "gauges.sqlite",
            "own",
            21,
            dsstool=base / "runtime/dsstool",
            **settings,
        )
    assert metadata["hours"] == 25
    save(case + "-prelocation.json", metadata)
    print(case, metadata["replay"])


if __name__ == "__main__":
    prepare(sys.argv[1])
