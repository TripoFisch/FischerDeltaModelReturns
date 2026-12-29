"""Time-label sensitivity of a guarded restart. No revision to the importer."""

import os, sys
import numpy as np
from pathlib import Path
from unittest.mock import patch
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import replay_tide as rt
import research_start
from sherman import SCR, save

ARMS = ("unmoved", "lag", "early", "late", "smooth")


def offset(t):
    # Fixed PST is the reference. Challenge only the summer convention.
    return int(
        datetime.fromtimestamp(int(t), timezone.utc)
        .astimezone(ZoneInfo("America/Los_Angeles"))
        .dst()
        .total_seconds()
    )


def challenge(t, values, arm):
    assert arm in ARMS and np.all(np.diff(t) == 300)
    h = offset(t[-1]) // 300
    if arm == "unmoved":
        return values.copy()
    # Same last hour removed before every challenger. A timestamp at
    # issue minus 60 minutes is safe even under the one-hour delay.
    cut = values.copy()
    cut[-12:] = np.nan
    if h == 0 or arm == "lag":
        return cut
    assert h == 12 and offset(t[0]) == 3600
    new = np.full_like(cut, np.nan)
    if arm == "early":
        new[:-h] = cut[h:]
    elif arm == "late":
        new[h:] = cut[:-h]
    elif arm == "smooth":
        # Avoid averaging across a dropout. Require both possible phases.
        new[:-h] = 0.5 * (cut[:-h] + cut[h:])
    else:
        raise ValueError(arm)
    return new


def run(c, arm):
    receipts = {}

    def install(cfg, g, water, tr, issue, times, hist, avail, obs):
        safe = challenge(times, obs, arm)
        if arm != "unmoved":
            sentinel = obs.copy()
            sentinel[-12:] = 1e9
            np.testing.assert_array_equal(safe, challenge(times, sentinel, arm))
        receipts.update(
            original_observations=int(np.isfinite(obs).sum()),
            used=int(np.isfinite(safe).sum()),
            offset=offset(times[-1]),
            issue=times[-1],
        )
        before = tr.mass()
        booked = tr.added
        info = research_start.initialize(
            cfg, g, water, tr, issue, times, hist, avail, safe
        )
        diff = tr.mass() - before
        err = abs(diff - (tr.added - booked)) / before
        assert err < 1e-8
        receipts.update(change=diff, error=err, fallback=info["fallback"])
        return info

    with patch.object(rt, "initialize", install):
        state, proof, obs, _ = rt.start(c)
    w, src, g, i, end, tr, clock, *_ = state
    low = float("inf")

    def audit(k, q, *_):
        nonlocal low
        for x in (q.c, q.cn, q.cp):
            assert np.isfinite(x).all()
            low = min(low, x.min())

    rr, y, _, b = rt.qd.run(w, src, g, i, end, obs, every=3, start=tr, tally=audit)
    receipts.update(rt.validate(c, state, proof, rr, y, b, low))
    with np.load(rt.HERE / (c + "-margin.npz")) as z:
        np.testing.assert_array_equal(z["t"], clock[rr])
        receipts["peak"] = abs(y - z["y"]).max()
        if arm == "unmoved":
            assert receipts["peak"] == 0
    t = clock[rr]
    if receipts["offset"] == 0 and arm not in ("lag", "unmoved"):
        with np.load(SCR / (c + "-lag.npz")) as z:
            np.testing.assert_array_equal(y, z["y"])
    np.savez_compressed(SCR / (c + "-" + arm + ".npz"), y=y, t=t)
    save(c + "-" + arm + "-timing.json", receipts)
    print(
        c,
        arm,
        receipts["used"],
        round(receipts["peak"], 2),
        receipts["residual"],
        flush=True,
    )


if __name__ == "__main__":
    c = sys.argv[1]
    os.chdir(Path(os.environ["RESEARCH"]) / "hypothesis" / c)
    for a in sys.argv[2:] or ARMS:
        run(c, a)
