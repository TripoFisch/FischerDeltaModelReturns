"""Issue-only upper-river forecasts. All rates are in m³/s, volumes in acre-feet."""

import numpy as np

from calibrate_orders import season, window
from orders_source import ACREFT, CACHE, DAY, H

AF = DAY / ACREFT
DAYS = np.arange(1, 15)
WAVE = 470 / 1440
FAMILY = ("spill", "relax", "pressure")
AHEAD = tuple(k + str(n) for k in ("fixed", "draw") for n in (3, 7, 14))


def day_fields(code, date):
    with np.load(CACHE / ("prediction-" + code + ".npz")) as p:
        values = {}
        for k in ("hefs", "det"):
            label = date + k
            v = p[label] if label in p else np.full((336, 10, 1), np.nan)
            # Do not credit an incomplete hour, day, tributary or member.
            values[k] = v.reshape(14, 24, 10, -1).mean(1)
    return values


def recent(x, key, n=1):
    return float(np.mean(x["recent"][key][-n:]))


def hold(x, k):
    base = x["latest"][k]
    slope = (base - x["recent"][k][-3]) / 3
    change = slope * np.minimum(DAYS, 2)
    past = (recent(x, k, 7) - base) * (1 - np.exp(-DAYS / 3))
    return {
        "hold": np.full(14, base),
        "day": np.full(14, recent(x, k)),
        "trend": base + np.clip(change, -0.5 * base, 0.5 * base),
        "recent": base + np.clip(past, -0.5 * base, 0.5 * base),
    }


def incoming(x, f):
    a = f["hefs"][:, 0]
    m = a.mean(1)
    y = hold(x, "SHA76")
    y.update(mean=m, median=np.median(a, axis=1), det=f["det"][:, 0, 0])
    for key, days in (("hold", 1), ("day", 3)):
        # An offset from issue-time flow to first predicted day is a sensitivity.
        y["align_" + key] = np.maximum(0, m + (y[key][0] - m[0]) * np.exp(-DAYS / days))
    return y


def limits(x, inflow, fit):
    """Anchor on the last admissible effective day. Shape (14, members)."""
    stage = x["prior"]["SHA94"]
    valid = np.flatnonzero(np.isfinite(stage))
    if not len(valid):
        return {
            k: np.full_like(inflow, np.nan)
            for k in ("hold", "trend", "calendar", "wet")
        }
    j = valid[-1]
    # D is the source day at 08 UTC. The last historical record is D-2 or older.
    age = int((14 - j) + x["delay"] // DAY)
    starts = x["issue"] - 4 * H
    idx = np.array([season(starts + i * DAY) for i in [-age, *DAYS]])
    ref = stage[j]
    normal = np.asarray(fit["median_curve"])[idx]
    meanlog = np.asarray(fit["log_wet"])[idx]
    baseline = ref + normal[1:] - normal[0]
    change = (ref - stage[j - 3]) / 3 if j >= 3 else np.nan
    trend = ref + change * np.minimum(age + DAYS, 7)
    # Fill the bridge with eligible hourly-derived daily means, then the latest
    # metered rate for the partially observed source day. No future releases.
    history = x["prior"]["SHA76"]
    bridge = np.r_[
        history[: j + 1], x["recent"]["SHA76"][-(age - 1) :], x["latest"]["SHA76"]
    ]
    wet0 = np.log1p(window(np.r_[np.full(13 - j, np.nan), history[: j + 1]]) / 100)
    path = np.vstack(
        [np.broadcast_to(bridge[:, None], (len(bridge), inflow.shape[1])), inflow]
    )
    prev = len(bridge)
    index = np.array([window(path[prev + i - 14 : prev + i].T) for i in DAYS])
    departure = np.log1p(index / 100) - meanlog[1:, None] - (wet0 - meanlog[0])
    wet = baseline[:, None] + fit["wetness_gain"] * departure

    def tiled(v):
        return np.broadcast_to(np.asarray(v).reshape(-1, 1), inflow.shape)

    def bound(v):
        return np.clip(v, *fit["limit_range"])

    return {
        "hold": tiled(ref),
        "trend": bound(tiled(trend)),
        "calendar": bound(tiled(baseline)),
        "wet": bound(wet),
    }


def response(x, inflow, limit, fit, selector, meter="KWK20"):
    """For retrospective discharge prediction only. The response approximates
    excess water volume across a moving horizon and is no operating rule."""
    m = inflow.shape[1]
    start = x["latest"]
    held = start[meter]
    observed = x["recent"]
    difference = np.median((observed[meter] - observed["SHA23"])[-3:])
    first = x["latest_time"]["SHA15"]
    if first is None:
        return np.full_like(inflow, np.nan)
    step = (x["issue"] + 20 * H - first) / DAY
    storage = np.full(m, start["SHA15"] + (start["SHA76"] - start["SHA23"]) * AF * step)
    current = np.full(m, held)
    simple = selector in FAMILY
    if simple:
        width = {"spill": 1, "relax": 1, "pressure": 7}[selector]
    else:
        assert selector in AHEAD
        width = int(selector[5:] if selector.startswith("fixed") else selector[4:])
    output = []
    for i in range(14):
        h = min(width, 14 - i)
        # A short residual horizon otherwise produces spurious last-day emptying.
        # Beyond the forecast, extend the mean rates and keep the last limit.
        flow = inflow[i : i + h].mean(0) + difference
        room = limit[i + h - 1] - storage
        aimed = flow - room / (AF * width)
        if selector == "relax":
            aimed = current + (aimed - current) / 3
        if simple:
            out = np.maximum(held, aimed)
        else:
            floor = min(held, fit["outlet_threshold"])
            if selector.startswith("draw"):
                # Stay near settled release while the pool is already receding.
                falling = start["SHA15"] < observed["SHA15"][-3]
                deficit = storage - limit[i + h - 1] + (flow - current) * AF * width
                damp = np.where((deficit > 0) & ~np.asarray(falling), 1.0, 1.0 / 3)
                aimed = current + damp * (aimed - current)
            out = np.maximum(
                floor,
                np.clip(aimed, current - fit["drop_p99"], current + fit["rise_p99"]),
            )
        # Keep a ledger for the inferred Shasta component and retain missing paths.
        available = storage / AF + inflow[i]
        released = np.clip(out - difference, 0, np.maximum(available, 0))
        current = np.maximum(0, released + difference)
        storage = storage + AF * (inflow[i] - released)
        assert not np.any(storage < -1e-6)
        output.append(current)
    return np.asarray(output)


def families(x, f, fit):
    mean = f["hefs"][:, 0].mean(-1, keepdims=True)
    level = limits(x, mean, fit)
    basic = {k: response(x, mean, level["hold"], fit, k)[:, 0] for k in FAMILY}
    active = {k: response(x, mean, level["wet"], fit, k)[:, 0] for k in AHEAD}
    return {
        "inflow": incoming(x, f),
        "wetness": {k: v[:, 0] for k, v in level.items()},
        "budget": {**hold(x, "KWK20"), **basic},
        "anticipation": {**hold(x, "KWK20"), **active},
    }


def distribution(x, f, fit, method):
    paths = f["hefs"][:, 0]
    limit = limits(x, paths, fit)["wet"]
    members = response(x, paths, limit, fit, method)
    initial = x["latest"]["KWK20"]
    active = abs(members - initial) > 0.05 * initial
    prob = active.mean(1)
    average = members.mean(1)
    return {
        "mean": average,
        "median": np.median(members, axis=1),
        "upper": np.quantile(members, 0.75, axis=1),
        "blend": initial + prob * (average - initial),
    }, members


def mapping(x, f, fit, method):
    mean = f["hefs"][:, 0].mean(-1, keepdims=True)
    limit = limits(x, mean, fit)["wet"]
    q = response(x, mean, limit, fit, method, "KES23")[:, 0]
    a, b = fit["river_from_release"]
    delta = np.median((x["recent"]["KWK20"] - x["recent"]["KES23"])[-3:])
    initial = x["latest"]["KWK20"] - a * x["latest"]["KES23"] - b
    return {
        "direct": q,
        "offset": np.maximum(0, q + delta),
        "fit": np.maximum(0, a * q + b + initial * np.exp(-DAYS / 7)),
    }


def delay(delta, frac):
    return (1 - frac) * delta + frac * np.r_[0, delta[:-1]]


def balance(x, f):
    h = f["hefs"].mean(-1)
    local = h[:, 2:7].sum(1)
    raw = h[:, 7] - local
    start = x["latest"]["KWK20"]
    # A full inverse filter magnifies tributary errors. Use only one forward
    # difference in the advance, with zero slope at the last day.
    advance = raw + WAVE * np.r_[np.diff(raw), 0]
    return {
        k: np.maximum(0, v)
        for k, v in {
            "residual": raw,
            "anchored": raw + (start - raw[0]),
            "advance": advance,
        }.items()
    }


def supplied(x, f, key, j):
    return {
        **hold(x, key),
        "mean": f["hefs"][:, j].mean(-1),
        "median": np.median(f["hefs"][:, j], axis=-1),
        "det": f["det"][:, j, 0],
    }


def combined(x, f, q):
    local = f["hefs"][:, 2:7].sum(1).mean(-1)
    start = x["latest"]["KWK20"]
    return {
        k: np.maximum(0, local + start + delay(q - start, r))
        for k, r in (("direct", 0.0), ("lag", WAVE), ("day_lag", 1.0))
    }
