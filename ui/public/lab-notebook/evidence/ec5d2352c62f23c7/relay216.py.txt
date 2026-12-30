"""Paired thresholds for temporary ponding. A wet mask carries no inferred storage."""

import numpy as np
from scipy.ndimage import binary_propagation, median_filter
from activation216 import PLATEAU, upscale
from banks216 import inputs, majority, score
from geometry216 import geometry, masks, relief
from sources216 import HERE, digest, read, report


def calibrate(training, series, penalty):
    date = sorted(training)
    x, y = (np.stack(u) for u in zip(*(training[d]["qa"] for d in date)))
    h, p = (
        np.array([series[d]["levels_m"][which] for d in date])[:, None, None]
        for which in ("instant", "peak")
    )
    assert np.all(p >= h)
    z = np.unique(np.r_[h.ravel(), p.ravel()])
    levels = np.unique(
        np.r_[PLATEAU, z.min() - 0.01, (z[1:] + z[:-1]) / 2, z.max() + 0.01]
    )
    choices = [
        (abs(a - PLATEAU) + abs(b - PLATEAU), a, b)
        for a in levels
        for b in levels
        if b <= a
    ]
    cost = np.full(x.shape[1:], np.inf)
    opening = np.full_like(cost, PLATEAU)
    draining = np.full_like(cost, PLATEAU)
    known = x.sum(axis=0) >= 3
    for _, a, b in sorted(choices):
        misses = np.sum(x & (((p > a) & (h > b)) != y), axis=0)
        change = misses + penalty * (a != b)
        less = known & (change < cost)
        opening[less] = a
        draining[less] = b
        cost[less] = change[less]
    assert np.all(opening >= draining)
    return opening, draining, known


def trial(opened, close, seeds, h, p):
    assert np.isfinite(h) and p >= h and np.all(opened >= close)
    available = opened < p
    wet = available & (close < h)
    connected = binary_propagation(wet & seeds, mask=wet)
    assert not np.any(connected & ~wet) and not np.any(wet & ~available)
    return wet, connected


def checks():
    a = np.array([[2.0, 4.0, 4.0, np.inf, 2.0]])
    b = np.array([[2.0, 4.0, 2.0, 0.0, 0.0]])
    # Solid sill leaves no route to last cell at any height.
    a[0, -1] = np.inf
    source = np.array([[True, False, False, False, False]])
    step = lambda h, p: [int(y.sum()) for y in trial(a, b, source, h, p)]
    assert step(0.0, 7.0) == [0, 0] and step(3.0, 3.0) == [1, 1]
    assert step(4.0, 4.0) == [1, 1] and step(5.0, 5.0) == [3, 3]
    assert step(3.0, 5.0) == [2, 1] and step(1.0, 5.0) == [0, 0]
    return True


def annual(data, series, control, pairs, z, m):
    allowed = control["support"]
    test = {d: {} for d in allowed}
    folds = {}
    for year in ("2017", "2019", "2023"):
        ref = {k: data[k] for k in allowed if k[:4] != year}
        hold = [k for k in allowed if k[:4] == year]
        assert not set(hold) & set(ref)
        if year == "2023":
            assert max(ref) < min(hold)
        cases = folds[year] = {"training": sorted(ref)}
        a, b, loc = calibrate(ref, series, 1)
        x, y, _ = calibrate(ref, series, 0)
        smooth = lambda arr: median_filter(arr, size=3, mode="nearest")
        unresolved = (np.rint(z * 100) == 389) & upscale(loc)
        for label, u, v in [
            ("relay", a, b),
            ("free", x, y),
            ("smooth", smooth(a), smooth(b)),
        ]:
            level = lambda elevation: np.where(unresolved, upscale(elevation), z)
            opening, closing = level(u), level(v)
            passage, source, _ = geometry(opening, m)
            assert np.all(~np.isfinite(passage[m["barrier"]]))
            cases[label] = dict(
                split=int((opening > closing).sum()),
                eligible=int(unresolved.sum()),
                max_difference_m=float((opening - closing).max()),
            )
            for day in hold:
                t = series[day]["levels_m"]
                assert abs(t["instant"] - data[day]["stage"]) < 1.0e-8
                wet, contact = trial(passage, closing, source, t["instant"], t["peak"])
                test[day].update(
                    {label: majority(wet), label + "_contact": majority(contact)}
                )
    arms = list(test[allowed[0]])
    row = {"folds": folds, "dates": {}, "direction": [], "totals": {}, "passed": []}
    for d in allowed:
        t = series[d]["levels_m"]
        one = row["dates"][d] = dict(
            now_m=t["instant"], peak_m=t["peak"], q=data[d]["discharge"], scores={}
        )
        for op in ("qa", "spectral"):
            one["scores"][op] = {
                name: score(*data[d][op], value)[:5] for name, value in test[d].items()
            }
    for pair in pairs:
        if not pair["opposite"]:
            continue
        a, b = pair["days"]
        item = {"dates": [a, b]}
        for op in ("qa", "spectral"):
            valid = data[a][op][0] & data[b][op][0]
            diff = lambda u, v: int((u & valid).sum()) - int((v & valid).sum())
            item[op] = {"observed": diff(data[a][op][1], data[b][op][1])}
            item[op].update({key: diff(test[a][key], test[b][key]) for key in arms})
        row["direction"].append(item)
    for group in ("2017", "2019", "2023", "high", "low", "all"):
        dates = [
            k
            for k in allowed
            if k.startswith(group)
            or group == "all"
            or (group == "high" and data[k]["discharge"] > 100)
            or (group == "low" and data[k]["discharge"] <= 100)
        ]
        summary = row["totals"][group] = {}
        for op in ("qa", "spectral"):
            costs = summary[op] = {
                name: sum(row["dates"][d]["scores"][op][name][4] for d in dates)
                for name in arms
            }
            costs["n"] = sum(int(data[d][op][0].sum()) for d in dates)
            for which in ("instant", "peak"):
                for name in ("banks", "offset", "threshold", "frequency"):
                    costs[which + "_" + name] = control["scores"][which][group][op][
                        name
                    ]
    for k in arms:

        def improve(period, op):
            e = row["totals"][period][op]
            return e[k] < min(e["instant_threshold"], e["peak_threshold"])

        good = all(improve(w, "qa") for w in ("2017", "2019", "2023")) and improve(
            "2023", "spectral"
        )
        direction = all(
            case[op]["observed"] * case[op][k] > 0
            for case in row["direction"]
            for op in ("qa", "spectral")
        )
        high = row["totals"]["high"]["qa"]
        if good and direction and high[k] <= high["instant_banks"]:
            row["passed"].append(k)
    return row


def run():
    result = {
        "checks": checks(),
        "error_columns": ["count", "wet", "false_wet", "false_dry", "wrong"],
        "source": {
            k: digest(HERE / (k + ".json")) for k in ("statememory", "lag", "temporal")
        },
        "clocks": {},
    }
    data = inputs()
    z = relief()["median"]
    _, m = masks()
    for label, history in read(HERE / "statememory.json")["methods"].items():
        control = read(HERE / "lag.json")["comparisons"][label]
        pairs = read(HERE / "temporal.json")["clocks"][label]["pairs"]
        row = annual(data, history, control, pairs, z, m)
        result["clocks"][label] = row
        print(label, row["passed"], row["direction"])
        for g, r in row["totals"].items():
            print(g, r["qa"])
    return result


if __name__ == "__main__":
    assert __debug__
    report(run(), "relay")
