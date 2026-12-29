"""Forecast 2026 conductance separately from the 2021 and 2022 profile tests."""

import csv
import json
import os
import sys
from pathlib import Path

import numpy as np
from cutoff import ST, VAL, digest, save
from engine import content, design
from sky import bodies, matrix

ROOT = Path(os.environ["RESEARCH"])
OLD = VAL / "bay_channels_20261229"
CORE = json.loads((OLD / "case-inputs.json").read_text())
SUP = json.loads((OLD / "source-receipts.json").read_text())
CASES = ("oct03", "oct18", "nov02")
OUT = ST / "port"


def sources(c):
    assert c in CASES
    data = []
    for key in (c + "-warm.json", c + "-truth.npz"):
        k = "hypothesis/" + c + "/" + key
        f = ROOT / k
        assert digest(f) == CORE[k]["sha256"]
        data.append(f)
    for k in (
        "bay_franks_20261228/" + c + "-observed.npz",
        "bay_tidal_reach_20261228/" + c + "-margin.npz",
    ):
        f = VAL / k
        assert digest(f) == SUP[k]
        data.append(f)
    return data


def inputs(c):
    m, p, a, _ = sources(c)
    meta = json.loads(m.read_text())
    with np.load(a) as z:
        names = z["names"].tolist()
    j = [
        meta["names"].index(
            {"VCU": "Victoria Canal near Byron", "OH4": "Old R at Highway 4"}.get(v, v)
        )
        for v in names
    ]
    assert sorted(j) == list(range(43)) and j[2:10] == list(range(35, 43))
    with np.load(p) as z:
        stop = int(meta["issue"]) + 1
        assert stop > 2016 and meta["truth"] == digest(p)
        t = z["time"][stop - 2017 : stop : 3]
        y = z["values"][stop - 2017 : stop : 3][:, j]
    assert len(t) == 673 and np.all(np.diff(t) == 900)
    return t, y, names


def fit(t, X, Z, y):
    n = len(t)
    ok = np.isfinite(y) & (t > t[-1] - 7 * 86400)
    h = (t[-1] - t[ok]) // 3600
    if len(np.unique(h)) < 126 or t[ok][-1] < t[-1] - 10800:
        return None
    lo, hi = y[ok].min(), y[ok].max()
    if hi <= lo:
        return None

    def coef(A):
        b, _, rank, _ = np.linalg.lstsq(A[:n][ok], y[ok], rcond=None)
        if rank != A.shape[1]:
            raise np.linalg.LinAlgError
        return b

    def distorted(A, one, two):
        b = coef(A)
        m = (A.shape[1] - 1) // 2
        waves = (
            (A[:, 1 : m + 1] + 1j * A[:, 1 + m :])
            * (b[1 : m + 1] - 1j * b[1 + m :])
            / np.std(y[ok])
        )
        p = waves[:, one].sum(1)
        q = waves[:, two].sum(1)
        u = waves.real.sum(1)
        v = waves.imag.sum(1)
        B = np.column_stack([A, matrix([p * q, q**2])[:, 1:], u * abs(u), v * abs(v)])
        return A @ b, B @ coef(B)

    try:
        sky, local = distorted(X, [0, 2], [1, 3])
        seven, old = distorted(Z, [2, 3, 6], [0, 1, 5])
    except np.linalg.LinAlgError:
        return None
    blend = 0.5 * (local + old)
    recent = ok & (t > t[-1] - 90000)
    day = np.full(len(X), y[recent].mean())
    e = y - blend[:n]
    intercept = coef_resid(t, e, ok)
    shift = e[recent].mean()
    g = (
        np.sign(shift) * min(abs(shift), abs(intercept))
        if shift * intercept > 0
        else 0.0
    )
    fields = {
        "sky": sky,
        "seven": seven,
        "local": local,
        "old": old,
        "clocks": blend,
        "agreed": blend + g,
        "day": day,
    }
    return {
        **{a: np.clip(x[n:], 0.0, 60000.0) for a, x in fields.items()},
        **{
            a + "_range": np.clip(x[n:], lo, hi)
            for a, x in fields.items()
            if a != "day"
        },
    }


def coef_resid(t, e, ok):
    B = np.column_stack([np.ones(len(t)), (t - t[-1]) / 86400.0])
    return np.linalg.lstsq(B[ok], e[ok], rcond=None)[0][0]


def freeze():
    OUT.mkdir(exist_ok=True)
    receipts = {}
    for c in CASES:
        t, y, names = inputs(c)
        target = t[-1] + 900 * np.arange(1, 1345)
        clock = np.r_[t, target]
        a, b, _ = bodies(clock / 60)
        X = matrix([*a, *b])
        Z = design((clock - t[0]) / 3600.0)
        fields = {}
        supported = []
        for j, name in enumerate(names):
            h = fit(t, X, Z, y[:, j])
            if h is None:
                continue
            supported.append(name)
            for tag, x in h.items():
                assert np.isfinite(x).all()
                fields.setdefault(tag, np.full((1344, 43), np.nan))[:, j] = x
        fields["time"] = target
        receipts[c] = {
            "cutoff": int(t[-1]),
            "eligible": supported,
            "train": content({"t": t, "y": y}),
            "forecast": content(fields),
            "sources": {f.name: digest(f) for f in sources(c)},
        }
        np.savez(OUT / (c + ".npz"), **fields)
    save("port-predictions", receipts)


def score():
    proof = json.loads(Path("port-predictions.json").read_text())
    rows = []
    with (OLD / "physical-matched.csv").open() as fh:
        previous = {
            (r["case"], r["station"], r["band"]): r
            for r in csv.DictReader(fh)
            if r["method"] == "base" and r["case"] in CASES
        }
    for c in CASES:
        _, _, a, b = sources(c)
        with np.load(OUT / (c + ".npz")) as z:
            fields = dict(z)
        assert content(fields) == proof[c]["forecast"]
        with np.load(a) as z:
            t, names, y, hold = z["t"], z["names"].tolist(), z["actual"], z["hold"]
        assert np.array_equal(fields.pop("time"), t)
        with np.load(b) as z:
            assert np.array_equal(z["t"], t)
            fields["base"] = z["y"]
        fields["held"] = np.broadcast_to(hold, y.shape)
        h = (t - t[0] + 900) / 3600.0
        for band, mask in {
            "whole": h <= 336,
            "five": h <= 120,
            "week2": h > 168,
        }.items():
            for j, name in enumerate(names):
                ok = mask & np.isfinite(y[:, j])
                n = int(ok.sum())
                if n < 24:
                    continue
                fit = name in proof[c]["eligible"]
                rms = {}
                for tag, x in fields.items():
                    values = x[ok, j]
                    if not fit and tag not in ("base", "held"):
                        assert np.isnan(values).all()
                        values = fields["held"][ok, j]
                    assert np.isfinite(values).all()
                    rms[tag] = float(np.sqrt(np.mean((values - y[ok, j]) ** 2)))
                row = {
                    "case": c,
                    "station": name,
                    "index": j,
                    "band": band,
                    "n": n,
                    "fit": fit,
                    "errors": rms,
                }
                if 2 <= j < 10 and j != 7:
                    r = previous[c, name.split(" at ")[-1], band]
                    if n == int(r["n"]) and np.isclose(
                        rms["base"], float(r["before"]), rtol=1.0e-7
                    ):
                        row.update(qual=float(r["qual"]), strict=r["strict"] == "True")
                rows.append(row)
    save("port", {"rows": rows})


if __name__ == "__main__":
    if len(sys.argv) == 1:
        freeze()
    else:
        score()
