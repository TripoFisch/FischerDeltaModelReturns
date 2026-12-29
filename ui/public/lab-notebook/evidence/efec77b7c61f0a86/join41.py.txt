"""Challenge curve shape and time corrections on a second clock inside the same histories."""

import csv
import sys
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from stationfit import factors

from width41 import check, readcase
from window41 import (
    BANDS,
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
    model,
    prior_wave,
    smooth,
    stand,
    verify,
    write,
)


def stamp(t):
    return datetime.fromtimestamp(int(t), UTC).isoformat()


def split():
    check("point.sha256")
    stages = load("inputs.json")["cases"]
    previous = {}
    for c in DATES:
        r = stages[c]
        h = verify(PRIOR / "work" / (c + "-train.npz"), r["train"])
        x = {k: h[k][:-672] for k in ("t", "y")}
        z = {k: h[k][-672:] for k in ("t", "y")}
        assert x["t"][-1] == r["issue"] - 7 * 86400 and z["t"][-1] == r["issue"]
        assert len(x["t"]) == 22 * 96 + 1 and x["t"][-1] + 900 == z["t"][0]
        np.savez(ST / "cards" / (c + "-past.npz"), **x)
        np.savez(ST / "cards" / (c + "-week.npz"), **z)
        previous[c] = {
            "launch": stamp(x["t"][-1]),
            "verify_first": stamp(z["t"][0]),
            "verify_last": stamp(z["t"][-1]),
            "issue": r["issue"] - 7 * 86400,
            "sealed": content(x),
            "verification": content(z),
        }
    write("earlier.json", previous)


def reconstruct(t, v, clock):
    estimates, m = factors(t, v, clock, False)
    if not m.get("dense"):
        return {}
    d = estimates["direct"]
    h = (clock - t[-1]) / 3600
    wt = 0.5 + 0.5 * np.cos(np.pi * np.clip((h - 120) / 25, 0.0, 1.0))
    s = d + (estimates["fade"] - d) * wt if m["strict"] else d
    p, _ = model(t, v, s)
    return dict(hold=estimates["hold"], direct=d, smooth=s, **p)


def join(t, v, ft, est):
    # Shift the short fluctuation alone. Do not impose a past salinity level.
    lag = est["lag"]
    hist = v - smooth(v)
    x = lag - smooth(lag)
    idx = np.arange(1, len(lag) + 1) - 1440 + len(t) - 1
    assert idx.min() >= 49 and idx.max() + 48 < len(t)
    trust = prior_wave(v)
    paired = min(trust, prior_wave(v[:-200]))
    prior = stand(t[-672:], v[-672:], t[idx])["productWave"]
    prior = prior - smooth(prior)
    jump = []

    def apply(prior, weight, offset=0):
        z = hist[idx + offset]
        diff = np.where(np.isfinite(z), 0.5 * weight * (z - prior), 0.0)
        if not jump:
            edge = np.diff(np.isfinite(z))
            movement = np.abs(np.diff(diff))[edge]
            jump.extend(
                [
                    int(edge.sum()),
                    round(float(movement.max(initial=0)), 3),
                    round(float(np.max(abs(np.diff(diff)))), 3),
                ]
            )
        return ceiling(lag + diff)

    options = {
        "joined": apply(x, trust),
        "quarter": apply(x, trust, -1),
        "both": apply(x, paired),
        "mean": 0.5 * (lag + est["guard"]),
        "departure": apply(prior, trust),
    }
    return options, jump


CONTROL = ("hold", "direct", "smooth", "lag", "invert", "last", "echo", "guard")
NEW = ("joined", "quarter", "both", "mean", "departure")
MIX = ("smooth", "lag", "guard", *NEW)


def freeze_join():
    check("point.sha256")
    cases = load("inputs.json")["cases"]
    earlier = load("earlier.json")
    controls = load("sealed.json")
    sealed = {}
    permit = guard()
    for c in DATES:
        for cut in ("actual", "week"):
            prior = cut == "week"
            r = earlier[c] if prior else cases[c]
            hist = (
                ST / "cards" / (c + "-past.npz")
                if prior
                else PRIOR / "work" / (c + "-train.npz")
            )
            blocked(c, permit, [hist])
            for path in (ST / "cards" / (c + "-week.npz"), ST / "out" / "scores.csv"):
                try:
                    with path.open("rb"):
                        pass
                except PermissionError as ex:
                    assert str(ex) == "blocked input"
                else:
                    raise ValueError("label accessible")
            h = verify(hist, r["sealed" if prior else "train"])
            t = r["issue"] + 900 * np.arange(-2784, 1)
            ft = r["issue"] + 900 * np.arange(1, (1344 if prior else r["n"]) + 1)
            assert np.array_equal(t[-len(h["t"]) :], h["t"])
            assert ft[0] - t[-1] == 900
            values = np.full((len(t), 43), np.nan)
            values[-len(h["t"]) :] = h["y"]
            out = {k: np.full((len(ft), 43), np.nan) for k in CONTROL + NEW}
            notes = {}
            for j, v in enumerate(values.T):
                row = reconstruct(t, v, ft)
                if not row:
                    continue
                extra, jump = join(t, v, ft, row)
                row.update(extra)
                obs = t[np.isfinite(v)][-1]
                assert 0 <= t[-1] - obs <= 10800
                notes[SRC[j]] = [stamp(obs), *jump]
                for k, col in out.items():
                    assert np.isfinite(row[k]).all()
                    col[:, j] = row[k]
            out["t"] = ft
            if not prior:
                old = verify(FORE / (c + "-sealed.npz"), controls[c]["hash"])
                for k in CONTROL:
                    np.testing.assert_allclose(
                        old[k], out[k], equal_nan=True, atol=1e-7, rtol=1e-12
                    )
            name = c + "-" + cut
            sealed[name] = {"hash": content(out), "meter": notes}
            np.savez(FORE / (name + ".npz"), **out)
    permit.add(Path("join.json").resolve())
    write("join.json", sealed)


def mix_join():
    meta = load("join.json")
    hyd = load("mixed.json")
    permit = guard()
    db = {}
    for c in RECENT:
        blocked(c, permit, [])
        q = verify(FORE / (c + "-actual.npz"), meta[c + "-actual"]["hash"])
        f = verify(FORE / (c + "-mixed.npz"), hyd[c]["hash"])
        assert np.array_equal(q["t"], f["t"])
        out = {k: 0.5 * (q[k] + f["hydro"]) for k in MIX}
        np.testing.assert_array_equal(out["smooth"], f["smooth"])
        np.testing.assert_array_equal(out["lag"], f["lag"])
        out["t"] = q["t"]
        db[c] = content(out)
        np.savez(FORE / (c + "-blend.npz"), **out)
    permit.add(Path("blend.json").resolve())
    write("blend.json", db)


def score():
    check("join.sha256")
    cases = load("inputs.json")["cases"]
    earlier = load("earlier.json")
    original = load("sealed.json")
    pred = load("join.json")
    splits = load("blend.json")
    with open("joined.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(
            [
                "case",
                "cut",
                "station",
                "band",
                "slots",
                "n",
                "eligible",
                *CONTROL,
                *NEW,
                *["mix_" + k for k in MIX],
            ]
        )
        for c in DATES:
            for mode in ("actual", "week"):
                key = c + "-" + mode
                p = verify(FORE / (key + ".npz"), pred[key]["hash"])
                pair = None
                if mode == "week":
                    y = verify(
                        ST / "cards" / (c + "-week.npz"), earlier[c]["verification"]
                    )
                    bands = {"five": (0, 480), "week": (0, 672)}
                else:
                    _, y = readcase(c, cases[c], original[c])
                    bands = BANDS
                    if c in RECENT:
                        pair = verify(FORE / (c + "-blend.npz"), splits[c])
                        np.testing.assert_array_equal(pair["t"], p["t"])
                np.testing.assert_array_equal(y["t"], p["t"][: len(y["t"])])
                for band, (a, b) in bands.items():
                    for j, site in enumerate(SRC):
                        actual = y["y"][a:b, j]
                        ok = np.isfinite(actual)
                        has = site in pred[key]["meter"]
                        row = [c, mode, site, band, len(ok), int(ok.sum()), int(has)]

                        def rms(q, k, a=a, b=b, j=j, ok=ok, actual=actual, has=has):
                            if q is None or not has or ok.sum() < 24:
                                return None
                            return round(
                                float(
                                    np.sqrt(
                                        np.mean((actual[ok] - q[k][a:b, j][ok]) ** 2)
                                    )
                                ),
                                6,
                            )

                        row.extend(rms(p, k) for k in CONTROL + NEW)
                        row.extend(rms(pair, k) for k in MIX)
                        out.writerow(row)


if __name__ == "__main__":
    {"split": split, "forecast": freeze_join, "pair": mix_join, "check": score}[
        sys.argv[1]
    ]()
