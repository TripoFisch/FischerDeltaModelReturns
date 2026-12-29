"""Fit and seal historical conductivity intervals, then audit their later coverage."""

import sys
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

import numpy as np
from catalog import read
from review import compact

from collect import CAL, ORIG, RECENT
from match import fetch, retrieve

POINT = ("fade", "hold")
KINDS = ("pooled", "season", "absolute", "fixed")


def season(c):
    return "spring" if "-04-" in c else "late"


def views(cases):
    archive = read("archive.json")["cases"]
    seals = read("fitted.json")["cases"]
    for c in cases:
        stage = archive[c]
        truth = fetch(c, stage)
        seal = seals[c]["full"]
        preds = retrieve(c, "full", seal, truth)
        for j, d in enumerate(seal["sites"]):
            if not d["strict"]:
                continue
            for day in range(1, 15):
                sl = slice(96 * (day - 1), 96 * day)
                y = truth["y"][sl, j]
                good = np.isfinite(y)
                if good.sum() < 0.8 * len(y):
                    continue
                error = {k: y[good] - preds[k][sl, j][good] for k in POINT}
                yield c, j, day, int(good.sum()), d["scale"], error


def limits(values):
    # Each station's forecast of a day gets exactly one unit of weight.
    key = np.concatenate(values)
    w = np.concatenate([np.full(len(v), 1.0 / len(v)) for v in values])
    sort = np.argsort(key)
    cut = np.searchsorted(np.cumsum(w[sort]), np.array([0.1, 0.9]) * len(values))
    return key[sort[cut]].tolist()


def calibrate():
    library = defaultdict(list)
    for c, j, day, n, scale, errors in views(ORIG):
        for k, z in errors.items():
            for arm in ("pooled", season(c), "absolute"):
                library[k, arm, day].append(z if arm == "absolute" else z / scale)
    assert len(library) == 14 * 4 * 2
    output = [
        [k, arm, day, len(v), sum(map(len, v)), *limits(v)]
        for (k, arm, day), v in sorted(library.items())
    ]
    compact(
        "limits",
        {
            "dates": ORIG,
            "columns": [
                "point",
                "calibration",
                "day",
                "site_days",
                "n",
                "lower",
                "upper",
            ],
            "rows": output,
        },
    )
    Path("limits.sha256").write_text(
        sha256(Path("limits.json").read_bytes()).hexdigest() + "  limits.json\n"
    )


def evaluate():
    assert (
        sha256(Path("limits.json").read_bytes()).hexdigest()
        == Path("limits.sha256").read_text().split()[0]
    )
    stored = read("limits.json")
    assert tuple(stored["dates"]) == ORIG
    lines = {(k, a, d): (lo, hi) for k, a, d, num, n, lo, hi in stored["rows"]}
    data = []
    for c, j, d, n, scale, errors in views(CAL + RECENT):
        row = [c, j, d, n]
        for k, z in errors.items():
            for method in KINDS:
                arm = season(c) if method == "season" else method
                a, b = (-1.28155, 1.28155) if arm == "fixed" else lines[k, arm, d]
                if arm != "absolute":
                    a, b = a * scale, b * scale
                assert a <= b and np.isfinite(z).all()
                over, under = np.maximum(z - b, 0), np.maximum(a - z, 0)
                width = b - a
                score = width + 10 * np.mean(over + under)
                row.append(
                    [
                        int((under > 0).sum()),
                        int((over > 0).sum()),
                        round(width, 5),
                        round(float(score), 5),
                    ]
                )
        data.append(row)
    compact(
        "intervals",
        {
            "columns": [
                "case",
                "index",
                "day",
                "n",
                *[k + "_" + v for k in POINT for v in KINDS],
            ],
            "entries": ["low_count", "high_count", "width", "score"],
            "rows": data,
        },
    )
    print("station days", len(data))


if __name__ == "__main__":
    {"calibrate": calibrate, "evaluate": evaluate}[sys.argv[1]]()
