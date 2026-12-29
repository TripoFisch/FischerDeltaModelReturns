"""Signed slack-water geometry tested separately from the positive-flow ranking."""

from collections import defaultdict

import numpy as np
from fdmr_plugins.river_routing import channel

from id_lock import complete
from id_sections import EXTENSIONS, Storage, pack, singleton, valid
from id_sources import FREEPORT, STARTS, archive, groups, save


def trial(est, true, events):
    x, y = (est - true).T
    e = np.column_stack([x, y, x - y])
    pos = defaultdict(list)
    for i, record in enumerate(events):
        pos[record.visit].append(i)
    z = np.array([np.mean(e[idx] ** 2, axis=0) for idx in pos.values()])
    return {
        "row": np.sqrt(np.mean(e**2, axis=0)).tolist(),
        "visits": np.sqrt(np.mean(z, axis=0)).tolist(),
        "median": (100.0 * np.median(abs(np.expm1(e)), axis=0)).tolist(),
    }


def evaluate(rows, model, baseline, year):
    if not rows:
        return {"n": 0}
    t, q, y = pack(rows)
    result = {"n": len(rows), "visits": len(groups(rows, "visit"))}
    assert np.all(t >= STARTS[year])
    original = np.log(np.column_stack([baseline.area(abs(q)), baseline.width(abs(q))]))
    label = "production_positive" if np.min(q) > 0 else "absolute_extension"
    result[label] = trial(original, y, rows)
    for k in EXTENSIONS:
        result[k] = trial(model.predict(t, q, k), y, rows)
    return result


def slack(model):
    # Resolve several tidal phases. Log estimates at zero must approach
    # the same finite geometry from both signs of flow.
    t = STARTS[2023] + np.arange(31 * 24) * 3600
    out = {}
    for k in EXTENSIONS:
        q = np.full(len(t), model.unit * 1.0e-8)
        v = model.predict(t, q, k)
        u = model.predict(t, -q, k)
        zero = model.predict(t, q * 0.0, k)
        a = np.exp(zero)
        assert np.isfinite(a).all() and a.min() > 0.0
        peak = max(np.max(abs(u - zero)), np.max(abs(v - zero)))
        assert peak < 1.0e-6
        out[k] = {
            "peak_log_error": peak,
            "min": a.min(axis=0).tolist(),
            "max": a.max(axis=0).tolist(),
        }
    return out


def run():
    complete()
    d = singleton(archive()[FREEPORT])
    eligible = [r for r in d if valid(r)]
    training = [r for r in eligible if r.t < STARTS[2023]]
    baseline = channel.fit([r.m for r in training])
    f = Storage(training)
    result = {
        "train": {
            "n": len(training),
            "visits": f.nvisits,
            "negative_visits": f.reverse_visits,
            "eligible": bool(f.allowed),
            "unit": f.unit,
        },
        "slack": slack(f),
        "later": {},
    }
    seen = {r.visit for r in training}
    for year in (2023, 2024):
        rows = [
            r
            for r in eligible
            if STARTS[year] <= r.t < STARTS[year + 1] and r.visit not in seen
        ]
        result["later"][year] = {}
        for label, positive in (("forward", True), ("reverse", False)):
            g = [r for r in rows if (r.m.flow > 0) == positive]
            result["later"][year][label] = evaluate(g, f, baseline, year)
    save("freeport", result)
    print(
        result["train"],
        [(k, {s: u["n"] for s, u in v.items()}) for k, v in result["later"].items()],
    )


if __name__ == "__main__":
    run()
