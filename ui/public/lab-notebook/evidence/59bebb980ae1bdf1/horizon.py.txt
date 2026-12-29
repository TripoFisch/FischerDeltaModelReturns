"""Bring back the long harmonic estimate as the initial condition loses influence."""

import sys
from pathlib import Path

import numpy as np

from catalog import EARLY, LATER, TRACE, content, read, save
from freeze import guard
from review import LEADS, compact, forecast, measured, score

BASIC = [24, 25.81934, 12, 12.4206]
DETAIL = [
    12.4206012,
    12.0,
    12.6583475,
    23.93447,
    25.81934,
    26.86835,
    6.2103006,
    1 / (1 / 12.4206012 + 1 / 12),
    4.1402004,
]


def enabled(x):
    return np.isfinite(x).sum() >= 0.9 * len(x) and np.isfinite(x[-100:]).sum() >= 90


def harmonics(v, h, p):
    def basis(z):
        phase = 2 * np.pi * np.outer(z, 1 / np.asarray(p))
        return np.c_[np.cos(phase), np.sin(phase)]

    ok = np.isfinite(v)
    t = np.arange(1 - len(v), 1) / 4
    a = basis(t[ok])
    a = a - a.mean(axis=0)
    y = v[ok]
    b, _, rank, _ = np.linalg.lstsq(a, y - y.mean(), rcond=None)
    assert rank == a.shape[1]
    fit = a @ b + y.mean()
    signal = np.std(fit)
    residual = np.std(y - fit)
    w = signal**2 / max(1.0e-10, signal**2 + residual**2)
    return np.maximum(0.0, np.nanmean(v[-100:]) + basis(h) @ b), w


def long(x, h):
    basic, w = harmonics(x[-2016:] if enabled(x[-2016:]) else x[-672:], h, BASIC)
    high = harmonics(x[-2688:], h, DETAIL)[0] if enabled(x[-2688:]) else basic
    hold = x[np.isfinite(x)][-1]
    return hold + w * (high - hold)


def prepare(c, cases, permit, seals):
    d = list(cases[c]["earlier_targets"])
    assert len(d) == 1 and cases[d[0]]["end"] + 14 * 86400 == cases[c]["end"]
    permit.clear()
    chunks = []
    for k in d + [c]:
        path = EARLY / f"{k}.npz"
        permit.add(path)
        with np.load(path) as z:
            v = dict(z)
        assert content(v) == cases[k]["train"]
        chunks.append(v)
    for path in (LATER / f"{c}.npz", Path("comparison.json"), Path("review.json")):
        try:
            with path.open("rb"):
                pass
        except PermissionError as ex:
            assert str(ex) == "blocked input"
        else:
            raise AssertionError("access")
    a, b = chunks
    for key in ("t", "y"):
        assert np.array_equal(a[key][-97:], b[key][:97], equal_nan=True)
    clock = np.r_[a["t"][:-97], b["t"]][-2688:]
    history = np.r_[a["y"][:-97], b["y"]][-2688:]
    assert (
        clock[-1] == cases[c]["end"]
        and len(clock) == len(history) == 2688
        and np.all(np.diff(clock) == 900)
    )
    origin = forecast(c, "full", cases[c], seals)
    short = origin["compound"]
    h = np.arange(1, len(short) + 1) / 4
    wide = np.full_like(short, np.nan)
    selected = []
    for j, x in enumerate(history.T):
        if (
            np.isfinite(short[0, j])
            and enabled(x[-672:])
            and np.isfinite(x[-12:]).any()
        ):
            wide[:, j] = long(x, h)
            selected.append(j)
    wt = np.exp(-h / 120)
    blends = {
        "fade": wt,
        "slow": np.exp(-np.maximum(h - 120.0, 0.0) / 120.0),
        "cut": (h <= 120.0).astype(float),
        "half": 0.5 + 0 * h,
        "quick": np.exp(-h / 24),
        "reverse": 1 - wt,
    }
    result = {k: wide + (short - wide) * w[:, None] for k, w in blends.items()}
    for arr in result.values():
        assert np.all(
            (
                arr[:, selected]
                >= np.minimum(wide[:, selected], short[:, selected]) - 1.0e-8
            )
            & (
                arr[:, selected]
                <= np.maximum(wide[:, selected], short[:, selected]) + 1.0e-8
            )
        )
    result.update(wide=wide)
    np.savez(TRACE / f"horizon-{c}.npz", **result)
    return {
        "clock": [int(clock[0]), int(clock[-1])],
        "prior": d[0],
        "eligible": selected,
        "hash": content(result),
    }


def generate():
    cases = read("catalog.json")["cases"]
    seals = read("freeze.json")["cases"]
    permit = guard()
    stamps = {
        c: prepare(c, cases, permit, seals)
        for c, v in cases.items()
        if v["kind"] == "original"
    }
    assert len(stamps) == 4
    permit.add(Path("decisions.json").resolve())
    save("decisions", stamps)


def post():
    cases = read("catalog.json")["cases"]
    seals = read("freeze.json")["cases"]
    published = read("comparison.json")
    expected = {(c, j, b): r for c, j, b, r in published["rows"]}
    out = []
    for c, p in read("decisions.json").items():
        with np.load(TRACE / f"horizon-{c}.npz") as z:
            pred = dict(z)
        assert content(pred) == p["hash"]
        y = measured(c, cases[c])
        source = forecast(c, "full", cases[c], seals)
        for k in ("basic", "hold", "compound"):
            pred[k] = source[k]
        for b, (lo, hi) in LEADS.items():
            if b == "first":
                continue
            for j, n, hr, r, bias in score(pred, y, lo, hi):
                if n < (hi - lo) * 0.8 or "wide" not in r:
                    continue
                key = c, j, b
                old = expected[key]
                assert n == old["n"] and abs(r["wide"] - old["normalfull"]) < 0.0001, (
                    c,
                    j,
                    b,
                    r["wide"],
                    old,
                )
                out.append([c, j, b, n, r])
    assert len(out) == len(expected)
    compact("handoff", {"columns": ["issue", "index", "band", "n", "rms"], "rows": out})


if __name__ == "__main__":
    {"generate": generate, "post": post}[sys.argv[1]]()
