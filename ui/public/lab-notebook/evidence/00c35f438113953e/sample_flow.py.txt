"""Run the identical hydraulic network with observation at four meters and Dead Horse Cut."""

from unittest.mock import patch
import numpy as np
import sys, json
from pathlib import Path
from coupled import history, package
from fdmr_plugins.dsm2 import operate
from sherman import SCR, save, HERE
from meter_ec import digest
import warm


def run(case):
    st, _ = history(case)
    ow, src, g, i, end, _, clock = st[:7]
    import meter_tides

    registry = json.loads((Path(meter_tides.TR) / "public-flow.json").read_text())
    fractions = {
        ch: np.array([0.0, 0.5, 1.0, registry.get(str(ch), {}).get("fraction", 0.5)])
        for ch in (*meter_tides.CHANNEL, 331, 332, 333, 336, 337, 356)
    }
    orig = operate.simulate
    results = []
    keys = []

    def sim(op, hyd, specs, first, watch=None, points=False):
        assert watch is None and points
        columns = [op.chan_index[k] for k in fractions]

        def trace(k, w):
            row = []
            for j, dist in zip(columns, fractions.values()):
                z, q, _ = w.sv.channel(j)
                f = np.linspace(0.0, 1.0, len(z))
                if not results:
                    keys.append(len(z))
                row.append([np.interp(dist, f, z), np.interp(dist, f, q)])
            results.append(row)

        return orig(op, hyd, specs, first, watch=trace, points=points)

    check = []

    def paired(w, src, grid, first, last, initial, origin, *args):
        assert origin == clock[i] and first == 0 and last == end
        for field in ("flow", "volume", "opening_flow", "pool_volume"):
            np.testing.assert_array_equal(getattr(w, field), getattr(ow, field))
        check.append(True)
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
    with (
        patch.object(warm.driver, "paired", paired),
        patch.object(operate, "simulate", sim),
    ):
        warm.driver.run(
            base / "region",
            base / folder,
            base / "gauges.sqlite",
            "own",
            21,
            dsstool=base / "runtime/dsstool",
            **settings,
        )
    y = np.array(results)
    print(case, keys, y.shape, end, check, flush=True)
    assert check == [True] and len(y) == end and np.isfinite(y).all()
    assert min(keys) >= 2
    columns = [g.channel_ids.index(ch) for ch in fractions]
    z = y[:, :, 0, :]
    q = y[:, :, 1, :]
    a, b = np.percentile(z, [0, 100])
    proof = dict(
        sites={ch: x.tolist() for ch, x in fractions.items()},
        stage=digest(z),
        flow=digest(q),
        state=digest(ow.flow[:, columns]),
        issue=int(clock[i]),
        n=keys,
        min_m=a,
        max_m=b,
    )
    np.savez_compressed(
        SCR / (case + "-gauge-section.npz"),
        z=z,
        q=q,
        names=list(fractions),
        clock=clock[1:],
        end=ow.flow[1:, columns],
    )
    save(case + "-gauge-section.json", proof)


if __name__ == "__main__":
    run(sys.argv[1])
