"""Check the contribution from a previous cycle under intermittent support."""

import csv
import sys
from pathlib import Path

import numpy as np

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


def convolution(x, weights):
    size = len(weights) // 2
    y = np.pad(x, (size, len(weights) - 1 - size), mode="edge")
    return np.convolve(y, weights[::-1], "valid")


def compare(t, x, s, stress):
    p = s["lag"]
    old = x - smooth(x)
    ids = np.arange(1, len(p) + 1) - 1440 + len(t) - 1
    assert ids.max() + 48 < len(x)
    z = old[ids]
    wave = p - smooth(p)
    if stress:
        z[np.arange(len(z)) % 100 < 4] = np.nan
    yes = np.isfinite(z)
    change = np.where(yes, 0.5 * prior_wave(x) * (z - wave), 0.0)
    if not stress:
        np.testing.assert_allclose(
            ceiling(p + change), s["joined"], atol=1e-7, rtol=1e-12
        )

    def taper(half):
        # At a missing sample and the nearest supported quarter use zero.
        ids = np.arange(len(yes))
        passed = np.maximum.accumulate(np.where(~yes, ids, -half - 1))
        next_good = np.minimum.accumulate(np.where(~yes, ids, len(yes) + half)[::-1])[
            ::-1
        ]
        w = np.clip((np.minimum(ids - passed, next_good - ids) - 1) / half, 0, 1)
        return 0.5 * (1 - np.cos(np.pi * w)) * change

    w = np.convolve(np.ones(7), np.ones(7)) / 49
    period = np.arange(-50, 50) * 2 * np.pi / 100
    harmonic = (np.cos(period) + np.cos(2 * period)) / 50
    estimate = [
        change,
        taper(8),
        taper(24),
        convolution(change, w),
        convolution(change, harmonic),
    ]
    return np.stack([ceiling(p + y) for y in estimate])


def make():
    check("join.sha256")
    cases = load("inputs.json")["cases"]
    earlier = load("earlier.json")
    old = load("join.json")
    mixed = load("mixed.json")
    hashes = {}
    allow = guard()
    for c in DATES:
        for shifted in (True, False):
            key = c + ("-week" if shifted else "-actual")
            r = earlier[c] if shifted else cases[c]
            hist = (
                ST / "cards" / (c + "-past.npz")
                if shifted
                else PRIOR / "work" / (c + "-train.npz")
            )
            blocked(c, allow, [hist])
            try:
                with (ST / "cards" / (c + "-week.npz")).open("rb"):
                    pass
            except PermissionError as exc:
                assert str(exc) == "blocked input"
            else:
                raise AssertionError("label accessible")
            record = verify(hist, r["sealed" if shifted else "train"])
            q = verify(FORE / (key + ".npz"), old[key]["hash"])
            t = r["issue"] + 900 * np.arange(-2784, 1)
            assert np.array_equal(record["t"], t[-len(record["t"]) :])
            assert q["t"][0] == t[-1] + 900
            values = np.full((len(t), 43), np.nan)
            values[-len(record["t"]) :] = record["y"]
            n = 672 if shifted else len(q["t"])
            out = {
                "t": q["t"][:n],
                "y": np.full((2, 5, n, 43), np.nan),
                "peaks": np.zeros((2, 43, 10)),
            }
            for j in range(43):
                if not np.isfinite(q["lag"][0, j]):
                    continue
                for z in (0, 1):
                    v = {k: q[k][:, j] for k in ("lag", "joined")}
                    x = compare(t, values[:, j], v, z)
                    out["y"][z, :, :, j] = x[:, :n]
                    # Include only changes in the forecast segment under test.
                    flag = np.isfinite(
                        (values[:, j] - smooth(values[:, j]))[
                            np.arange(1, n + 1) - 1440 + len(t) - 1
                        ]
                    )
                    if z:
                        flag[np.arange(n) % 100 < 4] = False
                    delta = abs(np.diff(x[:, :n] - v["lag"][:n], axis=1))
                    peak = np.max(delta[:, np.diff(flag)], axis=1, initial=0)
                    total = np.max(delta, axis=1)
                    out["peaks"][z, j] = np.column_stack([peak, total]).ravel()
            if not shifted and c in RECENT:
                h = verify(FORE / (c + "-mixed.npz"), mixed[c]["hash"])
                np.testing.assert_array_equal(out["t"], h["t"])
                out["pair"] = 0.5 * (out["y"][0] + h["hydro"])
            hashes[key] = content(out)
            np.savez(FORE / (key + "-gaps.npz"), **out)
    allow.add(Path("gaps.json").resolve())
    write("gaps.json", hashes)


def score():
    check("gaps.sha256")
    cases = load("inputs.json")["cases"]
    earlier = load("earlier.json")
    hashes = load("gaps.json")
    controls = ("joined", "two", "six", "tri", "wave")
    fields = [
        k for prefix in ("", "stress_", "mix_") for k in [prefix + v for v in controls]
    ]
    with (
        open("gaps.csv", "w", newline="") as f,
        open("jumps.csv", "w", newline="") as w,
    ):
        table = csv.writer(f, lineterminator="\n")
        marks = csv.writer(w, lineterminator="\n")
        table.writerow(["case", "cut", "station", "band", *fields])
        marks.writerow(
            [
                "case",
                "cut",
                "stress",
                "station",
                *[v + "_" + key for v in controls for key in ("edge", "peak")],
            ]
        )
        for c in DATES:
            for cut in ("week", "actual"):
                code = c + "-" + cut
                z = verify(FORE / (code + "-gaps.npz"), hashes[code])
                if cut == "week":
                    y = verify(
                        ST / "cards" / (c + "-week.npz"), earlier[c]["verification"]
                    )
                    all_band = "week"
                else:
                    y = verify(PRIOR / "proof" / (c + "-match.npz"), cases[c]["target"])
                    all_band = "whole"
                np.testing.assert_array_equal(y["t"], z["t"])
                for j, site in enumerate(SRC):
                    if not np.isfinite(z["y"][0, 0, 0, j]):
                        continue
                    for stress in (0, 1):
                        marks.writerow(
                            [c, cut, stress, site, *z["peaks"][stress, j].round(3)]
                        )
                    for name, n in (("five", 480), (all_band, len(y["t"]))):
                        obs = y["y"][:n, j]
                        mask = np.isfinite(obs)
                        if mask.sum() < n * 0.8:
                            continue
                        details = []
                        for variant in (z["y"][0], z["y"][1], z.get("pair")):
                            if variant is None:
                                details.extend([""] * len(controls))
                                continue
                            err = variant[:, :n, j][:, mask] - obs[mask]
                            details.extend(np.sqrt(np.mean(err**2, axis=1)).round(6))
                        table.writerow([c, cut, site, name, *details])


if __name__ == "__main__":
    {"predict": make, "score": score}[sys.argv[1]]()
