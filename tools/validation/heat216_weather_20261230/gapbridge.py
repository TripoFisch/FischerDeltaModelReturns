"""Use eligible histories despite delayed quarters without changing any observations."""

import numpy as np
from campaign import LAYOUT, TARGETS, report
from heatimpulse import infer, predict
from networklag import SITES, clip, latest, rebuild, setup, transferred
from thermfront import centre

LAGS = (2, 4)
CASES = ("admit", "repeat", "model", "impulse")
METHODS = ["channel"] + [m + str(h) for h in LAGS for m in ("local", "hold", *CASES)]


def admit(series, missing):
    """At least 20 hours in the launch window and a recent real source."""
    use = np.isfinite(series[-100:])
    assert not np.any(use[100 - missing :])
    return bool(use.sum() >= 80 and use[95 - missing : 100 - missing].any())


def relax(z, site, j, data):
    """Same estimate as rebuild, after a separate last-sample admission test."""
    temp = z[-100:]
    use = np.isfinite(temp)
    assert use.sum() >= 80
    coef = rebuild.thermal_weight(
        z, data["depth"][site], data["air"], data["solar"][site]
    )
    recent = temp[use]
    last = recent[-1]
    difference = (recent - data["warm"][:, j][use]).mean()
    air = data["base"][:, j]
    other = data["other"][:, j]
    pulse = np.clip(data["sensitivity"][:, j], 0.0, 1.0)
    old = np.clip(data["initial"][:, j], 0.0, 1.0)
    coupled = np.minimum(old, pulse)
    low = rebuild.smooth(np.column_stack([air, other]), 100)
    a = low[:, 0] - low[0, 0]
    b = low[:, 1] - low[0, 1]
    scale = a * a + (a - b) ** 2
    strength = np.divide(a * a, scale, out=np.zeros_like(a), where=scale > 0)
    daily = recent.mean() + air - low[:, 0]
    trend = daily + a * strength
    ramp = np.minimum(np.arange(1, len(air) + 1) / 100, 1.0)
    moving = last * (1 - ramp) + ramp * (air + difference * pulse)
    mixed = last * (1 - ramp) + ramp * (
        coupled * daily + (old - coupled) * trend + (1 - old) * other
    )
    point = coef * moving + (1 - coef) * mixed
    slow = rebuild.smooth(point[:, None], 100)[:, 0]
    return point + ramp * (rebuild.blurred(slow) - slow)


def fill(z, missing, warm=None):
    """Private predictors from pre-cutoff history or warm-up. No archive writes."""
    j = np.flatnonzero(np.isfinite(z))[-1]
    assert j < len(z) - missing
    if warm is not None:
        idx = j - len(z)
        assert idx >= -len(warm)
        shift = warm[-missing:] - warm[idx]
    else:
        shift = z[-missing - 96 : -96] - z[j - 96] if j >= 96 else np.zeros(missing)
    proposed = z[j] + shift
    use = np.isfinite(proposed) & (proposed >= -2) & (proposed <= 45)
    estimated = z.copy()
    estimated[-missing:] = np.where(use, proposed, z[j])
    return estimated, int((~use).sum())


def predictors(data, a, missing):
    out = {k: {} for k in CASES[:3]}
    receipt = {}
    for j, s in enumerate(SITES):
        z = a[:, TARGETS.index(s)]
        if not admit(z, missing):
            continue
        code = LAYOUT[s]["channel"]
        out["admit"][code] = relax(z, s, j, data)
        receipt[s] = {
            "n": int(np.isfinite(z[-100:]).sum()),
            "latest": int(len(z) - 1 - np.flatnonzero(np.isfinite(z))[-1]),
        }
        for k, warm in (("repeat", None), ("model", data["warm"][:, j])):
            pred, dropped = fill(z, missing, warm)
            y, ok = rebuild.estimate(pred, s, j, data)
            assert ok
            np.testing.assert_array_equal(y, relax(pred, s, j, data))
            out[k][code] = y
            receipt[s][k + "_fallback"] = dropped
    return out, receipt


def point(x, data, cut, z):
    times = x["history"]
    a = clip(times, z, cut)
    n = int((times[-1] - cut) // 900)
    assert n in (8, 16)
    donors, proof = predictors(data, a, n)
    cols = {LAYOUT[s]["channel"]: j for j, s in enumerate(TARGETS)}
    impulses = infer(x, donors["model"], cols)
    estimates = {}
    log = {}
    for j, s in enumerate(TARGETS):
        t, v = latest(times, a[:, j], cut)
        if t is None:
            continue
        peers = sorted(set(impulses) - {LAYOUT[s]["channel"]})
        y = x["temperature"][:, j]
        f = x["remaining"][:, j]
        repeat, bad = fill(a[:, j], n)
        log[s] = {"last": t, "peers": len(peers), "missing_prior": bad}
        out = {"hold": np.full_like(y, v)}
        for name in CASES[:3]:
            anchor = repeat[-1] if name == "repeat" else v
            loc, out[name] = transferred(y, anchor, f, [donors[name][i] for i in peers])
            if name == "admit":
                out["local"] = loc
        if len(peers) >= 3:
            fast = y - centre(y)
            out["impulse"], _ = predict(
                "tendency",
                [impulses[i] for i in peers],
                x["derivative"][:, j],
                x["depth"][:, j],
                fast - fast[0],
                v,
                y,
                f,
            )
        else:
            out["impulse"] = out["local"]
        estimates[s] = out
    return estimates, {"donors": proof, "targets": log, "cutoff": cut}


def compute(d):
    proof, x, data = setup(d)
    forecasts = {}
    proof["lag"] = {}
    for h in LAGS:
        cut = proof["issue"] - h * 3600
        before, meta = point(x, data, cut, x["observed"])
        poisoned = x["observed"].copy()
        poisoned[x["history"] > cut] = -1234.5
        after, again = point(x, data, cut, poisoned)
        assert again == meta and before.keys() == after.keys()
        proof["lag"][str(h)] = meta
        for s, val in before.items():
            out = forecasts.setdefault(
                s, {"channel": x["temperature"][:, TARGETS.index(s)]}
            )
            for k, p in val.items():
                np.testing.assert_array_equal(p, after[s][k])
                out[k + str(h)] = p
    return (
        {s: {k: r[k] for k in METHODS} for s, r in forecasts.items()},
        x["times"],
        proof,
    )


if __name__ == "__main__":
    report("gapbridge", METHODS, compute)
