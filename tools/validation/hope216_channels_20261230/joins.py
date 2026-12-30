"""Check activation domain, endpoint jumps and held-year gains by visit."""

import numpy as np
from inputs import HERE, digest, emit
from hydraulic import field, fit
from joined_core import Profile, checks


def learn(records):
    assert max(records) < "2020" and len({d[:4] for d in records}) >= 2
    law = fit(records)[0]
    q, w, a = np.array(
        [[r[k] for k in ("discharge", "width", "area")] for r in records.values()]
    ).T
    return Profile.fit(law, q, w, a)


def compare(profile, tests):
    cases = {}
    for day, r in tests.items():
        estimates, outside = profile.estimate(r["discharge"])
        values = cases[day] = dict(beyond=outside, errors={})
        for arm, (w, a) in estimates.items():
            values["errors"][arm] = [
                float(w - r["width"]),
                float(a - r["area"]),
                float(np.log(r["area"] / a)),
            ]
    return cases


def evaluate(cases):
    scores = {}
    for mode in ("all", "inside"):
        records = [r for r in cases.values() if mode == "all" or not r["beyond"]]
        if not records:
            continue
        rows = scores[mode] = dict(visits=len(records), errors={}, passes=[])
        for key in ("reference", "mono", "abrupt", "joined", "half"):
            values = np.array([r["errors"][key] for r in records])
            loss = np.abs(values)
            loss[:, 2] **= 2
            if key == "reference":
                base = loss
            gains = base - loss
            rest = gains.sum(axis=0) - gains.max(axis=0)
            rows["errors"][key] = dict(
                mae=loss[:, :2].mean(axis=0).tolist(),
                speed=float(np.sqrt(loss[:, 2].mean())),
                after_best=rest.tolist(),
            )
            if (rest > 0).all() and (gains.sum(axis=0) > 0).all():
                rows["passes"].append(key)
    return scores


def run():
    report = dict(
        source=digest(HERE / "backwater.json"),
        checks=checks(),
        groups={},
        columns=["width_m", "area_m2", "log_speed_ratio"],
    )
    remaining = {"joined", "half"}
    for place in ("near", "all"):
        data = field(place, False)
        train = {k: r for k, r in data.items() if k[:4] < "2020"}
        test = {k: r for k, r in data.items() if k[:4] >= "2020"}
        model = learn(train)
        current = compare(model, test)
        folds = {}
        for y in sorted({d[:4] for d in train}):
            sub = {d: r for d, r in train.items() if d[:4] != y}
            omitted = {d: r for d, r in train.items() if d[:4] == y}
            folds.update(compare(learn(sub), omitted))
        assert set(folds) == set(train)
        limits = {}
        for edge in model.flow[[0, -1]]:
            here = model.estimate(edge)[0]
            before = model.estimate(edge * (1.0 - 1e-8))[0]
            after = model.estimate(edge * (1.0 + 1e-8))[0]
            errors = limits[str(edge)] = {
                k: np.abs(np.log(after[k] / before[k])).tolist() for k in here
            }
            assert max(errors["joined"] + errors["half"]) < 1.0e-5
        variants = dict(first=evaluate(folds), later=evaluate(current))
        report["groups"][place] = dict(
            interval=[float(min(model.flow)), float(max(model.flow))],
            endpoints=limits,
            totals=variants,
            earlier=folds,
            later=current,
        )
        remaining &= set(variants["later"]["all"]["passes"])
        for arm in list(remaining):
            for mode, result in variants.items():
                for subset in result.values():
                    comparison = subset["errors"]

                    def vals(k):
                        return np.array(comparison[k]["mae"] + [comparison[k]["speed"]])

                    if (vals(arm) > vals("reference")).any():
                        remaining.discard(arm)
    report["carry"] = sorted(remaining)
    return report


if __name__ == "__main__":
    report = run()
    print("carry", report["carry"])
    for group, key in report["groups"].items():
        for mode, result in key["totals"].items():
            for label, r in result.items():
                print(
                    group,
                    mode,
                    label,
                    r["visits"],
                    r["passes"],
                    {
                        arm: [round(v, 3) for v in x["mae"] + [x["speed"]]]
                        for arm, x in r["errors"].items()
                    },
                )
    emit(report, "joins")
