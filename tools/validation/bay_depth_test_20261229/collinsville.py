"""Development-only temporal alignment and spatial residual diagnostics."""

import numpy as np
from admittance import astronomy
from paths import topology
from propagation import links

from frozen import history, load_base
from launches import DEV, read, save
from score import BANDS, labels, load, timestamp


def rms(x):
    return float(np.sqrt(np.mean(x * x)))


def energy(t, x, y, window):
    ok = window & np.isfinite(y)
    n = int(ok.sum())
    if n < 24:
        return {"n": n}
    idx = np.flatnonzero(ok)
    e = x[idx] - y[idx]
    g = (idx - np.flatnonzero(window)[0]) // 100
    cnt = np.bincount(g)
    mu = np.bincount(g, weights=e) / np.maximum(cnt, 1)
    slow = float(mu @ np.multiply(mu, cnt))
    tide = float((e - mu[g]) @ (e - mu[g]))
    ss = float(e @ e)
    assert np.isclose(slow + tide, ss)
    series = [{"n": int(m), "bias": float(b) if m else None} for b, m in zip(mu, cnt)]
    report = {
        "n": n,
        "rms": rms(e),
        "bias": float(e.mean()),
        "block": float(np.sqrt(slow / n)),
        "slow": slow / ss if ss else None,
        "fast": float(np.sqrt(tide / n)),
        "blocks": series,
        "rescale": [rms(x[idx] - k * y[idx]) for k in (0.97, 1.03)],
    }
    # Estimate angular difference by simultaneous daily, twice-daily and linear fit.
    b = astronomy(t[idx])
    X = np.column_stack([np.ones(n), (t[idx] - t[idx[0]]) / 86400.0, b.real, b.imag])
    a, _, rank, _ = np.linalg.lstsq(X, np.column_stack([x[idx], y[idx]]), rcond=None)
    if rank == 6:
        z = a[2:4] - 1j * a[4:]
        report["tidal"] = {
            "slope_per_day": a[1].tolist(),
            "daily_late_min": float(
                np.angle(z[0, 0] * z[0, 1].conj()) * 24.841202 * 60.0 / (2 * np.pi)
            ),
            "twice_late_min": float(
                np.angle(z[1, 0] * z[1, 1].conj()) * 12.420601 * 60.0 / (2 * np.pi)
            ),
            "daily_rms": (b[:, 0, None] * z[0]).real.std(0).tolist(),
            "twice_rms": (b[:, 1, None] * z[1]).real.std(0).tolist(),
        }
    rows = np.flatnonzero(window)
    k = idx[(idx >= rows[0] + 12) & (idx <= rows[-1] - 12)]
    if len(k):
        err = np.array([rms(x[k + d] - y[k]) for d in range(-12, 13)])
        report["sweep"] = {
            "n": len(k),
            "zero": float(err[12]),
            "best": float(err.min()),
            "minutes": int(15 * (np.argmin(err) - 12)),
        }
    i = idx[(idx > rows[0]) & (idx < rows[-1])]
    i = i[np.isfinite(y[i - 1] + y[i + 1])]
    if len(i):
        report["clock"] = {
            "n": len(i),
            "scores": [rms(x[i] - y[i + d]) for d in (-1, 0, 1)],
        }
    return report


def main():
    tags = ["base", "fade", "main", "point"]
    core = [5, 6, 8, 11, 17]
    result = {}
    graph, meta = topology()
    old = {
        (r["case"], r["index"], r["band"]): r
        for r in read("transfer.json")["rows"]
        if r["case"] in DEV
    }
    for c in DEV:
        p = load(c, "nominal")
        target = timestamp(c)
        receipt = read("launches.json")["receipts"][c]
        t, prior, _ = history(c, receipt, 0)
        eligible = read("meter.json")["cases"][c]["nominal"]["metadata"]["eligible"]
        groups, values = links(t, prior, load_base(c, receipt), eligible)
        neighbors = [
            g[6] for tag, g in groups.items() if tag in ("saline", "reverse") and 6 in g
        ]
        y, _hold, names = labels(c)
        h = np.arange(1, len(y) + 1) / 4.0
        out = {}
        for j in sorted(set(core + [r["donor"] for r in neighbors])):
            site = meta["stations"][j]
            out[site] = {
                "name": names[j],
                "index": j,
                "initial_shift": float(values[0][j]),
                "prior_amplitude": float(values[5][j]),
                "km_to_CSE": graph[site]["CSE"]["m"] / 1000.0 if j != 6 else 0.0,
                "scores": {},
            }
            for band, (lo, hi) in BANDS.items():
                if band == "d14":
                    continue
                window = (h > lo) & (h <= hi)
                rec = {}
                for label in tags:
                    if not np.isfinite(p[label][:, j]).all():
                        continue
                    v = energy(target, p[label][:, j], y[:, j], window)
                    if v["n"] >= 24:
                        np.testing.assert_allclose(
                            v["rms"], old[c, j, band]["rms"][label], atol=0.0001
                        )
                    rec[label] = v
                out[site]["scores"][band] = rec
        result[c] = {"stations": out, "neighbors": neighbors}
    save("collinsville", result)


if __name__ == "__main__":
    main()
