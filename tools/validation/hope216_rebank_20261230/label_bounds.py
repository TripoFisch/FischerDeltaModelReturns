"""Paired classification sensitivity on the two available April scenes."""

from itertools import product
from functools import lru_cache
import numpy as np
from rebank_inputs import HERE, GEO, read, sha, emit, INITIAL, pins
from area_receipt import footprint, projected
from cell_owner import geometry
from optics216 import visible, APRIL


def bounds(a, b, ok, agree, observed):
    """All disputable binary assignments without a distributional assumption."""
    fixed = ok & agree
    free = ok & ~agree

    def bracket(x, y):
        shared = float(
            np.sum(
                (x[fixed] - observed[fixed]) ** 2 - (y[fixed] - observed[fixed]) ** 2
            )
        )
        u = x[free] ** 2 - y[free] ** 2
        v = (1 - x[free]) ** 2 - (1 - y[free]) ** 2
        return [
            shared + float(np.minimum(u, v).sum()),
            shared + float(np.maximum(u, v).sum()),
        ]

    return dict(
        errors=bracket((a > 0.5).astype(float), (b > 0.5).astype(float)),
        square=bracket(a, b),
        disputed_flips=int((free & ((a > 0.5) != (b > 0.5))).sum()),
    )


def results(p, clean, y):
    x = p[clean]
    z = y[clean]
    wet = x > 0.5
    return [
        len(x),
        int((wet & ~z).sum()),
        int((~wet & z).sum()),
        float(np.sum((x - z) ** 2)),
    ]


def check_vectors(g, provider, pairs, regions):
    prior = read(GEO / "flags.json")
    hold = {}
    for step, views, _ in provider:
        target = step["target"]
        if target not in APRIL:
            continue
        mode = step["rate"]
        rec = hold.setdefault((target, mode), {})
        active = g["fold"] != step["training"]
        for code, values in views.items():
            rec.setdefault(code, np.full(values.shape, np.nan))[active] = values[active]

    @lru_cache(maxsize=2)
    def images(d):
        options, source = visible(d, g["u"], g["v"], g["dry"][g["use"]])
        assert source == prior["sources"][d]
        return options

    all_scores = {}
    for (target, mode), m in hold.items():
        assert all(np.isfinite(x).all() for x in m.values())
        item = all_scores.setdefault(target, {}).setdefault(mode, {})
        for support, (ok, agree, labels) in images(target).items():
            tested = item[support] = {}
            for name in regions:
                cell = g["groups"][name]
                use = ok & cell
                old = prior["days"][target][mode][support][name]
                assert (
                    int(use.sum()) == old["count"]
                    and int((use & ~agree).sum()) == old["conflict"]
                )
                costs = {}
                sensitivity = {}
                for sensor, wet in dict(labels, unanimous=labels["qa"]).items():
                    chosen = use & agree if sensor == "unanimous" else use
                    table = costs[sensor] = {
                        k: results(p, chosen, wet) for k, p in m.items()
                    }
                    n, f, l, _ = table["center"]
                    assert n == old[sensor]["n"] and f + l == old[sensor]["mapped"]
                for first, second in pairs:
                    uncertainty = bounds(m[first], m[second], use, agree, labels["qa"])
                    sensitivity[first + "_minus_" + second] = uncertainty
                    for sensor in labels:
                        _, a, b, c = costs[sensor][first]
                        _, x, y, z = costs[sensor][second]
                        for code, difference in [
                            ("errors", a + b - x - y),
                            ("square", c - z),
                        ]:
                            low, high = uncertainty[code]
                            assert low - 1.0e-7 <= difference <= high + 1.0e-7
                tested[name] = dict(
                    n=old["count"],
                    disputed=old["conflict"],
                    scores=costs,
                    bounds=sensitivity,
                )
    assert pins() == INITIAL
    return all_scores


def verdict(rows, base, name):
    counts = dict(
        labels=0,
        gains=0,
        no_component_loss=0,
        paired=0,
        worst_binary=0,
        worst_squared=0,
    )
    for group in rows.values():
        for mode in group.values():
            for detail in mode.values():
                row = detail["total"]
                for v in row["scores"].values():
                    _, a, b, c = v[base]
                    _, x, y, z = v[name]
                    counts["labels"] += 1
                    counts["gains"] += int(a + b > x + y and c > z)
                    counts["no_component_loss"] += int(a >= x and b >= y)
                bound = row["bounds"][base + "_minus_" + name]
                counts["paired"] += 1
                counts["worst_binary"] += int(bound["errors"][0] > 0)
                counts["worst_squared"] += int(bound["square"][0] > 0)
    counts["passed"] = (
        counts["labels"] == counts["gains"] == counts["no_component_loss"]
        and counts["paired"] == counts["worst_binary"] == counts["worst_squared"]
        and counts["paired"] > 0
    )
    return counts


def test():
    a = np.array([1.0, 0.5, 0.6, 0.7, 0.0])
    b = np.array([0.0, 0.4, 0.8, 0.3, 0.8])
    clear = np.array([True, True, True, True, False])
    agree = np.array([True, False, False, False, False])
    observed = np.array([True, True, False, True, False])
    interval = bounds(a, b, clear, agree, observed)
    for name in ("errors", "square"):
        values = []
        for assignment in product([False, True], repeat=3):
            y = observed.copy()
            y[1:4] = assignment
            _, u, v, w = results(a, clear, y)
            _, x, z, t = results(b, clear, y)
            values.append(u + v - x - z if name == "errors" else w - t)
        assert np.allclose([min(values), max(values)], interval[name])
    return dict(enumerated=8, both=True)


def run():
    g = geometry()
    comparison = [
        (k, "area") for k in ("center", "symmetric", "once", "single_symmetric")
    ]
    r = check_vectors(
        g, projected(g, footprint(g)), comparison, ["core", "fringe", "total"]
    )
    return dict(
        days=r,
        checks=test(),
        reference=sha(GEO / "flags.json"),
        projection=sha(HERE / "projection.json"),
        columns=["supported", "false wet", "missed wet", "squared sum"],
        gates={k: verdict(r, k, m) for k, m in comparison},
    )


if __name__ == "__main__":
    data = run()
    print(data["gates"])
    for d, v in data["days"].items():
        for mode, b in v.items():
            t = b["pair_clear"]["total"]
            print(
                d,
                mode,
                [
                    (k, sum(p["center"][1:3]) - sum(p["area"][1:3]))
                    for k, p in t["scores"].items()
                ],
                t["bounds"]["center_minus_area"],
            )
    emit(data, "labels")
