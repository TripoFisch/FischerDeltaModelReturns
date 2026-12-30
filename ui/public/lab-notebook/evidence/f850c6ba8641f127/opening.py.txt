"""Does independently inferred opening support a safe transition?"""

import sys
from pathlib import Path

import numpy as np
from anchors import anchors, low_source, metrics
from bounded import season
from development import OLD
from identity import verify, write
from overflow import fit, route
from paired import combined
from parallel import model
from rating import fit_rating


def flood(high, low, q0, h0, q1, use_head):
    bridge, report = anchors(high, q0, q1, low)
    if bridge is None or report["upper"] <= h0:
        report["blocked"] = True
        return None, report
    h1, main, side = bridge(q1)
    assert abs(h0 - low(q0)) < 1e-6
    if not use_head:
        return bridge, report

    def split(x):
        return q0 + (main - q0) * x, side * x ** (5 / 3)

    def estimate(q):
        if q <= q0 or q >= q1:
            return bridge(q)
        a, b = 0.0, 1.0
        for _ in range(58):
            x = (a + b) * 0.5
            if sum(split(x)) < q:
                a = x
            else:
                b = x
        return [h0 + b * (h1 - h0), *split(b)]

    return estimate, report


def fit_models(train):
    q0, h0, prior = fit_rating(train)
    _, qs, q1, single = low_source(train)
    base = fit(train)

    def low(q):
        return prior(q)["joined"]

    def reference(q):
        main, side, _ = route(base, q)["main-open"]
        return [low(q), main, side]

    candidates = {"prior": reference}
    reports = {}
    for method in ("sparse", "smooth", "box"):
        high, _ = model(train, method)
        candidates["initial_" + method] = anchors(high, qs, q1, single)[0]
        for name in ["linear", "head"]:
            gate, report = flood(high, low, q0, h0, q1, name == "head")
            label = name + "_" + method
            candidates[label] = gate or reference
            reports[label] = report
    probes = sorted(
        {
            qs,
            q0,
            q1,
            *(x + r for x in [q0, q1] for r in (-1.0e-6, 1.0e-6)),
            *np.linspace(q0, q1, 7),
        }
    )
    for fn in candidates.values():
        a = np.array([fn(q) for q in probes])
        assert np.min(np.diff(a, axis=0)) >= -1.0e-9
        assert np.max(abs(a[:, 1:].sum(axis=1) - probes)) < 1.0e-7
        for anchor in [q0, q1]:
            j = probes.index(anchor)
            assert np.max(abs(a[j - 1] - a[j + 1])) < 1.0e-4

    def predict(q):
        answers = {name: f(q) for name, f in candidates.items()}
        for r in answers.values():
            assert min(r[1:]) >= 0 and abs(sum(r[1:]) - q) < 1.0e-7
        return answers

    return predict, {"gates": reports, "training": list(train)}


def eval_records(data, folds, kind):
    records = {}
    for i, r in data.items():
        key = str(season(r)) if kind == "year" else kind
        f, info = folds[key]
        assert i not in info["training"]
        records[i] = {
            "fold": key,
            "q": r["flow"],
            "h": r["level"],
            "side": r["parts"][1]["flow"] if "parts" in r else None,
            "rating": r["rating"],
            "pred": f(r["flow"]),
        }
    return records


def report(cache, out):
    verify(cache)
    data = combined(cache)
    _, low, high, _ = low_source(data)
    hold = sorted({str(season(r)) for r in data.values()})
    floodyears = sorted({str(season(r)) for r in data.values() if r["components"] == 2})
    folds = {
        k: fit_models({i: r for i, r in data.items() if str(season(r)) != k})
        for k in ["all", *hold]
    }
    year = eval_records(data, folds, "year")
    values = list(year.values())
    pairs = [r for r in values if r["side"] is not None]
    groups = {
        "later": values,
        "paired": pairs,
        "nonpoor": [r for r in pairs if r["rating"] != "Poor"],
    }
    groups.update({k: [r for r in values if r["fold"] == k] for k in hold})
    later = {k: metrics(v) for k, v in groups.items()}
    older = {}
    for key in ["all", *floodyears]:
        records = eval_records(OLD, folds, key)
        v = list(records.values())
        moderate = [r for r in v if low < r["q"] < high]
        older[key] = {
            "all": metrics(v),
            "moderate": metrics(moderate),
            "records": records,
        }
    outdata = {
        "later": later,
        "sweeps": year,
        "older": older,
        "plans": {k: v[1] for k, v in folds.items()},
    }
    for label, r in later["later"]["scores"].items():
        print(
            label,
            *(
                round(a, 5)
                for a in [
                    r["stage_mae"],
                    r["split_mae"],
                    older["all"]["all"]["scores"][label]["stage_mae"],
                    older["all"]["moderate"]["scores"][label]["stage_mae"],
                ]
            ),
            "excluding older",
            [
                (y, round(older[y]["all"]["scores"][label]["stage_mae"], 3))
                for y in floodyears
            ],
        )
    write(out / "opening.json", outdata)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    report(*map(Path, sys.argv[1:]))
