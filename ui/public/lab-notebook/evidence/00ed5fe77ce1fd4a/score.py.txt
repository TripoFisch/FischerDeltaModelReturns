"""Generate forecasts from historic inputs, seal predictions and score independently."""

import hashlib
import importlib
import sys
from pathlib import Path

import numpy as np
from inputs import (
    ARCHIVE,
    COMBINED,
    HISTORY,
    KEYS,
    SITES,
    STEP,
    WEATHER,
    database,
    digest,
    load,
    readings,
    save,
)
from judge import BANDS, RECORD, REFS, judge


def features(data, index):
    """Compiled features contain no post-issue thermometer value."""
    z = data["past"][:, index]
    valid = np.flatnonzero(np.isfinite(z))
    if not len(valid) or valid[-1] < HISTORY - 101:
        return None
    return {
        "held": z[valid[-1]],
        "last_age": (HISTORY - 1 - valid[-1]) * STEP,
        "past": z,
        "pair": data["pair"][:, index],
        "model": data["base"][:, index],
        "past_volume": data["volume"][:HISTORY, index],
        "volume": data["volume"][HISTORY:, index],
        "past_depth": data["depth"][:HISTORY, index],
        "depth": data["depth"][HISTORY - 1 :, index],
        "past_weather": data["air"][:HISTORY],
        "weather": data["air"][HISTORY:],
    }


def forecast(key, source, study):
    info = load(source / (key + ".json"))
    file = source / (key + ".npz")
    assert digest(file) == info["array_sha256"]
    with np.load(file) as f:
        data = {name: f[name] for name in f.files}
    assert list(data["sites"]) == list(SITES)
    t = data["clock"]
    assert t[HISTORY - 1] == info["issue"] and (np.diff(t) == STEP).all()
    aux = (
        study.water(key, source, info, t[HISTORY:], data)
        if hasattr(study, "water")
        else {}
    )
    out = {}
    for j, site in enumerate(SITES):
        x = features(data, j)
        if x is None:
            continue
        if hasattr(study, "panel"):
            # Only earlier readings and frozen forecasts enter a network candidate.
            x.update(
                study.panel(
                    data["past"], data["depth"][:HISTORY], data["pair"], data["base"], j
                )
            )
        x["L"] = data["L"][:, j]
        x.update(aux)
        predictions, details = study.predict(x)
        assert set(study.NAMES) == set(predictions)
        assert all(
            len(v) == len(t) - HISTORY and np.isfinite(v).all()
            for v in predictions.values()
        )
        controls = {m: data[m][:, j] for m in REFS if m != "hold"}
        controls["hold"] = np.full(len(t) - HISTORY, x["held"])
        estimates = {**controls, **predictions}
        seal = hashlib.sha256()
        for k in sorted(estimates):
            seal.update(k.encode())
            seal.update(np.asarray(estimates[k], dtype="<f8").tobytes())
        out[site] = (estimates, details, seal.hexdigest())
    return info, out, t[HISTORY:]


def rmse(series):
    return float(np.sqrt(np.mean(np.square(series)))) if len(series) else None


def errors(prediction, target, clocks, issue, held):
    ok = np.isfinite(target)
    error = prediction - target
    h = (clocks - issue) / 3600
    items = {"n": int(ok.sum())}
    for label, (a, b) in BANDS.items():
        items[label] = rmse(error[ok & (h > a) & (h <= b)])
    daily = ok[96:] & ok[:-96]
    items.update(
        mae=float(np.mean(abs(error[ok]))),
        bias=float(np.mean(error[ok])),
        change=rmse((error[96:] - error[:-96])[daily]),
        minus=rmse(error[ok] + (0 if held else 0.1)),
        plus=rmse(error[ok] - (0 if held else 0.1)),
    )
    return [items[k] for k in RECORD]


def run(study, root, dbfile):
    source = root / "matched"
    prior = load(COMBINED)["issues"]
    met = load(WEATHER)["issues"]
    # Commit all 7 starting estimates in memory before consulting any target.
    forecasts = {d: forecast(d, source, study) for d in KEYS}
    rows = []
    inputs = {}
    db = database(dbfile)
    try:
        for d in KEYS:
            info, estimates, times = forecasts[d]
            inputs[d] = info
            start = info["issue"]
            assert (
                times[0] == start + STEP
                and times[-1] == start + info["supported_h"] * 3600
            )
            for s, (pred, detail, seal) in estimates.items():
                rows_at = readings(db, s, int(times[0]), int(times[-1]))
                if len(rows_at) < 48:
                    continue
                y = np.array([rows_at.get(int(i), (np.nan,))[0] for i in times])
                metrics = {
                    m: errors(f, y, times, start, m == "hold") for m, f in pred.items()
                }
                for k in REFS:
                    old = (met if k == "L" else prior)[d]["metrics"]["all"][s][k]
                    assert old["n"] == metrics[k][0]
                    assert abs(old["rmse"] - metrics[k][1]) < 1e-8, (
                        d,
                        s,
                        k,
                        old["rmse"],
                        metrics[k][1],
                    )
                rows.append(
                    {
                        "start": d,
                        "site": s,
                        "details": detail,
                        "predictions_sha256": seal,
                        "scores": metrics,
                    }
                )
    finally:
        db.close()
    report = judge(rows)
    result = {
        "archive_sha256": ARCHIVE,
        "inputs": inputs,
        "fields": RECORD,
        "rows": rows,
        "results": report,
    }
    save(root / (study.__name__ + ".json"), result)
    print("scores", {m: round(x["all"], 6) for m, x in report["mean"].items()})
    for m, r in report["checks"].items():
        print(
            m,
            "pass",
            r["passed"],
            "failed",
            [k for k, v in r["criteria"].items() if not v],
        )
        print("start gains", [round(x, 4) for x in r["start"].values()])
        print("site gains", [round(x, 4) for x in r["site"].values()])


if __name__ == "__main__":
    assert sys.argv[1].isidentifier()
    run(importlib.import_module(sys.argv[1]), *map(Path, sys.argv[2:]))
