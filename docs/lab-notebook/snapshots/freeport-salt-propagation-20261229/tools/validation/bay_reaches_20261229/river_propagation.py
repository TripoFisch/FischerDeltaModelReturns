"""Apply a change to the individual flow and the node's sum at the same step."""

import json, sys
import numpy as np
import coupled
from freeport import P, FROZEN, water, observations, center
from sherman import SCR, save
from pathlib import Path

OPTIONS = {
    "asgiven": "flat",
    "short": "relax48",
    "long": "relax96",
    "pulse": "pulse48medianR",
    "relay": "pulse48median",
    "earlyissue": "flat",
    "earlyrecede": "relax48",
    "earlyrelay": "pulse48medianR",
    "launchmean": "level",
    "heldflow": "last",
    "tributary": "lowermedian",
    "gauge": "gauge",
}


def selected(arm, n):
    if arm == "gauge":
        x, meta = observations(FROZEN + np.arange(-50, n + 50) * 900)
        # Final four times have 96 to 99 original samples, all others 100.
        window = np.lib.stride_tricks.sliding_window_view(x, 100)[1 : 1 + n]
        count = np.isfinite(window).sum(1)
        assert (count[:-4] == 100).all() and int(count.min()) == 96
        centered = np.nanmean(window, axis=1)
        meta.update(partial=int((count < 100).sum()), minimum_samples=int(count.min()))
        assert np.isfinite(centered).all()
        return centered, meta
    issue = "2026111818" if arm.startswith("early") else "2026111912"
    with np.load(P / ("curves-" + issue + ".npz")) as z:
        return z[OPTIONS[arm]], dict(issue=issue, method=OPTIONS[arm])


def edit(net, run, arm):
    j = net.node_ids.index(330)
    k = run.qext_names.index("sac")
    assert run.dt == 300 and (FROZEN - run.t0) % 300 == 0
    cut = (FROZEN - run.t0) // 300
    n = (run.steps - cut) // 3
    assert n == 1328
    old = run.qext[:, k].copy()
    h = np.arange(1, n + 1) / 4
    np.testing.assert_allclose(old[cut + 3 :: 3], water(h), atol=1e-7, rtol=1e-9)
    u, info = selected(arm, n)
    t = np.arange(len(old))
    future = (t - cut) // 3 - 1
    keep = future >= 0
    # Exactly match the original zero-order hold clock and preserve every
    # unchanged model input, including original single-precision rounding.
    assert np.all(old[keep] == old[cut + 3 :: 3][future[keep]])
    new = old.copy()
    new[keep] = u[future[keep]]
    new[abs(new - old) < 0.00005] = old[abs(new - old) < 0.00005]
    delta = new - old
    if arm == "asgiven":
        assert not np.any(delta)
    assert np.array_equal(old[: cut + 1], new[: cut + 1])
    assert np.isfinite(new).all() and min(new) > 0
    changes = np.flatnonzero(delta)
    idx = [idx for idx, (node, _) in enumerate(run.inflow) if node == j]
    assert len(idx) == 1
    q = np.array(run.inflow[idx[0]][1])
    run.inflow[idx[0]] = j, (q + delta[1:]).tolist()
    run.qext[:, k] = new
    np.testing.assert_allclose(
        np.array(dict(run.inflow)[j]) - new[1:], q - old[1:], atol=1e-10, rtol=1e-10
    )
    return dict(
        **info,
        node=330,
        qcol=k,
        cut=cut,
        steps_changed=len(changes),
        first_h=float((changes[0] - cut) / 12) if len(changes) else None,
        net_Mm3=delta.sum() * 0.0003,
        max_delta=abs(delta).max(),
    )


def run(c, arm):
    assert c == "nov19"
    coupled.run(c, arm, edit)
    with (
        np.load(SCR / (c + "-" + arm + "-water.npz")) as a,
        np.load(SCR / (c + "-original-water.npz")) as b,
    ):
        d = json.loads(
            (Path(__file__).parent / (c + "-" + arm + "-hydro.json")).read_text()
        )["geometry"]
        end = int(d["first_h"] * 12) - 1 if d["first_h"] else 3984
        for k in ["initial", "time", "keys"]:
            np.testing.assert_array_equal(a[k], b[k])
        for k in ["settings", "count", "flux", "volume"]:
            stop = end + (
                d["cut"] if k in ["settings", "count"] else int(k == "volume")
            )
            np.testing.assert_array_equal(a[k][:stop], b[k][:stop])
        print("identical before", end, "verification steps")
        save(
            c + "-" + arm + "-precheck.json", dict(cut=d["cut"], identical=end, arm=arm)
        )


if __name__ == "__main__":
    run(*sys.argv[1:])
