"""Split a measured total into two paths without the test stage."""

import sys
from pathlib import Path

import numpy as np
from bounded import season
from paired import combined
from score import save


def trend(h, v, p):
    assert len(h) >= 3 and np.ptp(h) > 0
    m, d = np.polyfit(h, v ** (1 / p), 1)
    assert m > 0
    return [float(m), float(d), float(p)]


def discharge(h, law):
    m, d, p = law
    return max(0.0, m * h + d) ** p


def invert(total, main, over):
    def level(q, law):
        m, d, p = law
        return (q ** (1.0 / p) - d) / m

    lo = min(level(0.0, law) for law in (main, over))
    hi = max(level(total, law) for law in (main, over))
    for _ in range(58):
        h = 0.5 * (lo + hi)
        if discharge(h, main) + discharge(h, over) < total:
            lo = h
        else:
            hi = h
    h = 0.5 * (lo + hi)
    x, y = discharge(h, main), discharge(h, over)
    assert abs(x + y - total) < 1.0e-7
    return x, y, h


def fit(rows):
    paired = [r for r in rows.values() if r["components"] == 2]
    assert len(paired) >= 3 and all(r["level"] is not None for r in paired)
    level, main, over, total = np.array(
        [
            [r["level"], r["parts"][0]["flow"], r["parts"][1]["flow"], r["flow"]]
            for r in paired
        ]
    ).T
    low = max(
        r["level"]
        for r in rows.values()
        if r["components"] == 1 and r["level"] is not None
    )
    param = {
        "n": len(paired),
        "single_max": low,
        "paired_min": float(level.min()),
        "capacity": float(np.median(main)),
        "fraction": float(np.median(over / total)),
        "direct": np.polyfit(total, main, 1).tolist(),
    }
    laws = {
        "main": trend(level, main, 5 / 3),
        "linear": trend(level, main, 1.0),
        "crest": trend(level, over, 1.5),
        "open": trend(level, over, 5 / 3),
    }
    param["laws"] = laws
    param["thresholds"] = {
        k: -v[1] / v[0] for k, v in laws.items() if k in ("crest", "open")
    }
    return param


def route(fit, q):
    destination = {}
    laws = fit["laws"]
    for model, x in [
        ("fraction", q * (1 - fit["fraction"])),
        ("capacity", fit["capacity"]),
        ("direct", float(np.polyval(fit["direct"], q))),
    ]:
        main = min(q, max(0.0, x))
        destination[model] = [main, q - main, None]
    for a in ("main", "linear"):
        for b in ("crest", "open"):
            destination[a + "-" + b] = list(invert(q, laws[a], laws[b]))
    return destination


def trial(data, quality=False):
    folds = {}
    output = {}
    overflow = {}
    for n, r in data.items():
        if quality and (r["components"] == 1 or r["rating"] == "Poor"):
            continue
        if quality:
            key = "quality"
            train = {
                i: v
                for i, v in data.items()
                if v["components"] == 1 or v["rating"] == "Poor"
            }
        else:
            key = str(season(r))
            train = {i: v for i, v in data.items() if season(v) != season(r)}
        if key not in folds:
            folds[key] = fit(train)
            folds[key]["training"] = list(train)
        assert n not in train
        pred = route(folds[key], r["flow"])
        if r["components"] == 1:
            overflow[n] = {k: v[1] for k, v in pred.items()}
            continue
        output[n] = {
            "fold": key,
            "flow": r["flow"],
            "excess": r["parts"][1]["flow"],
            "level": r["level"],
            "aligned": r["aligned"],
            "rating": r["rating"],
            "predicted": pred,
        }
    report = {}
    checks = {
        "all": lambda x: True,
        "reliable": lambda x: x["rating"] != "Poor",
        "aligned": lambda x: x["aligned"],
        "poor": lambda x: x["rating"] == "Poor",
    }
    for label, fn in checks.items():
        sample = [s for s in output.values() if fn(s)]
        if not sample:
            continue
        scores = {}
        for model in sample[0]["predicted"]:
            errors = np.array(
                [abs(s["predicted"][model][1] - s["excess"]) for s in sample]
            )
            frac = np.array(
                [e / s["flow"] for e, s in zip(errors, sample, strict=True)]
            )
            scores[model] = {
                "flow": float(errors.mean()),
                "share": 100 * float(frac.mean()),
                "worst": float(errors.max()),
                "misses": sum(s["predicted"][model][1] <= 1.0e-7 for s in sample),
            }
        report[label] = {"n": len(sample), "scores": scores}
    return {
        "folds": folds,
        "rows": output,
        "metrics": report,
        "unverified_single": {
            k: sum(r[k] > 1.0e-7 for r in overflow.values())
            for k in next(iter(output.values()))["predicted"]
        },
    }


def run(cache, out):
    observations = combined(cache)
    save(
        out,
        "division.json",
        {"annual": trial(observations), "quality": trial(observations, True)},
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    run(Path(sys.argv[1]), Path(sys.argv[2]))
