"""Finite-time concentration versus parcel passage on the same support."""

import numpy as np
from scipy.ndimage import gaussian_filter1d

from fc_data import catalog
from fc_fetch import read, save
from fc_model import half, ideal, native
from fc_native import events
from fc_pulse import RAW
from fc_strips import shapes, unit
from fc_trace import flume

DT = 0.1
SIG = 0.5


def score(t, p, measured):
    _, times, y = measured
    assert t.max() > times[-1]
    f = unit(np.interp(t, times, y, left=0, right=0))
    q = unit(p)
    assert min(f) >= 0 and min(q) >= 0
    x, y2 = f.cumsum(), q.cumsum()
    mark = np.searchsorted(x, 0.9)
    left = np.searchsorted(x, 0.1)
    return {
        "W1": DT * np.abs(x - y2).sum(),
        "peak": t[q.argmax()] - times[np.argmax(y)],
        "sampled_peak": times[np.interp(times, t, q).argmax()] - times[np.argmax(y)],
        "centroid": t @ q - t @ f,
        "sd": np.sqrt((t - t @ q) ** 2 @ q) - np.sqrt((t - t @ f) ** 2 @ f),
        "late": x[mark] - y2[mark],
        "early": y2[left] - x[left],
        "outside": q[(t < times[0]) | (t > times[-1])].sum(),
        "p90": t[mark],
        "mean_obs": t @ f,
        "std_obs": np.sqrt((t - t @ f) ** 2 @ f),
    }


def bulk(t, L, u, D, passage=False):
    # Downstream first passage and a fixed-station concentration history
    # differ by the L / (t U) factor after area normalization.
    p = np.zeros_like(t)
    x = t[1:]
    h = np.exp(-((L - u * x) ** 2) / (4 * D * x)) / np.sqrt(4 * np.pi * D * x)
    p[1:] = h * L / x if passage else h * u
    return p


def smooth(p):
    return gaussian_filter1d(p, SIG / DT, mode="constant")


def compare(k):
    sections = catalog()
    q = sections[k]
    measured = {r[0][0]: r for r in RAW[k]}
    lengths = list(measured)
    estimates = read("coefficients")["estimates"][str(k)]
    observations = read("support")["by_distance"][str(k)]["samples"]
    rows = {}
    for i, L in enumerate(lengths):
        data = measured[L]
        t = np.arange(0, 16 * max(lengths) / q.u + 1, DT)
        cases = {}
        for method in ("parabola", "river", "storage"):
            a, info = events(q, L, method, seed=1966 + k + i)
            bins = np.rint(a / DT).astype(int)
            p = smooth(np.bincount(bins, minlength=len(t)).astype(float))
            cases[method] = score(t, p, data) | {
                "missing": info["missing"],
                "late_count": info["late"],
            }
        for method in (
            "river",
            "parabola",
            "power",
            "pockets",
            "trace",
            "matched",
            "observed",
        ):
            D = estimates[method] if method != "observed" else q.observed
            for passage in (False, True):
                pred = bulk(t, L, q.u, D, passage)
                label = method + ("_arrive" if passage else "_station")
                cases[label] = score(t, smooth(pred), data) | {
                    "grid_mass": pred.sum() * DT
                }
        rows[L] = {
            "observed_mean": observations[i]["mean"],
            "scores": cases,
            "diagnostics": {},
        }
    # Recompute sampled velocities at modest and finer grid counts.
    # A matched constant-velocity spread experiment isolates the
    # difference between native first arrivals and the observation map.
    _, eps = native(q.u, q.w, q.d, q.star)
    cases = [
        ("trace", 24, 8, False),
        ("match", 24, 8, True),
        ("trace_fine", 48, 8, False),
        ("trace_long", 24, 16, False),
        ("native", 24, 8, False),
    ]
    for method, n, period, match in cases:
        if method == "native":
            g, ce = ideal(q.u, q.w, q.d, q.star, 2 * n, eps)
        else:
            g, ce = flume(k, n, match=match), None
        for L, name, x, p, diag in shapes(
            half(g), lengths, factor=period, sigma=SIG, eps=ce
        ):
            data = measured[L]
            r = rows[L]
            label = method + "_" + name
            r["scores"][label] = score(t, np.interp(t, x, p, right=0), data)
            r["diagnostics"][label] = diag
    return rows


def overall(table):
    methods = list(next(iter(next(iter(table.values())).values()))["scores"])
    scores = {}
    for m in methods:

        def calculate(records):
            return {
                j: np.mean([abs(r[j]) for r in records])
                for j in (
                    "W1",
                    "peak",
                    "sampled_peak",
                    "centroid",
                    "sd",
                    "late",
                    "early",
                    "outside",
                )
            }

        cells = {
            k: calculate([r["scores"][m] for r in samples.values()])
            for k, samples in table.items()
        }
        scores[m] = calculate(cells.values()) | {"series": cells}
    return scores


def run():
    rows = {k: compare(k) for k in RAW}
    save("passages", rows)
    save("distributions", overall(rows))


if __name__ == "__main__":
    from fc_lock import selected

    selected()
    run()
