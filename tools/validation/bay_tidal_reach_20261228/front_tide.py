"""Use the thermal study's estimator on paired, pre-issue EC discrepancies."""

from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from fdmr_plugins.transport import salt_restart

from morgan_front import front
from replay_tide import HERE, start


def trend(case, scale=1.0):
    result = {}
    with np.load(HERE / (case + "-past.npz")) as z:
        t = z["t"]
        assert len(t) == 865 and np.all(np.diff(t) == 300)
        stop = int(t[-1])
        for c, obs, model in zip(
            z["keys"].tolist(), z["obs"].T, z["model"].T, strict=True
        ):
            if c in (117, 229):
                obs = obs * scale
            pairs = [
                (int(x), float(y))
                for x, y in zip(t, obs, strict=True)
                if np.isfinite(y)
            ]
            r = salt_restart.innovation(t[-301:], model[-301:], pairs)
            if "difference" not in r:
                continue
            # One mean residual per trailing hour. Missing hours have no weight.
            y = np.where(obs > 0, obs - model, np.nan)[1:].reshape(72, 12)
            tk = t[1:].reshape(72, 12)
            hourly = {}
            for u, v in zip(tk, y, strict=True):
                ok = np.isfinite(v)
                if ok.any():
                    hourly[int(u[ok].mean())] = float(v[ok].mean())
            clock = {"last": max(hourly), "anomaly": r["difference"]}
            result[c] = front(clock, stop, hourly, SimpleNamespace(H=3600))
            result[c].update(hours=len(hourly), original=r["difference"])
    return result


def start_front(case):
    levels = trend(case)
    original = salt_restart._stretch_report

    def estimate(g, t, h, station, obs):
        r = original(g, t, h, station, obs)
        k = station["channel"]
        if k in (90, 229) and "difference" in r:
            assert levels[k]["original"] == r["difference"]
            r["difference"] = levels[k]["amplitude"]
        return r

    with patch.object(salt_restart, "_stretch_report", estimate):
        out = start(case)
    active = any("added" in x for x in out[3]["river"]["gauges"])
    return out, {"active": active, "levels": levels}
