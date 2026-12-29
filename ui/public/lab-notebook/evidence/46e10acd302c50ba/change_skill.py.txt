"""Decompose error versus the last measurement, respecting missing intervals.

Positive product means some fraction of the simulated departure from
persistence would improve mean squared error. Never estimate forecasts
from the scores or from target-time observation masks.
"""

import numpy as np
from paired_review import HERE as HERE, read, save, get, ts, CASES


def inputs(c):
    with np.load(ts.PRIOR / (c + "-observed.npz")) as z:
        t, obs, hold, names = z["t"], z["actual"], z["hold"], z["names"].tolist()
    issue = read(ts.HERE / (c + "-control.json"))["issue"]
    assert len(set(names)) == len(names) == 43 and np.all(np.diff(t) == 900)
    assert (
        t[0] - issue == 900 and t[-1] - issue == (332 if c == "nov19" else 336) * 3600
    )
    return t, issue, obs, hold, names


def moments(x, y):
    a, b, d = np.mean(x * x), np.mean(x * y), np.mean(y * y)
    gap = a - 2 * b
    if gap == 0.0:
        category = "tie"
    elif gap < 0.0:
        category = "win"
    elif b <= 0.0:
        category = "opposed"
    else:
        category = "overshoot"
    return dict(
        energy=a,
        product=b,
        excess=gap,
        cause=category,
        hold=np.sqrt(d),
        model=np.sqrt(np.mean((x - y) ** 2)),
    )


def divide(x, labels):
    n = np.bincount(labels)
    m = np.bincount(labels, weights=x) / np.maximum(1, n)
    return m[labels]


def components(x, y, labels):
    u, v = divide(x, labels), divide(y, labels)
    out = dict(all=moments(x, y), level=moments(u, v), swing=moments(x - u, y - v))
    for k in ("energy", "product", "excess"):
        np.testing.assert_allclose(
            out["all"][k], out["level"][k] + out["swing"][k], atol=1.0e-6, rtol=1.0e-10
        )
    assert (
        abs(out["all"]["model"] ** 2 - out["all"]["hold"] ** 2 - out["all"]["excess"])
        < 1.0e-5
    )
    return out


def diagnose(arm):
    store = {}
    for c in CASES:
        t, issue, obs, hold, names = inputs(c)
        with get(c, arm) as z:
            np.testing.assert_array_equal(t, z["t"])
            y = z["y"]
        assert y.shape == obs.shape and np.isfinite(y).all()
        hrs = (t - issue) / 3600.0
        case = store[c] = {}
        for band, (lo, hi) in ts.BANDS.items():
            r = case[band] = {}
            for j, name in enumerate(names):
                ok = (hrs > lo) & (hrs <= hi) & np.isfinite(obs[:, j])
                if ok.sum() < 24 or not np.isfinite(hold[j]):
                    continue
                x = y[ok, j] - hold[j]
                a = obs[ok, j] - hold[j]
                row = r[name] = dict(withheld=2 <= j < 10, n=int(ok.sum()))
                for length in (25, 24):
                    row[str(length)] = components(
                        x, a, ((t[ok] - issue - 1) // (3600 * length)).astype(int)
                    )
    return store


def count(records):
    data = {}
    for scope in ("all", "held"):
        bands = data[scope] = {}
        for band in ts.BANDS:
            a = [
                r
                for g in records.values()
                for r in g[band].values()
                if scope == "all" or r["withheld"]
            ]
            d = bands[band] = {}
            for hours in ("25", "24"):
                rows = [r[hours] for r in a]
                result = d[hours] = {}
                for part in ("all", "level", "swing"):
                    counts = {
                        key: sum(r[part]["cause"] == key for r in rows)
                        for key in ("opposed", "overshoot", "win", "tie")
                    }
                    counts.update(
                        n=len(rows),
                        model=np.mean([r[part]["model"] for r in rows]),
                        hold=np.mean([r[part]["hold"] for r in rows]),
                    )
                    result[part] = counts
                losses = [r for r in rows if r["all"]["excess"] > 0]
                result["misses"] = dict(
                    mean_dominant=sum(
                        bool(r["level"]["excess"] > r["swing"]["excess"])
                        for r in losses
                    ),
                    level_only=sum(bool(r["swing"]["excess"] <= 0) for r in losses),
                    swing_only=sum(bool(r["level"]["excess"] <= 0) for r in losses),
                    both=sum(
                        bool(min(r["swing"]["excess"], r["level"]["excess"]) > 0)
                        for r in losses
                    ),
                )
    return data


if __name__ == "__main__":
    result = {}
    for name in ("prior", "spreadtwice"):
        details = diagnose(name)
        summary = result[name] = count(details)
        view = summary["all"]["whole"]["25"]
        print(name, view)
        if name == "prior":
            assert view["all"]["win"] == 96 and view["all"]["n"] == 231
            assert summary["held"]["whole"]["25"]["all"]["win"] == 23
        save("hold-" + name + ".json", details)
    save("hold-attribution.json", result)
