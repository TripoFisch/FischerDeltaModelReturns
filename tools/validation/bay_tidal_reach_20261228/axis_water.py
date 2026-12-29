"""A geometry experiment that rebuilds the water solution and transport together."""

import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
from fdmr_plugins.dsm2 import network
from warm import check, driver, means, qd, solve

from flow_truth import channels
from replay_tide import (
    CH,
    HERE,
    HOL,
    frozen,
    initialize,
    sample_in_arm,
    save,
    stations,
    western,
)


def run(pkg, case, arm):
    lengths = {
        "axes": [309, 310, 430, 431],
        "slough": [309, 310],
        "mainstem": [430, 431],
    }[arm]
    st, _ = frozen(case)
    _, oldsrc, old, i, end, _, clock, pred, test, _, past = st
    receipt = {"case": case, "package": check(pkg), "lengths": {}}
    reach = channels()
    read0 = network.read

    def rebuild(*args, **kw):
        net, h = read0(*args, **kw)
        for ch in lengths:
            k = net.channel_ids.index(ch)
            left, right, base, rough, pts = net.channels[k]
            spec, line = reach[ch]
            assert abs(base - spec["end_m"]) < 0.01
            assert (net.node_ids[left], net.node_ids[right]) == (
                spec["up"],
                spec["down"],
            )
            receipt["lengths"][ch] = [float(base), float(line.length)]
            net.channels[k] = (left, right, float(line.length), rough, pts)
        return net, h

    def paired(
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
        assert (
            clock[i] == origin
            and last == end
            and first == 0
            and old.channel_ids == g.channel_ids
            and len(receipt["lengths"]) == len(lengths)
        )
        np.testing.assert_equal(analysis[i - 300 : i + 1], past)
        for field in ("conc", "boundary"):
            x, y = getattr(oldsrc, field), getattr(src, field)
            assert set(x) == set(y)
            for k in x:
                np.testing.assert_array_equal(x[k], y[k])
        assert [r[0] for r in given + held] == [r[0] for r in pred + test]
        prior = np.full((301, len(g.channel_ids)), np.nan)

        def log(j, q, *_):
            if j >= i - 300:
                prior[j - i + 300] = means(q)

        _, _, tr, b = qd.run(
            w,
            src,
            g,
            first,
            i,
            [],
            every=last + 1,
            start=solve.snapshot(initial),
            tally=log,
        )
        assert np.isfinite(prior).all()
        receipt["warm"] = b
        initialize(western.CFG, g, w, tr, i, clock[i - 300 : i + 1], prior, given, past)
        obs = stations("river", case, old, pred, test) + [
            next(x for x in pred if x[0] == HOL)
        ]
        obs.extend(o for o in pred if o[1:] not in [s[1:] for s in obs])
        positioned = [
            sample_in_arm(g, (name, k, x * (g.net.length[k] / old.net.length[k])))
            for name, k, x in obs
        ]
        low = float("inf")

        def audit(j, q, *_):
            nonlocal low
            for v in [q.c, q.cp, q.cn]:
                assert np.isfinite(v).all()
                low = min(low, float(v.min()))

        rr, y, _, b = qd.run(
            w, src, g, i, last, positioned, every=3, start=tr, tally=audit
        )
        indices = [g.channel_ids.index(c) for c in CH]
        ends = w.flow[i + 1 : last + 1, indices].astype(float)
        volume = w.volume[i : last + 1, indices].astype(float)
        residual = np.diff(volume, axis=0) - (ends[:, :, 0] - ends[:, :, 1]) * g.dt
        err = float(np.sum(abs(residual)) / np.sum(abs(ends) * g.dt))
        ratio = float(abs(b["unaccounted"]) / b["mass_start"])
        assert ratio < 1e-6 and low >= 0 and np.isfinite(y).all()
        receipt.update(budget=b, residual=ratio, minimum=low, water_continuity=err)
        np.savez_compressed(
            HERE / (case + "-" + arm + ".npz"),
            y=y,
            t=clock[rr],
            ends=ends,
            volume=volume,
        )
        return {}

    sparse = case == "nov19"
    folder = pkg / ("20261119T1200Z-asof" if sparse else "run")
    opts = (
        {}
        if sparse
        else {
            "origin": int(clock[i]),
            "end": int(clock[-1]),
            "warmup_days": 7,
            "conditional_observed_boundaries": True,
        }
    )
    with patch.object(network, "read", rebuild), patch.object(driver, "paired", paired):
        data = driver.run(
            pkg / "region",
            folder,
            pkg / "gauges.sqlite",
            "own",
            21,
            dsstool=pkg / "runtime/dsstool",
            **opts,
        )
    for k in [
        "own_water_sha256",
        "region_sha256",
        "observation_store_sha256",
        "effective_inputs_sha256",
    ]:
        receipt[k] = data[k]
    assert check(pkg) == receipt["package"]
    save(case + "-" + arm + ".json", receipt)
    print(case, receipt["residual"], receipt["water_continuity"])


if __name__ == "__main__":
    run(Path(sys.argv[1]), sys.argv[2], sys.argv[3])
