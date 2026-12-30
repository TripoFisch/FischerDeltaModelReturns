"""Exact adversarial bounds on paired errors for unresolved optical states."""

from itertools import product
from functools import partial
import numpy as np
from scipy.ndimage import distance_transform_edt
from inputs import HERE, emit, digest, read
from transfer import Placement, cases, train, area_reference, PRIMARY
from support import group

CANDIDATES = (PRIMARY, "graph_flow", "limited", "stage")
CONTROL = ("terrain", "contact")


def interval(trial, baseline, domain, known, wet):
    if not all(
        m.shape == trial.shape and m.dtype == bool
        for m in (trial, baseline, domain, known, wet)
    ):
        raise ValueError("Aligned boolean decisions and masks required")
    difference = domain & (trial != baseline)
    changes = known & difference
    unknown = int((difference & ~known).sum())
    value = int((changes & (wet == trial)).sum()) - int(
        (changes & (wet == baseline)).sum()
    )
    return [value - unknown, value + unknown]


def check():
    # Enumerate every possible assignment when the truth is absent.
    vectors = np.array(list(product([False, True], repeat=3)))
    active = np.ones(3, bool)
    tested = 0
    for left, right, known in product(vectors, repeat=3):
        measured = np.array([False, False, True])
        results = []
        for v in vectors:
            truth = np.where(known, measured, v)
            results.append(int(np.sum(truth != right)) - int(np.sum(truth != left)))
        a, b = interval(left, right, active, known, measured)
        assert [a, b] == [min(results), max(results)]
        assert [-b, -a] == interval(right, left, active, known, measured)
        tested += 1
    return dict(patterns=tested, assignments_each=8, exchange=True)


def evaluate(stage, archive, data):
    placement = Placement()
    areas = placement.scene.masks
    dist = distance_transform_edt(placement.hydro < 0.5)
    shifts = (
        read(HERE / "transfer.json").get("shifts", {}).get("0.0", {}).get("dates", {})
        if stage == "later"
        else {}
    )
    original = read(HERE / "borrow.json")["dates"]
    width = read(HERE / "placement.json")["dates"]
    results = {}
    for omit in ["none"] if stage == "later" else sorted({d[:4] for d in archive}):
        ref = {d: r for d, r in archive.items() if d[:4] != omit}
        fit = train(placement, ref, omit)
        area = area_reference(omit, areas["reach"])
        cutoff = max(i["stage"] for i in ref.values() if i["discharge"] < 50.0)
        for d, row in data.items():
            if stage != "later" and d[:4] != omit:
                continue
            base, _, _ = placement.models(d, row)
            from activation import propose
            from borrow import hypotheses

            proposed = propose(fit, row, placement, base)
            maps = hypotheses(fit, row, base, proposed, area, areas, cutoff, dist)
            maps["stage"] = base["stage"]
            facts = results[d] = dict(flow=group(row["discharge"]), pairs={})
            valid, wet = row["labels"]["green_nir"]
            agree = (
                valid
                & (wet == row["labels"]["green_swir"][1])
                & (wet == row["labels"]["scene"][1])
            )
            secure = row["agreement"]
            assert not (secure & ~agree).any()
            for region in ("lower", "reach"):
                budgets = facts["pairs"][region] = {}
                visible = areas[region] & valid
                for left, right in product(CANDIDATES, CONTROL):
                    test = partial(interval, maps[left], maps[right], wet=wet)
                    delta = test(visible, valid)

                    def errors(k):
                        if stage == "later":
                            v = shifts[d]["counts"][region + "_green_nir"][k]
                        else:
                            v = (width if k == "stage" else original)[d][region][k]
                        return sum(v[2:])

                    assert delta[0] == delta[1] == errors(right) - errors(left)
                    budgets[left + "_" + right] = dict(
                        nominal=delta[0],
                        labels=test(visible, agree),
                        buffered=test(visible, secure),
                        complete=test(areas[region], secure),
                    )
    if not results:
        return dict(dates={})
    summary = {}
    exemplar = next(iter(results.values()))
    for g in ("all", "low", "moderate", "broad"):
        days = [row for row in results.values() if g == "all" or row["flow"] == g]
        if not days:
            continue
        merged = summary[g] = dict(n=len(days))
        for region in ("lower", "reach"):
            pairs = merged[region] = {}
            for name in exemplar["pairs"][region]:
                records = [row["pairs"][region][name] for row in days]
                aggregate = pairs[name] = dict(
                    nominal=sum(k["nominal"] for k in records)
                )
                for key in ("labels", "buffered", "complete"):
                    values = np.array([r[key] for r in records])
                    lower, upper = values.sum(axis=0).tolist()
                    aggregate[key] = [lower, upper, lower - int(max(values[:, 0]))]
    return dict(dates=results, totals=summary)


def run():
    first = cases("first")
    return dict(
        source=digest(HERE / "transfer.json"),
        bounds=["minimum", "maximum", "minimum_drop_best_date"],
        tests=check(),
        first=evaluate("first", first, first),
        later=evaluate("later", first, cases("later")),
    )


if __name__ == "__main__":
    result = run()
    print(result["tests"])
    for period in ("first", "later"):
        if not result[period]["dates"]:
            continue
        for region in ("reach", "lower"):
            print(period, region)
            for k, v in result[period]["totals"]["all"][region].items():
                if k.startswith(PRIMARY) or k == "graph_flow_contact":
                    print(k, v)
    emit(result, "bounds")
