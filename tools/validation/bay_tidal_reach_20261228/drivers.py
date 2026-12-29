"""Separate timing, gross incoming water, and flow-weighted salt on the same clocks."""

import json

import numpy as np
from bay_franks_20261228.score import measure
from diagnosis import tidal

from replay_tide import CASES, CH, HERE, PRIOR, TARGET, WEST, save


def events(t, q):
    """A sign transition bracketed by two readings on each side, no filled gaps."""
    z = np.sign(q)
    out = []
    for i in range(2, len(q) - 1):
        if not np.isfinite(q[i - 2 : i + 2]).all() or t[i + 1] - t[i - 2] != 2700:
            continue
        if z[i - 2] == z[i - 1] and z[i] == z[i + 1] and z[i] * z[i - 1] < 0:
            tau = t[i - 1] + 900 * q[i - 1] / (q[i - 1] - q[i])
            out.append((tau, int(z[i])))
    return out


def cycle(t, obs, model):
    """Pair nearest same-direction reversals within three hours, one to one."""
    ok = np.isfinite(obs)
    good = events(t, obs)
    simulated = events(t, np.where(ok, model, np.nan))
    pairs = sorted(
        (abs(a - b), i, j)
        for i, (a, x) in enumerate(good)
        for j, (b, y) in enumerate(simulated)
        if x == y and abs(a - b) <= 10800
    )
    used = set()
    matched = set()
    diff = []
    for gap, i, j in pairs:
        if i in used or j in matched:
            continue
        used.add(i)
        matched.add(j)
        diff.append((simulated[j][0] - good[i][0]) / 60.0)
    assert diff
    x, y = obs[ok], model[ok]
    return {
        "n": int(ok.sum()),
        "observed": len(good),
        "modelled": len(simulated),
        "paired": len(diff),
        "signed_minutes": float(np.median(diff)),
        "absolute_minutes": float(np.median(np.abs(diff))),
        "agree": float(np.mean(x * y > 0)),
        "correlation": float(np.corrcoef(x, y)[0, 1]),
        "mean_observed": float(x.mean()),
        "mean_model": float(y.mean()),
        "error": measure(y - x),
        "m2": tidal(t, obs, model),
    }


def model_flows(case):
    with np.load(HERE / (case + "-ports.npz")) as z:
        flow = z["ports"]
        keys = z["keys"].tolist()
        clock = z["t"]
    meta = json.loads((HERE / (case + "-control.json")).read_bytes())
    positions = json.loads((HERE / "public-flow.json").read_bytes())
    agg = flow.sum(0)
    out = {}
    values = {}
    for ch, a, b, x, length, n in meta["stations"]:
        u = keys.index([a, ch])
        v = keys.index([b, ch])
        share = positions[str(ch)]["fraction"] if str(ch) in positions else x / length
        # Channel-positive coordinate, integrated over each five-minute step.
        qu = (flow[:, u, 2] - flow[:, u, 0]) / 300.0
        qd = (flow[:, v, 0] - flow[:, v, 2]) / 300.0
        q = qu * (1 - share) + qd * share
        values[ch] = np.interp(clock[2::3], clock - 150, q)
        out[ch] = {
            "up_m3": agg[u, 2],
            "down_m3": agg[v, 2],
            "up_ec": agg[u, 3] / agg[u, 2],
            "down_ec": agg[v, 3] / agg[v, 2],
            "up_depart": agg[u, 1] / agg[u, 0],
            "down_depart": agg[v, 1] / agg[v, 0],
            "water_net": float(q.mean()),
            "channels": {},
        }
        for i, (node, c) in enumerate(keys):
            if node in (a, b):
                vol = agg[i, 0]
                out[ch]["channels"][c] = [node, vol, agg[i, 1] / vol if vol else None]
    return clock[2::3], values, out


def review(case):
    t, series, supply = model_flows(case)
    discharge = {}
    salt = {}
    with np.load(HERE / (case + "-usgs.npz")) as obs:
        np.testing.assert_array_equal(t, obs["t"])
        for c, q in zip(obs["keys"].tolist(), obs["flow"].T, strict=True):
            discharge[c] = cycle(t, q, series[c])
    with (
        np.load(PRIOR / (case + "-observed.npz")) as obs,
        np.load(WEST / (case + "-bounded.npz")) as check,
    ):
        np.testing.assert_array_equal(obs["t"], t)
        for c in CH:
            i = obs["names"].tolist().index(TARGET[c])
            y = obs["actual"][:, i]
            pred = check["y"][:, i]
            ok = np.isfinite(y)
            if ok.sum() < 24:
                continue
            r = salt[c] = {
                "raw": measure((pred - y)[ok]),
                "m2": tidal(t, y, pred),
                "mean_observed": float(y[ok].mean()),
                "mean_model": float(pred[ok].mean()),
            }
            for direction, sgn in [("positive", 1), ("negative", -1)]:
                include = (series[c] * sgn > 0) & ok
                r[direction] = measure((pred - y)[include])
    return {"flow": discharge, "salt": salt, "ports": supply}


if __name__ == "__main__":
    import sys

    all_runs = {c: review(c) for c in CASES}
    save("timing.json", all_runs, "--check" in sys.argv)
    for c in CH:
        for k, a in all_runs.items():
            r = a["flow"].get(c)
            s = a["salt"].get(c)
            p = a["ports"][c]
            print(
                k,
                c,
                "flow",
                (
                    [
                        round(r[v], 2)
                        for v in (
                            "correlation",
                            "signed_minutes",
                            "absolute_minutes",
                            "mean_observed",
                            "mean_model",
                        )
                    ]
                    + [round(r["m2"][v]) for v in ("observed", "model")]
                )
                if r
                else "-",
                "EC",
                [round(s["m2"][v], 1) for v in ("observed", "model", "delay", "bias")]
                if s and s["m2"]
                else "-",
                "arrive",
                [round(p[a]) for a in ("up_ec", "down_ec")],
            )
