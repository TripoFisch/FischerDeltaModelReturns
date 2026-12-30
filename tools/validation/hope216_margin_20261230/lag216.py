"""Test effective stage memory under equal date support. No inferred exchange volume."""

from itertools import combinations

import numpy as np

from banks216 import inputs, majority, offsets, score
from geometry216 import relief, geometry, masks
from activation216 import thresholds, upscale
from curves216 import ranks, calibration, routes
from sources216 import HERE, report, read, digest

OPTIONS = ("instant", "symmetric", "day", "drain", "fill", "peak")


def paired(data, histories):
    matches = []
    for a, b in combinations(sorted(data), 2):
        x, y = data[a], data[b]
        if abs(x["stage"] - y["stage"]) > 0.12:
            continue
        ok = x["qa"][0] & y["qa"][0]
        frac = lambda r: float(np.mean(r["qa"][1][ok]))
        matches.append(
            dict(
                days=[a, b],
                level_m=[x["stage"], y["stage"]],
                delta_m=[histories[d]["change_m"] for d in (a, b)],
                clear=int(ok.sum()),
                fraction=[frac(x), frac(y)],
            )
        )
    return matches


def simulate(data, series, z, m):
    allowed = {
        day: d
        for day, d in data.items()
        if series.get(day, {}).get("support", {}).get("available")
    }
    surface = geometry(z, m)[0]
    unresolved = np.rint(z * 100) == 389
    flat = unresolved & np.isfinite(surface)
    years = sorted(set(day[:4] for day in allowed))
    assert len(years) == 3 and len(allowed) >= 8
    stats = dict(
        support=sorted(allowed),
        pairs=paired(allowed, series),
        trials={},
        scores={},
        passes=[],
    )
    prior = read(HERE / "transfer.json")
    for branch in OPTIONS:
        shifted = {}
        for day, observed in allowed.items():
            levels = series[day]["levels_m"]
            assert abs(levels["instant"] - observed["stage"]) < 1.0e-8
            dt = levels[branch] - observed["stage"]
            shifted[day] = dict(
                observed, stage=levels[branch], station=observed["station"] + dt
            )
        adjust = offsets(shifted, z)
        trials = stats["trials"][branch] = {}
        for year in years:
            training = {k: v for k, v in shifted.items() if k[:4] != year}
            dates = {k: v for k, v in shifted.items() if k[:4] == year}
            fit, _, known, _ = thresholds(training)
            altered = np.where(unresolved & upscale(known), upscale(fit), z)
            placed = geometry(altered, m)[0]
            rank = ranks(training, flat, m["tule"])[0]["frequency"]
            xx, yy, _ = calibration(training, flat, "stage")
            for day, case in dates.items():
                h = case["stage"]
                candidate = routes(
                    z, flat, m["barrier"], m["tule"], rank, h, h, xx, yy
                )[0]
                estimates = dict(
                    banks=majority(surface < h),
                    offset=majority(surface < case["station"] + adjust[year]),
                    threshold=majority(placed < h),
                    frequency=candidate,
                )
                summary = trials[day] = {}
                for mode in ("qa", "spectral"):
                    summary[mode] = {
                        k: score(*case[mode], value)[:5]
                        for k, value in estimates.items()
                    }
                    if branch == "instant":
                        assert (
                            list(summary[mode]["banks"])
                            == prior["days"][day]["stated"][mode]["connected"][:5]
                        )
        rates = stats["scores"][branch] = {}
        for period in [*years, "low", "high", "all"]:
            dates = [
                k
                for k, v in allowed.items()
                if period == "all"
                or k.startswith(period)
                or (period == "low" and v["discharge"] <= 100)
                or (period == "high" and v["discharge"] > 100)
            ]
            rates[period] = {}
            for op in ("qa", "spectral"):
                r = rates[period][op] = {}
                for model in ("banks", "offset", "threshold", "frequency"):
                    groups = [trials[day][op][model] for day in dates]
                    r[model] = sum(v[4] for v in groups)
    for branch in OPTIONS[1:]:
        for model in ("banks", "offset", "threshold", "frequency"):

            def change(k, op="qa"):
                return (
                    stats["scores"][branch][k][op][model]
                    - stats["scores"]["instant"][k][op][model]
                )

            if (
                max(change(k) for k in years) < 0
                and change("2023", "spectral") < 0
                and change("high") <= 0
            ):
                stats["passes"].append([branch, model])
    return stats


def run():
    federal = read(HERE / "memory.json")["dates"]
    regional = read(HERE / "statememory.json")["methods"]
    data = inputs()
    z = relief()["median"]
    _, m = masks()
    out = dict(
        sources={
            k: digest(HERE / (k + ".json"))
            for k in ("memory", "statememory", "transfer")
        },
        columns=["count", "wet", "false_wet", "false_dry", "wrong"],
        comparisons={},
    )
    for label, series in [("federal", federal), *regional.items()]:
        result = simulate(data, series, z, m)
        out["comparisons"][label] = result
        print(label, len(result["support"]), result["passes"])
        for branch, r in result["scores"].items():
            print(branch, list(r["all"]["qa"].values()))
    return out


if __name__ == "__main__":
    assert __debug__
    report(run(), "lag")
