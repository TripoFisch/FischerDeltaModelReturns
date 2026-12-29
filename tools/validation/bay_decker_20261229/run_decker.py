"""Replays on the warm-start guest. Each invocation runs one date and one or more arms."""

import sys
from contextlib import ExitStack
from unittest.mock import patch

import lanes
import numpy as np
from replay_tide import qd, validate
from sensor import Meter

from decker_io import EMM, HOME, OLD, TR, read, record, save, solve_start
from transverse import MODES, Circulation, summary


def trial(c, mode):
    state, proof, obs, _ = solve_start(c)
    w, src, g, issue, last, tr, clock, *_ = state
    index = [a[0] for a in obs].index(EMM)
    _, j, x = obs[index]
    m = read(HOME / f"{c}-inventory.json")
    assert abs(x - m["pins"]["old"]["x_m"]) < 1e-6 and g.channel_ids[j] == 495
    xr = m["pins"]["register"]["x_m"]
    assert m["pins"]["register"]["wet"] == last - issue + 1
    low = float("inf")

    def audit(k, q, *_):
        nonlocal low
        for z in (q.c, q.cn, q.cp):
            assert np.isfinite(z).all()
            low = min(low, z.min())

    add = {}
    bank = pressure = marsh = None
    with ExitStack() as stack:
        if mode in ("nullpool", "split", "tide"):
            from decker_marsh import Pool

            marsh = Pool(tr, g, mode)
        elif mode != "baseline":
            stack.enter_context(patch.dict(lanes.SITES, {"test": ("EMM",)}))
            if mode in ("uniform", "axial", "separate", "stratified"):
                from counterflow import Counterflow

                bank = Counterflow(tr, g, j, mode)
                if mode == "stratified":
                    from functools import partial

                    from density_columns import solve

                    stack.enter_context(
                        patch.object(lanes, "circulation", partial(solve, mode="both"))
                    )
            elif mode in ("frontnull", "across", "deep", "combined"):
                from arrival import Front

                bank = Front(tr, g, j, mode)
                if mode == "combined":
                    pressure = Circulation("pressure")
                    stack.enter_context(patch.object(lanes, "circulation", pressure))
            elif mode in ("convey", "wet", "fixed", "wideflow", "widewet", "anchored"):
                from shoreline import Margin

                bank = Margin(tr, g, j, c, mode)
            else:
                assert mode in (*MODES, "memory", "partition")
                bank = Meter(
                    tr, g, "test", "partition" if mode == "partition" else "memory"
                )
                if mode in MODES:
                    pressure = Circulation(mode)
                    stack.enter_context(patch.object(lanes, "circulation", pressure))
            bank.logs = []
        rr, values, _, b = qd.run(
            w, src, g, issue, last, obs + [(EMM, j, xr)], every=3, start=tr, tally=audit
        )
    y = values[:, :-1]
    t = clock[rr]
    data = validate(c, state, proof, rr, y, b, low)
    data.update(mode=mode, case=c, steps=last - issue, index=index)
    with np.load(TR / (c + "-margin.npz")) as base:
        np.testing.assert_array_equal(base["t"], t)
        data["peak_difference"] = abs(base["y"] - y).max()
        if mode in ("baseline", "nullpool"):
            np.testing.assert_array_equal(base["y"], y)
        if mode == "partition":
            assert data["peak_difference"] < 1e-5
    if mode == "baseline":
        # Reusing the exact old extraction is the neutral control.
        pier = y.copy()
        pier[:, index] = values[:, -1]
        record(c, "pier", t, pier)
    if bank is not None:
        logs = np.asarray(bank.logs).reshape(len(t), 2, 6)
        add.update(logs=logs[:, 0], register=logs[:, 1])
        data.update(lateral_residual=bank.worst, bend_peak=bank.peak)
        if mode in ("memory", "flat", "fixed", "frontnull", "uniform"):
            with np.load(OLD / (c + "-memory.npz")) as old:
                np.testing.assert_array_equal(old["y"], y)
                np.testing.assert_array_equal(old["logs"][:, 0], logs[:, 0])
        if mode == "memory":
            for tag, signal in (
                ("bank", logs[:, 1][:, [2, 5]].mean(axis=1)),
                ("upper", logs[:, 1, 2]),
            ):
                pier = y.copy()
                pier[:, index] = signal
                record(c, tag, t, pier)
        if pressure is not None:
            assert len(pressure.history) == last - issue
            data["pressure"] = summary(pressure.history)
            add["motion"] = np.array(pressure.history)
        if hasattr(bank, "diagnostics"):
            if hasattr(bank, "worst_div"):
                data["counterflow"] = bank.diagnostics()
                add["counter"] = np.array(bank.history)
            elif hasattr(bank, "captures"):
                data["front"] = bank.diagnostics()
                add["captures"] = np.array(bank.captures)
            else:
                data["shoreline"] = bank.diagnostics()
    if marsh is not None:
        data["pool"] = marsh.diagnostics()
        add["halves"] = np.array(marsh.history)
    record(c, mode, t, y, **add)
    save(f"{c}-{mode}.json", data)
    print(
        c,
        mode,
        "residual",
        data["residual"],
        "peak change",
        data["peak_difference"],
        flush=True,
    )


if __name__ == "__main__":
    for choice in sys.argv[2:]:
        trial(sys.argv[1], choice)
