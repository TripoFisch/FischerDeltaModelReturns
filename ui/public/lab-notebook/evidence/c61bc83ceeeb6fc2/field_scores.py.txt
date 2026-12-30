"""Explicit paired scores over all usable dates and unchanged fields."""

import numpy as np
from field_sources import HERE, emit, sha, read, prior
from field_model import PRIMARY, REFERENCE, geometry, predict
from rice_budget import samples
from pixels import cases
from measure import counts, metrics


def compared(r, options):
    scope = geometry()[2]
    output = {}
    for zone, area in scope.items():
        for code, (visible, wet) in samples(r).items():
            ok = visible & area
            obs = wet[ok]
            table = {}
            for policy, m in options.items():
                v = m[ok]
                x, y, a, b = counts(np.ones_like(obs), obs, v > 0.5)
                assert x == obs.size and y == int(obs.sum())
                cost = float(np.square(v.astype(float) - obs).sum())
                if np.array_equal(v, v > 0.5):
                    assert a + b == cost
                table[policy] = [a, b, round(cost, 6)]
            output[zone + "_" + code] = dict(
                n=int(obs.size), wet=int(obs.sum()), scores=table
            )
    return output


def aggregate(days, scope, name):
    data = [(day, item[scope]) for day, item in days.items() if item[scope]["n"]]
    if not data:
        return None
    keys = [t[0] for t in data]
    n = np.array([r["n"] for d, r in data])
    wet = np.array([r["wet"] for d, r in data])
    ref = np.array([r["scores"][REFERENCE] for d, r in data])
    x = np.array([r["scores"][name] for d, r in data])
    diff = ref - x
    count = diff[:, :2].sum(axis=1)
    frac = diff[:, 2]
    basic = metrics(
        [int(n.sum()), int(wet.sum()), int(x[:, 0].sum()), int(x[:, 1].sum())]
    )
    assert np.all(x[:, 0] <= n - wet) and np.all(x[:, 1] <= wet)
    return dict(
        **basic,
        days=len(keys),
        mean_binary=float(np.mean(x[:, :2].sum(axis=1) / n)),
        sse=float(x[:, 2].sum()),
        brier=float(x[:, 2].sum() / n.sum()),
        mean_brier=float(np.mean(x[:, 2] / n)),
        improved=int((frac > 1.0e-6).sum()),
        lost=int((frac < -1.0e-6).sum()),
        best=keys[frac.argmax()],
        worst=keys[frac.argmin()],
        gain=int(count.sum()),
        drop_gain=int(count.sum() - count.max()),
        fractional_gain=round(float(frac.sum()), 6),
        drop_fractional=round(float(frac.sum() - frac.max()), 6),
    )


def summarize(days):
    scopes = next(iter(days.values()))
    result = {}
    for scope, records in scopes.items():
        result[scope] = {
            name: aggregate(days, scope, name) for name in records["scores"]
        }
    return result


def prior_scores():
    budgets = read(HERE / "balance.json")["days"]
    report = read(HERE / "planting.json")
    original = prior("retention")["dates"]
    assert len(original) == 26
    records = {}
    for mode in ("first", "later"):
        for day, r in cases(mode).items():
            assert budgets[day]["period"] == "development"
            outcomes = predict(
                day,
                dict(stage=r["stage"], discharge=r["discharge"]),
                budgets[day],
                report,
            )
            records[day] = compared(r, outcomes)
            for band in ("green_nir", "green_swir"):
                v = records[day]["reach_" + band]
                assert [v["n"], v["wet"], *v["scores"][REFERENCE][:2]] == original[day][
                    "reach_" + band
                ]["now"]
    assert set(records) == set(original)
    return dict(
        days=records,
        totals=summarize(records),
        controls=sha(HERE / "balance.json"),
        primary=PRIMARY,
        columns=["false wet", "missed wet", "sum squared fractional error"],
    )


def display(r):
    for zone in (
        "reach_green_nir",
        "reach_green_swir",
        "away_green_nir",
        "anchor_green_nir",
    ):
        print(
            zone,
            [
                (k, q["wrong"], round(q["fractional_gain"]))
                for k, q in r["totals"][zone].items()
                if k
                in (
                    REFERENCE,
                    "pan",
                    "thermal",
                    "rain",
                    "joint",
                    "linear",
                    "gravity",
                    "closed",
                    "planting",
                    "started",
                    "all_shelf",
                )
            ],
        )
    for d, item in r["days"].items():
        scope = item["reach_green_nir"]["scores"]
        if scope["pan"] != scope[REFERENCE] or scope["joint"] != scope[REFERENCE]:
            print(d, scope[REFERENCE], scope["pan"], scope["joint"])


if __name__ == "__main__":
    r = prior_scores()
    display(r)
    emit(r, "policy")
