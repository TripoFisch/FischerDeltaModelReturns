"""Challenge the width of each signed interval on identical station days."""

import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from catalog import LATER, ORIG, TRACE, content, read, save
from clockfit import W, stand
from freeze import guard
from review import compact

from bands import limits, views
from collect import CAL, RECENT, WORK
from match import same

SCALES = [
    "raw",
    "product",
    "basic",
    "daily",
    "geometric",
    "difference",
    "deviation",
    "floor",
]


def form():
    archive = read("archive.json")["cases"]
    forecasts = read("fitted.json")["cases"]
    allow = guard()
    allcases = {}
    for c in CAL + RECENT:
        seal = forecasts[c]["full"]
        file = WORK / (c + "-train.npz")
        allow.clear()
        allow.add(file)
        for test in (
            LATER / (c + "-match.npz"),
            Path("intervals.json"),
            Path("limits.json"),
        ):
            try:
                with test.open("rb"):
                    pass
            except PermissionError as e:
                assert str(e) == "blocked input"
            else:
                raise ValueError("unsealed")
        hist = dict(np.load(file))
        assert content(hist) == archive[c]["train"]
        pred = dict(np.load(TRACE / (c + "-full.npz")))
        assert content(pred) == seal["hash"]
        t = hist["t"][-W:]
        typical = (
            float(np.median([r["scale"] for r in seal["sites"] if r["strict"]]))
            if any(r["strict"] for r in seal["sites"])
            else None
        )
        values = {}
        for j, r in enumerate(seal["sites"]):
            if not r["strict"]:
                continue
            v = hist["y"][-W:, j]
            f = stand(t, v, t)
            floor = max(5.0, 0.03 * float(np.nanmean(v)))
            raw = r["scale"]
            assert same(raw, max(floor, float(np.nanstd(v))))
            sd = [max(floor, float(np.nanstd(v - f[k]))) for k in ("product", "basic")]
            old, new = v[-192:-96], v[-96:]
            assert np.isfinite(old).any() and np.isfinite(new).any()
            daily = max(floor, abs(float(np.nanmean(old) - np.nanmean(new))))
            geometric = float(np.sqrt(raw * typical))
            mad = max(floor, float(np.nanmean(abs(v - np.nanmean(v)))))
            separation = pred["compound"][:, j] - pred["wide"][:, j]
            values[str(j)] = []
            for day in range(14):
                err = separation[day * 96 : (day + 1) * 96]
                d = float(np.sqrt(np.mean(err**2) + raw**2))
                values[str(j)].append([raw, *sd, daily, geometric, d, mad, floor])
        allcases[c] = values
    allow.clear()
    allow.add(Path("scales.json").resolve())
    save("scales", {"columns": SCALES, "cases": allcases, "denied": 3 * len(allcases)})


def calibrate():
    scales = read("scales.json")["cases"]
    table = defaultdict(list)
    for c, j, day, n, s, e in views(ORIG):
        for k, f in zip(SCALES, scales[c][str(j)][day - 1]):
            table[k, day].append(e["fade"] / f)
    assert len(table) == 14 * len(SCALES)
    output = [[k, d, len(v), *limits(v)] for (k, d), v in sorted(table.items())]
    compact(
        "percentiles",
        {"dates": ORIG, "columns": ["scale", "day", "count", "a", "b"], "rows": output},
    )


def evaluate():
    scales = read("scales.json")["cases"]
    data = read("percentiles.json")
    assert data["dates"] == list(ORIG)
    q = {(k, d): (a, b) for k, d, n, a, b in data["rows"]}
    prior = {(c, j, d): r for c, j, d, n, r, *rest in read("intervals.json")["rows"]}
    rows = []
    for c, j, d, n, s, e in views(CAL + RECENT):
        z = e["fade"]
        r = [c, j, d, n]
        for k, f in zip(SCALES, scales[c][str(j)][d - 1]):
            a, b = np.array(q[k, d]) * f
            lo = np.maximum(a - z, 0.0)
            hi = np.maximum(z - b, 0.0)
            score = (b - a) + 10 * np.mean(lo + hi)
            r.append(
                [
                    int((lo > 0).sum()),
                    int((hi > 0).sum()),
                    round(float(b - a), 5),
                    round(float(score), 5),
                ]
            )
        assert r[4] == prior[c, j, d]
        rows.append(r)
    assert len(rows) == len(prior)
    compact(
        "coverage",
        {
            "columns": ["case", "index", "day", "n", *SCALES],
            "entries": ["low", "high", "width", "score"],
            "rows": rows,
        },
    )
    print("Matched interval days", len(rows))


if __name__ == "__main__":
    {"form": form, "calibrate": calibrate, "evaluate": evaluate}[sys.argv[1]]()
