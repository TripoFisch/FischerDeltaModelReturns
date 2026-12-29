"""Recover downstream axes and their uncertainties from observed velocities."""

import hashlib
import json
from datetime import datetime
from zipfile import ZipFile

import numpy as np

from fetch import MO, SITES, ST


def stamp(x):
    return int(np.datetime64(x, "m").astype(int))


def bearing(v):
    return float(np.degrees(np.arctan2(*v)) % 360)


def fit(a, e, n):
    good = np.isfinite(a + e + n)
    if good.sum() < 10:
        return None
    y = a[good]
    X = np.column_stack([e[good], n[good]])
    d = np.linalg.lstsq(X, y, rcond=None)[0]
    err = np.sqrt(np.mean((X @ d - y) ** 2))
    p = np.linalg.eigh(np.cov(X.T))[1][:, -1]
    if p @ d < 0:
        p = -p
    return {
        "n": len(y),
        "heading": bearing(d),
        "pca": bearing(p),
        "rms": err,
        "norm": np.linalg.norm(d),
        "pass_axis": bool(err <= 0.02 and abs(np.linalg.norm(d) - 1) <= 0.02),
    }


def process(z, s):
    def op(k):
        return z.open("Suisun Bay UL ADCP Data/" + s + " " + k + ".csv")

    t = np.array(
        [
            stamp(datetime.strptime(l.decode().strip(), "%d-%b-%Y %H:%M:%S")) + 480
            for l in op("Timestamp")
        ]
    )
    assert (np.diff(t) > 0).all()
    w = np.loadtxt(op("Ranges"), delimiter=",")
    assert np.allclose(np.diff(w), 0.3, atol=0.00001)
    starts = [stamp(m + "-01") for m in MO]
    use = np.logical_or.reduce([(t >= k) & (t < k + 28 * 1440) for k in starts])

    def get(k):
        with op(k) as f:
            rows = [l for i, l in enumerate(f) if use[i]]
            assert len(rows) == use.sum()
            return np.loadtxt(rows, delimiter=",")

    h = get("Water Surface")
    a, e, n = [get(k + " Velocity") for k in ["Along-Channel", "East", "North"]]
    valid = (
        (w[None, :] < 0.85 * h[:, None])
        & (h[:, None] > 0)
        & (abs(a) < 6)
        & (abs(e) < 6)
        & (abs(n) < 6)
    )
    out = {}
    for m, k in zip(MO, starts):
        ix = (t[use] >= k) & (t[use] < k + 28 * 1440)
        t0 = t[use][ix]
        v = valid[ix]
        wet = v.any(axis=1)
        r = out[m] = {"wet": int(wet.sum()), "days": 28}
        if not wet.any():
            continue
        ids = np.flatnonzero(v[wet].mean(axis=0) >= 0.90)
        span = max(np.split(ids, np.flatnonzero(np.diff(ids) > 1) + 1), key=len)
        if len(span) < 5:
            continue
        ok = v[:, span].all(axis=1)
        x, y, zv = [b[ix][ok][:, span] for b in [a, e, n]]
        full = fit(x, y, zv)
        if full is None:
            continue
        j = (t0[ok] - k) // 15
        assert np.all((t0[ok] - k) % 15 == 0)
        r["full"] = full
        r["fortnights"] = [fit(x[g], y[g], zv[g]) for g in [j < 1344, j >= 1344]]
        r["depth"] = [
            fit(x[:, g], y[:, g], zv[:, g])
            for g in [slice(None, len(span) // 2), slice((len(span) + 1) // 2, None)]
        ]
        r.update(
            n=len(j), sampled_m=len(span) * 0.3, first_m=w[span[0]], last_m=w[span[-1]]
        )
        lower = np.clip(len(span) * 0.5 - np.arange(len(span)), 0, 1) * 2 / len(span)
        pair = np.full((2688, 2), np.nan)
        pair[j] = -x @ np.column_stack([lower, lower[::-1]])
        assert np.allclose(pair[j].mean(axis=1), -x.mean(axis=1))
        np.save(ST / (s + m + ".npy"), pair)
    return out


if __name__ == "__main__":
    archive = ST.parent / "bed-observed" / "raw" / "observed.zip"
    with archive.open("rb") as f:
        assert (
            hashlib.file_digest(f, "sha256").hexdigest()
            == "3f9c2c32137b812f49538d9fb173f50ed49cdfed63a8a2e4c6eea815aa8693c1"
        )
    with ZipFile(archive) as z:
        data = {s: process(z, s) for s in SITES}
    __import__("pathlib").Path("bearing.json").write_text(
        json.dumps(data, indent=2, allow_nan=False) + "\n"
    )
