"""Inspect full trigger support and causal responses to committed flow changes."""

import sys

import numpy as np

from gridley_history import change, hourly
from gridley_issued import groups
from gridley_metrics import event, point
from gridley_release import LAGS, LEADS, line
from gridley_sources import ROOT, VAL, H, read, save


def section():
    z = read("tributary_measurements", VAL / "river_budget/inputs")["stations"][
        "gridley_historical"
    ]
    t, q, a = np.asarray(z["measurements"]).T
    assert np.all(t < 915148800) and len(q) == 104 and np.all(q > 0) and np.all(a > 0)
    b, log_a = np.polyfit(np.log(q), np.log(a), 1)
    assert 0 < b < 1
    length = read("feather", ROOT / "regions/sf-bay-delta")["gauges_m"]["GRL"]
    return {
        "power": float(b),
        "scale": float(np.exp(log_a)),
        "length_m": length,
        "n": len(q),
        "flow_bounds": [q.min(), q.max()],
        "earliest": int(t.min()),
        "latest": int(t.max()),
    }


def celerity_delay(a, b, fit):
    # The finite step travels at delta Q / delta A. For an infinitesimal
    # step this tends to the derivative of Q with respect to A.
    z = fit["power"]
    x = np.maximum(1.0e-6, a)
    y = np.maximum(1.0e-6, b)
    inverse = np.divide(
        y**z - x**z, y - x, out=z * x ** (z - 1.0), where=abs(x - y) > 1.0e-5
    )
    return inverse * fit["scale"] * fit["length_m"] / H


def packet(center):
    # Integrate continuous center times by linear shifts of the three bins.
    # No truncated weight may leave the 1–12 hour support.
    c = np.clip(center, 2.0, 11.0)[..., None]
    out = sum(
        weight * np.maximum(0.0, 1.0 - abs(LAGS - c - shift))
        for weight, shift in ((0.25, -1.0), (0.5, 0.0), (0.25, 1.0))
    )
    assert np.all(out >= 0) and np.max(abs(out.sum(-1) - 1.0)) < 1.0e-12
    return out


def kinetic(previous, current, d):
    center = celerity_delay(previous, current, d)
    fixed = packet(np.full_like(previous, 3.0))
    moving = packet(center)
    measured = read("kernels")["weights"]["fitted"]["values"]
    large = change(previous, current) != 0
    mixed = np.where(large[..., None], fixed, np.array(measured))
    return {"fixed": fixed, "kinematic": moving, "amplitude": mixed}, center


def linear_checks(d):
    summary = {}
    for name, r in (
        ("up", [40.0, 225.0]),
        ("down", [225.0, 40.0]),
        ("impulse", [40.0, 225.0, 40.0]),
        ("sequence", [40.0, 90.0, 170.0, 50.0, 40.0, 200.0]),
        ("steady", [220.0, 220.0]),
    ):
        v = np.array(r)
        weights, _ = kinetic(v[:-1], v[1:], d)
        for key, w in weights.items():
            response = np.zeros(len(v) + len(LAGS))
            for j, delta in enumerate(np.diff(v)):
                response[j + LAGS] += w[j] * delta
            gap = abs(np.sum(response) - (v[-1] - v[0]))
            assert gap < 1.0e-9 and np.max(abs(np.sum(w, axis=1) - 1.0)) < 1.0e-10
            water = v[0] + np.cumsum(response)
            # A pulse can distort in time under varying celerity. Report
            # volume relative to a held baseline separately.
            error = (
                np.sum(water[-1:] - v[0])
                if name != "impulse"
                else np.sum(water - v[0]) - np.sum(v - v[0])
            )
            if name == "impulse":
                assert abs(error) < 1.0e-9
            summary[name + "-" + key] = {
                "step_gap_m3_s": gap,
                "impulse_volume_gap_m3": error * H if name == "impulse" else None,
                "mean_delay_h": np.mean(w @ LAGS),
                "minimum_flow": np.min(water),
            }
    return summary


def trigger_coverage(t, r, g):
    i = np.where(change(r[:-1], r[1:]) != 0)[0] + 1
    result = {
        "triggers": len(i),
        "runs": int(np.sum(np.diff(i, prepend=-20) > 1)),
        "groups_24h": int(np.sum(np.diff(i, prepend=-48) > 24)),
        "no_current_discharge": int((~np.isfinite(g[i])).sum()),
        "leads": {},
    }
    for h in LEADS:
        k = i[(i + 1 + h) < len(t)]
        mask = np.isfinite(g[k]) & np.isfinite(g[k + 1 + h])
        table = {}
        for delay in (2, 3, 4):
            old = k - delay
            ix = k + np.minimum(0, 1 + h - delay)
            take = mask & (old >= 0) & np.isfinite(r[old]) & np.isfinite(r[ix])
            start = g[k][take]
            y = g[k + 1 + h][take]
            f = start + r[ix][take] - r[old][take]
            table[delay] = {
                "matched": int(take.sum()),
                "hold": point(start - y),
                "route": point(f - y),
                "events": event(y, f, start),
            }
        result["leads"][h] = {
            "beyond_window": len(i) - len(k),
            "no_measured_target": int((~np.isfinite(g[k + 1 + h])).sum()),
            "measured_pair": int(mask.sum()),
            "translation": table,
        }
    return result


def row(y, base, forecasts, take):
    scores = {}
    joint = take & np.isfinite(y) & np.isfinite(base)
    for pred in forecasts.values():
        joint &= np.isfinite(pred)
    z = y[joint]
    for name, pred in forecasts.items():
        v = pred[joint]
        scores[name] = {**point(v - z), "events": event(z, v, base[joint])}
    return scores


def remaining(pred, g, expected):
    delta = pred - g
    return g + np.sign(delta) * np.clip(
        (expected - g) * np.sign(delta), 0.0, abs(delta)
    )


def analyze(group, d, by_lead=False):
    t, q, _, u = hourly(group)
    r = line(t, q, u, "THA85")
    g = line(t, q, u, "GRL20")
    coverage = trigger_coverage(t, r, g)
    pulses = np.where(change(r[:-1], r[1:]) != 0)[0] + 1
    index = (
        np.cumsum(np.diff(pulses, prepend=-48) > 24) if len(pulses) else np.array([])
    )
    blocks = [pulses[index == j] for j in np.unique(index)]
    groups = [
        {
            "start": int(t[b[0]]),
            "last": int(t[b[-1]]),
            "triggers": len(b),
            "max_step": np.max(abs(r[b] - r[b - 1])),
        }
        for b in blocks
    ]
    # Predictor inputs must be on or before the last known release hour.
    i = np.arange(30, len(t) - (1 if by_lead else max(LEADS)) - 1)
    # Late short leads stay eligible even when day one is unavailable.
    if by_lead:
        g = np.pad(g, (0, max(LEADS)), constant_values=np.nan)
    valid = np.isfinite(g[i]) & np.isfinite(r[i[:, None] - np.arange(13)]).all(1)
    i = i[valid]
    prior = i[:, None] - np.arange(4, 28)
    old = g[prior] - r[prior - 3]
    offset = np.array(
        [np.nanmedian(v) if np.isfinite(v).sum() >= 6 else 0.0 for v in old]
    )
    age = np.arange(12)
    previous = r[i[:, None] - age - 1]
    current = r[i[:, None] - age]
    delta = current - previous
    methods, delay = kinetic(previous, current, d)
    flags = change(r[i - 1], r[i]) != 0
    base = g[i]
    table = {}
    leave = {}
    negative = {}
    for h in LEADS:
        y = g[i + h + 1]
        fixed = r[i + min(0, h + 1 - 3)]
        sharp = base + fixed - r[i - 3]
        expected = fixed + offset
        forecasts = {
            "hold": base,
            "three": sharp,
            "remaining": remaining(sharp, base, expected),
            "recenter": sharp + (expected - sharp) * (1.0 - np.exp(-(h + 1) / 3.0)),
        }
        arrived = (LAGS > age[:, None]) & (LAGS <= age[:, None] + h + 1)
        for method, weights in methods.items():
            transfer = np.sum(weights * arrived, axis=2)
            pred = base + np.sum(delta * transfer, axis=1)
            forecasts[method] = pred
            forecasts["residual_" + method] = remaining(pred, base, expected)
        for k in list(forecasts):
            if k == "hold":
                continue
            negative[k + "_" + str(h)] = int((forecasts[k] < 0).sum())
            forecasts[k] = np.maximum(forecasts[k], 0.0)
            forecasts[k + "_only"] = np.where(flags, forecasts[k], base)
        table[h] = {
            name: row(y, base, forecasts, take)
            for name, take in [
                ("pulse", flags),
                ("quiet", ~flags),
                ("all", np.ones(len(i), bool)),
            ]
        }
        if h in (3, 6):
            leave[h] = []
            for ids in blocks:
                mask = flags & ~np.isin(i, ids)
                m = row(y, base, forecasts, mask)
                leave[h].append(
                    {
                        k: {j: v[j] for j in ("n", "rmse", "mae") if j in v}
                        for k, v in m.items()
                        if "_only" not in k
                    }
                )
    return {
        "coverage": coverage,
        "cases": groups,
        "eligible": len(i),
        "pulse_eligible": int(flags.sum()),
        "delay_h": np.quantile(delay, [0.01, 0.5, 0.99]).tolist(),
        "outside_delay_support": int(
            ((delay[:, 0] < 2.0) | (delay[:, 0] > 11.0)).sum()
        ),
        "floored": negative,
        "leave_group_out": leave,
        "leads": table,
    }


def main(mode):
    d = section()
    if mode == "open":
        save("response-checks", {"geometry": d, "limits": linear_checks(d)})
    for key in groups(mode):
        v = analyze(key, d)
        save("packet-" + key, v)
        print(
            key,
            v["coverage"]["triggers"],
            v["pulse_eligible"],
            {
                k: round(float(x["rmse"]), 2)
                for k, x in v["leads"][3]["pulse"].items()
                if x["n"] and "_only" not in k
            },
        )


if __name__ == "__main__":
    main(sys.argv[1])
