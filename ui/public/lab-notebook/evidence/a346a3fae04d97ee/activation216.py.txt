"""Diagnose the erased range of wetting thresholds on a flat water survey."""

import numpy as np
from scipy.ndimage import median_filter, label as component_label

from banks216 import inputs, score, METRICS, majority, offsets
from geometry216 import geometry, relief, masks
from storage216 import Storage
from sources216 import HERE, read, digest, report

PLATEAU = 3.89


def thresholds(records):
    # A strictly rising waterline over the range of observed heights. No
    # target outcome, target-time slope or prior pond state enters this fit.
    items = sorted(records.values(), key=lambda row: row["stage"])
    ok, y = (np.stack(v) for v in zip(*(r["qa"] for r in items)))
    n = ok.sum(axis=0)
    h = np.array([r["stage"] for r in items])
    levels = np.unique(
        np.r_[PLATEAU, h.min() - 0.01, h.max() + 0.01, (h[1:] + h[:-1]) / 2]
    )
    levels = levels[np.argsort(abs(levels - PLATEAU), kind="stable")]
    error = np.stack(
        [np.sum(ok & ((h[:, None, None] > k) != y), axis=0) for k in levels]
    )
    optimal = error.min(axis=0)
    fit = levels[error.argmin(axis=0)]
    supported = n >= 3
    fit[~supported] = PLATEAU
    fixed = 2 * (y & ok).sum(axis=0) > n
    diagnostic = dict(
        n=len(items),
        h_min=float(h.min()),
        h_max=float(h.max()),
        unknown=int((~supported).sum()),
        nonmonotone=int((optimal > 0).sum()),
        nonmonotone_errors=int(optimal.sum()),
        uncertain_tie=int(((error == optimal).sum(axis=0) > 1).sum()),
        ordered_stage_m=h.tolist(),
    )
    return fit, fixed, supported, diagnostic


def upscale(y):
    return np.repeat(np.repeat(y, 3, axis=0), 3, axis=1)


def fold(training, z, m):
    fit, constant, known, detail = thresholds(training)
    reverse, fixed_back, _, _ = thresholds(dict(reversed(list(training.items()))))
    assert np.array_equal(fit, reverse) and np.array_equal(constant, fixed_back)
    varied = np.rint(z * 100) == 389
    changed = varied & upscale(known)
    smooth = median_filter(fit, size=3, mode="nearest")
    profiles = {}

    def apply(a):
        return np.where(changed, upscale(a), z)

    bed = apply(fit)
    assert np.array_equal(bed[~changed], z[~changed])
    variants = {
        "connected": (z, "tule"),
        "placed": (bed, "tule"),
        "smooth": (apply(smooth), "tule"),
        "multiple": (bed, "area"),
    }
    for key, (control, origin) in variants.items():
        surface, core, s = geometry(control, m, origin)
        assert np.all(control <= surface) and not np.any(
            np.isfinite(surface[m["barrier"]])
        )
        assert not np.any(core & np.isfinite(s))
        profiles[key] = surface
    profiles["direct"] = np.where(~m["barrier"], bed, np.inf)
    # Check a reachability proof independent of the priority queue.
    levels = np.unique([r["stage"] for r in training.values()])
    for h in levels:
        l, n = component_label((bed < h) & ~m["barrier"])
        seen = np.zeros(n + 1, bool)
        seen[l[m["tule"]]] = True
        seen[0] = False
        assert np.array_equal(profiles["placed"] < h, seen[l])
    # This is the volume one would IMPLY by using a threshold as bed height.
    # It is not a hydraulic model or a recommendation to use that geometry.
    detail.update(
        percentiles_m=np.percentile(bed[changed], [0, 5, 25, 50, 75, 95, 100]).tolist(),
        assigned=int(changed.sum()),
        lowered=int((bed < z - 1.0e-4).sum()),
        raised=int((bed > z + 1.0e-4).sum()),
    )
    return profiles, constant, detail


def aggregate(tests):
    output = {}
    for group in ["2017", "2019", "2023", "high", "low", "all"]:
        bygroup = output[group] = {}
        for name, row in tests.items():
            if not (
                name.startswith(group)
                or group == "all"
                or (group == "low" and row["q"] <= 100)
                or (group == "high" and row["q"] > 100)
            ):
                continue
            for tag, stats in row["scores"].items():
                for model, metrics in stats.items():
                    t = bygroup.setdefault(tag, {}).setdefault(model, [0, 0, 0])
                    t[0] += metrics[0]
                    t[1] += metrics[4]
                    t[2] = round(t[1] / t[0], 6)
    passed = []
    for name in ("direct", "placed", "multiple", "smooth"):
        wins = lambda group, tag, baseline: (
            output[group][tag][name][1] < output[group][tag][baseline][1]
        )
        if (
            all(
                wins(g, "qa", b)
                for g in ("2017", "2019", "2023")
                for b in ("connected", "static", "offset")
            )
            and all(
                wins("2023", "spectral", b) for b in ("connected", "static", "offset")
            )
            and all(
                output[g]["qa"][name][1] <= output[g]["qa"]["connected"][1]
                for g in ("high", "low")
            )
        ):
            passed.append(name)
    return output, passed


def fit_all():
    data = inputs()
    z = relief()["median"]
    known = offsets(data, z)
    _, m = masks()
    prior = read(HERE / "transfer.json")
    out = dict(
        source=digest(HERE / "transfer.json"),
        columns=METRICS,
        groups=["n", "wrong", "rate"],
        folds={},
        tests={},
    )
    for yr in sorted(known):
        training = {day: r for day, r in data.items() if day[:4] != yr}
        test = {day: r for day, r in data.items() if day[:4] == yr}
        assert not set(training) & set(test) and len(training) + len(test) == len(data)
        if yr == "2023":
            assert max(training) < min(test)
        maps, fixed, stats = fold(training, z, m)
        stats["training"] = sorted(training)
        out["folds"][yr] = stats
        curves = {k: Storage(a[np.isfinite(a)], [], 100.0) for k, a in maps.items()}
        for day, row in test.items():
            h = row["stage"]
            entry = out["tests"][day] = dict(
                stage_m=h, q=row["discharge"], votes={}, scores={}, hypothetical_m3={}
            )
            for key, a in maps.items():
                wet = a < h
                levels = curves[key]
                budget = sum(levels.volumes(h))
                assert abs(budget - np.maximum(h - a, 0.0).sum() * 100) < 1.0e-5
                if budget:
                    assert abs(levels.level(budget) - h) < 1.0e-7
                entry["hypothetical_m3"][key] = budget
                entry["votes"][key] = int(majority(wet).sum())
            for label, delta in [
                ("qa", 0.0),
                ("spectral", 0.0),
                ("lower", -0.12),
                ("higher", 0.12),
                ("buffer", 0.0),
            ]:
                op = "qa" if delta else label
                predicted = {k: majority(a < h + delta) for k, a in maps.items()}
                predicted.update(
                    static=majority(m["area"]),
                    constant=fixed,
                    offset=majority(
                        maps["connected"] < row["station"] + known[yr] + delta
                    ),
                )
                measured = entry["scores"][label] = {
                    k: score(*row[op], a) for k, a in predicted.items()
                }
                earlier = prior["days"][day]["stated" if not delta else label][op]
                for key in ("connected", "static"):
                    assert measured[key] == earlier[key]
                if not delta:
                    assert (
                        measured["offset"]
                        == prior["days"][day]["other_winters"][op]["connected"]
                    )
            flat = np.rint(z * 100) == 389
            changed = (maps["placed"] < h) != (maps["connected"] < h)
            entry["unaltered_ground_changes"] = int((changed & ~flat).sum())
    out["totals"], out["passing"] = aggregate(out["tests"])
    return out


if __name__ == "__main__":
    assert __debug__
    value = fit_all()
    print("accepted", value["passing"])
    for group, record in value["totals"].items():
        print(group, {k: round(v[2] * 100.0, 2) for k, v in record["qa"].items()})
    print(
        "spectral 2023",
        {
            k: round(v[2] * 100.0, 2)
            for k, v in value["totals"]["2023"]["spectral"].items()
        },
    )
    report(value, "activation")
