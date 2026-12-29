"""Reproduce the existing launch masks and freeze each research prediction."""

import json
import os
from pathlib import Path

import numpy as np
from envelope import predict
from port import CASES, ST, content, inputs, save, sources

OLD = Path(os.environ["C35"])
REF = Path(os.environ["BAY"])
TARGET = 900 * np.arange(1, 1345)
H = TARGET / 3600.0
PCT = "Sacramento R at Port Chicago"


def read(p):
    return json.loads(Path(p).read_text())


def freeze(label, run):
    receipt = {}
    original = read(OLD / "port-predictions.json")
    (ST / label).mkdir(exist_ok=True)
    for c in CASES:
        t, y, names = inputs(c)
        assert content({"t": t, "y": y}) == original[c]["train"]
        assert names[5] == PCT
        eligible = [n in original[c]["eligible"] for n in names]
        _, _, _, path = sources(c)
        with np.load(path) as z:
            assert np.array_equal(z["t"], t[-1] + TARGET)
            base = z["y"].copy()
        forecasts, info = run(c, t, y, names, base, eligible)
        for arm, x in forecasts.items():
            assert x.shape == (1344, 43) and np.isfinite(x).all() and x.min() >= 0, (
                c,
                arm,
            )
        receipt[c] = {
            "cutoff": int(t[-1]),
            "train": original[c]["train"],
            "field": content({"base": base}),
            "predictions": content(forecasts),
            "fit": eligible,
            "checks": info,
        }
        np.savez(ST / label / (c + ".npz"), **forecasts)
    save(label + "-predictions", receipt)


def previous(label, c):
    receipt = read(label + "-predictions.json")[c]
    with np.load(ST / label / (c + ".npz")) as z:
        fields = dict(z)
    assert content(fields) == receipt["predictions"]
    return fields


def average(x):
    # Independent, nonoverlapping, 25-hour blocks, including shorter last one.
    return np.concatenate(
        [
            np.broadcast_to(b.mean(axis=0), b.shape)
            for b in np.array_split(x, np.arange(100, 1344, 100))
        ]
    )


def fading(y, base):
    ok = np.isfinite(y[-100:]) & (y[-100:] >= 0)
    allowed = ok.sum(0) >= 75
    numerator = np.where(ok, y[-100:] - base[:100], 0.0).sum(0)
    shift = np.where(allowed, numerator / np.maximum(ok.sum(0), 1), 0.0)
    return shift, allowed


def run(c, t, y, names, base, eligible):
    shift, allowed = fading(y, base)
    weight = np.exp(-H[:, None] / 120.0)
    fade = np.maximum(base + weight * shift, 0.0)
    tied = fade.copy()
    for j, ok in enumerate(eligible):
        if ok:
            tied[:, j] = predict(t, t[-1] + TARGET, y[:, j])["tied_agreed"]
    slow = average(tied - fade)
    fields = {
        "base": base,
        "fade": fade,
        "steady": np.maximum(base + shift, 0.0),
        "tied": tied,
        "point_level": np.maximum(fade + slow, 0.0),
        "point_tide": np.maximum(tied - slow, 0.0),
        "mix": 0.5 * (fade + tied),
        "to_model": fade + weight * (tied - fade),
        "to_point": tied + weight * (fade - tied),
    }
    return fields, {
        "faded": allowed.tolist(),
        "unfit": [n for n, k in zip(names, eligible) if not k],
    }


if __name__ == "__main__":
    freeze("partition", run)
