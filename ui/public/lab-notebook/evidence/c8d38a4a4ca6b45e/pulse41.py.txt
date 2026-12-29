"""Sensitivity to isolated quarter-hour changes in the earlier tide. Keep every target."""

import sys
from pathlib import Path

import numpy as np

from gaps41 import convolution
from join41 import stamp
from width41 import check
from window41 import (
    DATES,
    FORE,
    PRIOR,
    RECENT,
    SRC,
    ST,
    blocked,
    ceiling,
    content,
    guard,
    load,
    prior_wave,
    smooth,
    verify,
    write,
)

ORDER = ("joined", "interpolate", "limit", "silence", "filtered")


def derive(t, v, lag, joined, n):
    ids = len(v) - 1 + np.arange(1, len(lag) + 1) - 1440
    # All three points in every test predate the relevant forecast launch.
    middle = (v[:-2] + v[2:]) * 0.5
    tolerance = np.maximum(5.0, 0.03 * middle)
    abs_step = np.nanmedian(abs(np.diff(v[-672:])))
    limit = 6 * np.maximum(tolerance, abs_step)
    candidate = abs(v[1:-1] - middle) > limit
    flag = candidate & (abs(v[:-2] - v[2:]) <= tolerance)
    jj = np.flatnonzero(flag) + 1
    jj = jj[(jj >= ids[0] - 48) & (jj <= ids[n - 1] + 48)]
    filled = v.copy()
    robust = v.copy()
    filled[jj] = middle[jj - 1]
    robust[jj] = middle[jj - 1] + np.clip(
        v[jj] - middle[jj - 1], -limit[jj - 1], limit[jj - 1]
    )
    trust = prior_wave(v)
    residual = lag - smooth(lag)

    def echo(x):
        y = (x - smooth(x))[ids]
        return np.where(np.isfinite(y), 0.5 * trust * (y - residual), 0.0)

    raw = echo(v)
    filtered = echo(filled)
    estimated = np.stack(
        (
            raw,
            filtered,
            echo(robust),
            raw if not len(jj) else raw * 0,
            convolution(filtered, np.convolve(np.ones(7), np.ones(7)) / 49),
        )
    )
    values = ceiling(lag + estimated)
    np.testing.assert_allclose(values[0], joined, rtol=1e-12, atol=1e-7)
    return values[:, :n], ids[:n], jj, abs_step


def forecast():
    earlier = load("earlier.json")
    known = load("inputs.json")["cases"]
    stations = load("join.json")
    mix = load("mixed.json")
    book = {}
    allow = guard()
    for c in DATES:
        for cut in ("week", "actual"):
            key = c + "-" + cut
            prior = cut == "week"
            r = earlier[c] if prior else known[c]
            path = (
                ST / "cards" / (c + "-past.npz")
                if prior
                else PRIOR / "work" / (c + "-train.npz")
            )
            blocked(c, allow, [path])
            x = verify(path, r["sealed" if prior else "train"])
            p = verify(FORE / (key + ".npz"), stations[key]["hash"])
            t = r["issue"] + 900 * np.arange(-2784, 1)
            assert (
                np.array_equal(x["t"], t[-len(x["t"]) :]) and p["t"][0] == t[-1] + 900
            )
            full = np.full((len(t), 43), np.nan)
            full[-len(x["t"]) :] = x["y"]
            n = 672 if prior else len(p["t"])
            data = {"t": p["t"][:n], "point": np.full((5, n, 43), np.nan)}
            peaks = []
            counts = {}
            for j, v in enumerate(full.T):
                if SRC[j] not in stations[key]["meter"]:
                    continue
                z = p["lag"][:n, j]
                values, ids, jj, typical = derive(
                    t, v, p["lag"][:, j], p["joined"][:, j], n
                )
                data["point"][:, :, j] = values
                step = abs(np.diff(values - z, axis=1))
                peak = step.max(1)
                near = ids[int(np.argmax(step[0]))]
                window = v[near - 1 : near + 3]
                err = np.nanmax(abs(np.diff(window)), initial=0.0)
                peaks.append(
                    {
                        "site": SRC[j],
                        "max": peak.round(5).tolist(),
                        "pair_open": stamp(t[near]),
                        "pair_end": stamp(t[near + 1]),
                        "support": int(np.isfinite(window).sum()),
                        "pulse_near": bool(np.isin([near, near + 1], jj).any()),
                        "swing_over_typical": round(float(err / max(5.0, typical)), 3),
                    }
                )
                if len(jj):
                    counts[SRC[j]] = len(jj)
            if not prior and c in RECENT:
                hyd = verify(FORE / (c + "-mixed.npz"), mix[c]["hash"])
                np.testing.assert_array_equal(data["t"], hyd["t"])
                data["match"] = 0.5 * (data["point"] + hyd["hydro"])
            book[key] = {
                "hash": content(data),
                "counts": counts,
                "sites": len(peaks),
                "peaks": peaks,
            }
            np.savez(FORE / (key + "-pulse.npz"), **data)
    allow.add(Path("pulse.json").resolve())
    write("pulse.json", book)


def compare():
    check("pulse.sha256")
    earlier = load("earlier.json")
    known = load("inputs.json")["cases"]
    book = load("pulse.json")
    results = []
    for c in DATES:
        for cut in ("actual", "week"):
            key = c + "-" + cut
            raw = verify(FORE / (key + "-pulse.npz"), book[key]["hash"])
            if cut == "week":
                y = verify(ST / "cards" / (c + "-week.npz"), earlier[c]["verification"])
            else:
                y = verify(PRIOR / "proof" / (c + "-match.npz"), known[c]["target"])
            np.testing.assert_array_equal(y["t"], raw["t"])
            for site in book[key]["counts"]:
                j = SRC.index(site)
                for b, n in (
                    ("five", 480),
                    ("week" if cut == "week" else "whole", len(y["t"])),
                ):
                    x = y["y"][:n, j]
                    mask = np.isfinite(x)
                    if mask.sum() < n * 0.8:
                        continue
                    row = [c, cut, site, b]
                    for opt in ("point", "match"):
                        if opt in raw:
                            error = raw[opt][:, :n, j][:, mask] - x[mask]
                            row.append(
                                np.sqrt(np.mean(error**2, axis=1)).round(6).tolist()
                            )
                    results.append(row)
    write("pulse-check.json", {"order": ORDER, "rows": results})


if __name__ == "__main__":
    {"freeze": forecast, "score": compare}[sys.argv[1]]()
