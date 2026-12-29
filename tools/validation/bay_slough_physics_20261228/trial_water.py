"""Replay a single physical edit on expanded Sturgeon water with the guarded restart."""

import json
import os
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
from fdmr_plugins.dsm2 import network
from replay_tide import (
    CH,
    HOL,
    frozen,
    sample_in_arm,
    stations,
    western,
)
from research_start import initialize
from warm import check, driver, means, qd, solve

import cache_hypothesis as basin
import resistance_hypothesis as resistance
from private_warm import warm_cache

HERE = Path(__file__).resolve().parent


def save(name, data):
    (HERE / name).write_text(
        json.dumps(data, indent=1, allow_nan=False, default=lambda x: x.item()) + "\n"
    )


def run(pkg, case, arm):
    st, _ = frozen(case)
    _, oldsrc, old, i, end, _, clock, pred, test, _, past = st
    receipt = {"case": case, "package": check(pkg), "arm": arm}

    read0 = network.read

    def rebuild(*args, **kw):
        net, h = read0(*args, **kw)
        if arm in ("path", "bend", "constriction"):
            receipt["edit"] = resistance.apply(net, h, arm)
        else:
            receipt["edit"] = basin.apply(net, h, arm, Path(os.environ["RESEARCH"]))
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
            and "edit" in receipt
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
        init = initialize(
            western.CFG, g, w, tr, i, clock[i - 300 : i + 1], prior, given, past
        )
        receipt["restart"] = init["fallback"]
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
        p = g.pool_names.index("liberty")
        storage = w.pool_volume[i : last + 1, p].astype(float)
        original = st[0].pool_volume[i : last + 1, p].astype(float)
        delta0 = abs(float(w.pool_volume[0, p]) - float(st[0].pool_volume[0, p])) / max(
            1.0, float(st[0].pool_volume[0, p])
        )
        receipt.update(
            start_relative=delta0,
            old_exchange=float(abs(np.diff(original)).sum() / 2),
            new_exchange=float(abs(np.diff(storage)).sum() / 2),
        )
        assert delta0 < 1e-6 and storage.min() > 0
        if "constant_m3" in receipt["edit"]:
            floor = float(w.pool_volume[:, p].min()) - receipt["edit"]["constant_m3"]
            assert floor > 0, floor
            receipt["minimum_above_anchor_m3"] = floor
        with np.load(Path(os.environ["TR"]) / (case + "-margin.npz")) as z:
            np.testing.assert_array_equal(clock[rr], z["t"])
            assert y.shape == z["y"].shape and not np.array_equal(z["y"], y)
        np.savez_compressed(
            HERE / (case + "-" + arm + ".npz"),
            y=y,
            t=clock[rr],
            ends=ends,
            volume=volume,
            old=original,
            liberty=storage,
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
    with (
        patch.object(qd, "run", warm_cache(qd, case, receipt["package"])),
        patch.object(network, "read", rebuild),
        patch.object(driver, "paired", paired),
    ):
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
    for item in sys.argv[3:]:
        run(Path(sys.argv[1]), sys.argv[2], item)
