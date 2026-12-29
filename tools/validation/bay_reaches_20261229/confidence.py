"""Estimate tidal reliability entirely from earlier records."""

from gauge_predict import (
    H,
    HERE as HERE,
    N,
    SCR,
    digest,
    enabled,
    folder,
    harmonics,
    json as json,
    np,
    pd as pd,
    records,
    save,
    sites,
    starts,
    tags,
)
import gauge_predict as source

root = folder
folder = SCR / "confidence"
folder.mkdir(exist_ok=True)


def components(v, h):
    raw, tide, fit, signal, noise, off = harmonics(v, h)
    return signal, noise, tide, off


def align(b, a):
    # Orthogonal phase agreement divided by total variance.
    x = b - b.mean()
    y = a - a.mean()
    return np.clip(2 * (x @ y) / max(x @ x + y @ y, 1.0e-10), 0, 1)


def strength(s, t, k=1):
    return s * s / max(s * s + k * t * t, 1.0e-10)


def infer(v, h):
    choices = {}
    q = v[-21 * 96 :]
    if not enabled(q):
        q = v[-672:]
    s, n, p, o = components(q, h)
    w = strength(s, n)
    choices.update(
        normal=w, twice=strength(s, n, 2.0), four=strength(s, n, 4.0), square=w * w
    )
    for k, left, right in [("weekly", 7, 7), ("long", 14, 7), ("two", 14, 14)]:
        h1 = v[-96 * (left + right) : -96 * right]
        h2 = v[-96 * right :]
        c = 0.0
        m = 0.0
        if enabled(h1) and enabled(h2):
            s1, n1, t, a = components(h1, h + right * 24)
            s2, n2, t, b = components(h2, h)
            c = align(a, b)
            m = min(w, strength(s1, n1), strength(s2, n2))
        choices[k] = c * w
        choices[k + "min"] = m * c
    return choices


def assess(v, h):
    book, wt = source.project(v, h)
    weights = infer(v, h)
    z = book["hold"]
    r = {"hold": z, "mean": book["mean"]}
    past = v[-2016:] if enabled(v[-2016:]) else v[-672:]
    tide = harmonics(past, h)[1]
    for k, w in weights.items():
        r[k] = np.maximum(0.0, z + w * (tide - z))
    np.testing.assert_allclose(r["normal"], book["ratio"], atol=1e-9)
    for k in ("normal", "twice", "square"):
        for name in ("full", "quarter"):
            r[k + name] = z + weights[k] * (book[name] - z)
    return r, wt


def algebra():
    h = np.arange(1, 1345) / 4
    t = np.arange(1 - 28 * 96, 1) / 4
    pure = 90 + 15 * np.cos((2 * np.pi / 12.4206) * t)
    out = {}
    for n, y in [
        ("pure", pure),
        ("reverse", np.r_[pure[:-672], 180 - pure[-672:]]),
        ("stop", np.r_[pure[:-672], np.full(672, 90.0)]),
    ]:
        out[n] = infer(y, h)
    assert (
        out["pure"]["long"] > 0.9999
        and out["reverse"]["long"] == 0.0
        and out["stop"]["long"] < 1.0e-9
    )
    save("confidence-algebra.json", out)


def predict():
    seals = {}
    for d in starts:
        v, g, flags = records(d)
        for j, site in enumerate(sites):
            for trial in tags:
                name = d + "-" + site + "-" + trial
                end = N - 96 * (trial == "delay")
                x = v[j, :end].copy()
                if trial == "miss":
                    a = np.flatnonzero(np.isfinite(x))
                    if len(a):
                        x[a[-1]] = np.nan
                row = dict(
                    date=d,
                    site=site,
                    trial=trial,
                    end=end,
                    missing=int(np.isnan(x).sum()),
                )
                seals[name] = row
                if not enabled(x[-7 * 96 :]) or not np.isfinite(x[-12:]).any():
                    continue
                if trial == "pulse":
                    x[np.flatnonzero(np.isfinite(x))[-1]] *= 1.30
                x *= dict(gain=1.03, loss=0.97).get(trial, 1.0)
                h = np.arange(1, H + 1) / 4.0 + (N - end) / 4
                p, weight = assess(x, h)
                assert all(a.shape == (H,) and np.isfinite(a).all() for a in p.values())
                row.update(
                    weight=weight,
                    threshold=float(np.nanquantile(x[-672:], 0.75)),
                    hash={k: digest(a) for k, a in p.items()},
                    recent=enabled(x[-21 * 96 :]),
                    extended=enabled(x[-28 * 96 :]),
                )
                np.savez(folder / (name + ".npz"), **p)
    save("confidence-frozen.json", seals)


if __name__ == "__main__":
    algebra()
    predict()
