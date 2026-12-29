"""Run the identical hydraulic network with observation only at Dutch Slough."""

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
    sites = json.loads((HERE / "dutch-paths.json").read_text())["sites"]
    fractions = {key: v["fraction"] for key, v in sites.items()}
    fractions.update(upstream=0.0, junction223=1.0, west=0.962, branch=0.742)
    dist = np.array(list(fractions.values()))
    orig = operate.simulate
    results = []
    keys = []

    def sim(op, hyd, specs, first, watch=None, points=False):
        assert watch is None and points
        j = op.chan_index[274]

        def trace(k, w):
            z, q, _ = w.sv.channel(j)
            f = np.linspace(0.0, 1.0, len(z))
            if not results:
                keys.append(len(z))
            results.append([np.interp(dist, f, z), np.interp(dist, f, q)])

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
    j = g.channel_ids.index(274)
    z = y[i:, 0]
    q = y[i:, 1]
    a, b = np.percentile(z, [0, 100])
    print(case, round(a, 3), round(b, 3))
    proof = dict(
        sites=fractions,
        stage=digest(z),
        flow=digest(q),
        state=digest(ow.flow[:, j]),
        issue=int(clock[i]),
        n=keys[0],
        length_m=float(g.net.length[j]),
        min_m=a,
        max_m=b,
    )
    np.savez_compressed(
        SCR / (case + "-dutch-stage.npz"),
        z=z,
        q=q,
        names=list(fractions),
        clock=clock[i + 1 :],
        end=ow.flow[i + 1 :, j],
    )
    save(case + "-dutch-stage.json", proof)


if __name__ == "__main__":
    run(sys.argv[1])
