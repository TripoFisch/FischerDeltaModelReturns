"""Check archive semantics and supply-only diagnostics, without fitting to outcomes."""

import sys

import numpy as np

from issued_orders import GROUP, OPEN
from measure_orders import extract, series
from orders_source import ACREFT, DAY, H, save


def metrics(v):
    a = np.array(v)
    x = a[np.isfinite(a)]
    if not len(x):
        return None
    return {
        "n": len(x),
        "mae": float(abs(x).mean()),
        "rmse": float(np.sqrt(np.mean(x * x))),
        "bias": float(x.mean()),
        "p90": float(np.quantile(abs(x), 0.90)),
    }


def scheduled(stamps, rows):
    """An event point is treated as an effective change, never an issued plan."""
    when = np.array(sorted(rows))
    if not len(when):
        return np.full(len(stamps), np.nan)
    j = np.searchsorted(when, stamps, side="right") - 1
    v = np.array([rows[k] for k in when])
    return np.where((j >= 0) & (stamps - when[j] <= 14 * DAY), v[j], np.nan)


def audit(k):
    h, d, e, _a = series(k)
    overlap = sorted(set(h["KES23"]).intersection(h["KWK20"]))
    t = np.array(overlap)
    meter = np.array([h["KES23"][u] for u in t])
    river = np.array([h["KWK20"][u] for u in t])
    delays = [scheduled(t - i * H, e) for i in range(6)]
    samples = {
        "step": delays[0],
        "gradual": np.stack(delays).mean(0),
        "lag": scheduled(t - DAY, e),
    }
    ok = np.logical_and.reduce([np.isfinite(v) for v in samples.values()])
    residuals = {
        key: {
            "KES23": metrics((value - meter)[ok]),
            "KWK20": metrics((value - river)[ok]),
        }
        for key, value in samples.items()
    }
    lags = {}
    for shift in range(-2, 3):
        matched = np.array([h["KWK20"].get(u + shift * H, np.nan) for u in t])
        lags[str(shift)] = metrics(matched - meter)
    measured = []
    for u, (value, _stamp) in d["SHA200"].items():
        if u in d["SHA15"] and u in d["SHA94"]:
            measured.append(d["SHA15"][u][0] - d["SHA94"][u][0] - value)
    balance = []
    for t0 in d["SHA76"]:
        if (
            not all(t0 in d[key] for key in ("SHA76", "SHA23", "SHA15"))
            or t0 - DAY not in d["SHA15"]
        ):
            continue
        change = (d["SHA15"][t0][0] - d["SHA15"][t0 - DAY][0]) * ACREFT / DAY
        balance.append(change - (d["SHA76"][t0][0] - d["SHA23"][t0][0]))
    result = {
        "events": len(e),
        "meter_pairs": len(t),
        "schedule_pairs": int(ok.sum()),
        "step_errors": residuals,
        "river_minus_outlet": lags,
        "reported_excess_residual_af": metrics(measured),
        "unallocated_change_cms": metrics(balance),
    }

    detail = {}
    for date in GROUP[k]:
        x, y, _ = extract(k, date)
        current = x["latest"]["KWK20"]
        recent = x["prior"]
        margin = recent["SHA94"][-1] - x["latest"]["SHA15"]
        pulse = y["KWK20"]
        valid = np.isfinite(pulse)
        v = {
            "latest": current,
            "limit_age_h": (x["cutoff"] - x["availability"]["SHA94"]) / H,
            "room_af": float(margin) if np.isfinite(margin) else None,
            "lagged_report_af": float(recent["SHA200"][-1])
            if np.isfinite(recent["SHA200"][-1])
            else None,
            "peak": float(pulse[valid].max()) if valid.any() else None,
            "change": float(pulse[valid].mean() - current) if valid.any() else None,
        }
        detail[date] = v
    result["measured"] = detail
    print(
        k,
        len(e),
        len(t),
        int(ok.sum()),
        {
            label: [
                round(v[key]["rmse"], 2) if v[key] else None
                for key in ("KES23", "KWK20")
            ]
            for label, v in residuals.items()
        },
    )
    print(
        "river discrepancy",
        round(lags["0"]["mae"], 2),
        "balance",
        round(result["unallocated_change_cms"]["mae"], 2),
        "room-check",
        round(result["reported_excess_residual_af"]["mae"], 2),
    )
    save("release-" + k, result)


if __name__ == "__main__":
    if sys.argv[1:] == ["development"]:
        for k in OPEN:
            audit(k)
    elif sys.argv[1:] == ["challenge"]:
        from seal_orders import check

        check()
        audit("new")
    else:
        raise ValueError("Specify development or challenge")
