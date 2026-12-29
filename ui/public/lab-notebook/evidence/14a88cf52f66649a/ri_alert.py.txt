"""Verify every correction on the original lower-limit weekly predictions."""

import numpy as np
from lb_limits import evidence, observed
from lb_score import estimates
from mt_predict import week

from ri_source import LB, read


def alerts(y, input_data, target, pred):
    index, _history, base, _ = input_data
    _, _, t, d, x, p = target
    earlier = index[:, None] + np.arange(-6, 1)
    forward = index[:, None] + np.arange(1, 15)
    h = np.ascontiguousarray(d[earlier].transpose(0, 2, 1, 3))
    baseline = estimates(h, x, p)
    obs = d[forward][:22, :, 5]
    dates = t[forward][:22, 6:]
    forecasts = {
        k: v[:22, 5] for k, v in baseline.items() if k in ("median", "week", "blend")
    }
    for k, v in pred.items():
        if k in ("last", "mean", "base"):
            continue
        forecasts[k] = forecasts["median"] + week(v[:22, 5] - base[:22, 5])
    dec = {k: v > 20 + 1e-10 for k, v in forecasts.items()}
    ok = np.all(np.isfinite(np.stack(list(forecasts.values()))), axis=0)
    standard = read(f"scores-{y}", LB)["sites"]["adult"]["tests"]
    ref = {k: dec[k] for k in ("median", "week", "blend")}
    table = {}
    for case in ("primary", "remove", "cold", "hot"):
        w, c, _, _ = observed(obs, 20, case)
        summary = {}
        for k, v in dec.items():
            r = evidence(ok, dates, w, c, v, ref)
            q = r["paired"]["median"]
            z = {
                name: r[name]
                for name in (
                    "hit",
                    "miss",
                    "false",
                    "possible_miss",
                    "possible_false",
                    "n",
                    "dates",
                    "warm",
                    "warm_dates",
                    "cool",
                    "unknown",
                )
            }
            z["against"] = {
                method: {name: vals["count"] for name, vals in change.items()}
                for method, change in r["paired"].items()
            }
            z["pass"] = all(q[item]["count"][1] <= 0 for item in ("miss", "false"))
            day14 = evidence(
                ok[:, -1:],
                dates[:, -1:],
                w[:, -1:],
                c[:, -1:],
                v[:, -1:],
                {label: t[:, -1:] for label, t in ref.items()},
            )
            z["day14"] = {
                name: day14[name]
                for name in ("n", "miss", "false", "warm", "cool", "unknown")
            }
            if k in ref:
                for name in ("n", "warm", "cool", "unknown", "miss", "false"):
                    assert z[name] == standard[case][k][name], (y, k, case, name)
            summary[k] = z
        table[case] = summary
    return table
