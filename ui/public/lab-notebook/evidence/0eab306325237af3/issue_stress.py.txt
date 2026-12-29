"""Challenge only the information known at launch."""

from pathlib import Path
import os, sys, json
from unittest.mock import patch
import numpy as np
import clock_trial_bay as base
from sherman import SCR, save

ARMS = (
    "halfstall",
    "longstall",
    "hourly",
    "halfhour",
    "weighted",
    "calhigh",
    "callow",
    "lastgap",
)


def censor(t, raw, key):
    assert np.all(np.diff(t) == 300)
    values = raw.copy()
    if key in ("halfstall", "longstall"):
        values[-(6 if key == "halfstall" else 24) :] = np.nan
    elif key in ("hourly", "halfhour"):
        values[(t - t[-1]) % (3600 if key == "hourly" else 1800) != 0] = np.nan
    elif key in ("calhigh", "callow"):
        values *= 1.03 if key == "calhigh" else 0.97
    elif key == "lastgap":
        for x in values.T:
            idx = np.where(np.isfinite(x))[0]
            if len(idx):
                x[idx[-1]] = np.nan
    elif key == "weighted":
        for x in values.T:
            recent = np.flatnonzero(np.isfinite(x[-13:]))
            if len(recent) >= 3:
                a = x[-13:][recent]
                # A recency weighted median. Preserve the last original label.
                wt = np.exp2((recent - recent[-1]) / 6)
                order = np.argsort(a)
                j = np.searchsorted(np.cumsum(wt[order]), wt.sum() / 2)
                x[-13:][recent[-1]] = a[order[j]]
    else:
        raise ValueError(key)
    return values


def launch(c, key):
    # Use the earlier charge accounting and validator with a neutral label.
    details = {}

    def transform(t, raw, policy):
        assert policy == "unmoved"
        y = censor(t, raw, key)
        assert y.shape == raw.shape and len(y) == len(t)
        if key in ("halfstall", "longstall"):
            a = raw.copy()
            a[-(6 if key == "halfstall" else 24) :] = 1e8
            np.testing.assert_array_equal(censor(t, a, key), y)

        def latest(series):
            d = []
            for col in series.T:
                x = col[np.isfinite(col)]
                d.append(float(x[-1]) if len(x) else None)
            return d

        details.update(
            known=latest(raw),
            updated=latest(y),
            changes=int(np.sum(~np.isclose(raw, y, equal_nan=True))),
        )
        return y

    from replay_tide import start, qd, validate, HERE
    import research_start

    def update(cfg, g, water, tr, issue, times, hist, avail, obs):
        safe = transform(times, obs, "unmoved")
        before, book = tr.mass(), tr.added
        info = research_start.initialize(
            cfg, g, water, tr, issue, times, hist, avail, safe
        )
        err = abs(tr.mass() - before - (tr.added - book)) / before
        assert err < 1e-8
        details.update(
            used=int(np.isfinite(safe).sum()), error=err, fallback=info["fallback"]
        )
        return info

    with patch.object(base.rt, "initialize", update):
        state, proof, obs, _ = start(c)
    w, src, g, i, end, tr, clock, *_ = state
    low = float("inf")

    def audit(k, obj, *_):
        nonlocal low
        for z in (obj.c, obj.cn, obj.cp):
            assert np.isfinite(z).all()
            low = min(low, z.min())

    rr, y, _, b = qd.run(w, src, g, i, end, obs, every=3, start=tr, tally=audit)
    details.update(validate(c, state, proof, rr, y, b, low))
    with np.load(HERE / (c + "-margin.npz")) as z:
        np.testing.assert_array_equal(z["t"], clock[rr])
        details["peak"] = np.max(abs(z["y"] - y))
    np.savez_compressed(SCR / (c + "-" + key + ".npz"), y=y, t=clock[rr])
    print(c, key, details["peak"], flush=True)
    save(c + "-" + key + "-trial.json", details)


if __name__ == "__main__":
    case = sys.argv[1]
    os.chdir(Path(os.environ["RESEARCH"]) / "hypothesis" / case)
    for arm in sys.argv[2:] or ARMS:
        launch(case, arm)
