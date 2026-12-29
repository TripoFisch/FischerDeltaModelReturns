"""Reconstruct perturbed inputs and stress the paired-hour mask."""

import numpy as np

from archive_hw import CONTROL, DAY, inputs, paired, read, save, scenarios
from heat_age import generate
from score_hw import compact, grade, summarize
from stores import CLOCK, equilibrium


def shifted(x, delta):
    # Exact affine response of seasonal_memory and weather_memory to a
    # uniform calibration shift of all input samples and short-period anchors.
    result = dict(x)
    result["history"] = x["history"] + delta
    result["cycles"] = x["cycles"] + delta
    fits = inputs()
    r = x["ref"].copy()
    r += delta
    for j, name in enumerate(x["names"]):
        model, heat = fits[name]
        if model is None:
            continue
        mask = x["active"][:, j]
        age = (x["clock"][mask] - x["latest"][mask, j]) / DAY
        t = CLOCK + age[:, None, None]
        relative = model.confidence * (model.daily_retention**t - 1)
        r[mask, j, :, :, 1] += delta * relative
        rel_heat = relative + 0.5 * heat.retention**CLOCK * (
            heat.retention**t - 1 - relative
        )
        r[mask, j, :, :, 2:] += delta * rel_heat[..., None]
    result["ref"] = r
    return result


def altered(x):
    obs = x["truth"]
    count = np.isfinite(obs).sum(axis=-1, keepdims=True)
    avg = np.nansum(obs, axis=-1, keepdims=True) / np.maximum(count, 1)
    whole = dict(x, truth=np.where(count == 24, obs, np.nan))
    stable = dict(
        x, truth=np.broadcast_to(np.where(count >= 18, avg, np.nan), obs.shape)
    )
    for key, g in (
        ("-0.3", shifted(x, -0.3)),
        ("0.3", shifted(x, 0.3)),
        ("complete", whole),
        ("fullday", stable),
    ):
        g["error"] = np.stack(
            [paired(g["ref"][..., j], g["truth"]) for j in range(len(CONTROL))], -1
        )
        yield key, g


def run():
    prior = read("full-thermal.json")
    methods = {"transition", "overlap", "advection"}
    raw = {}
    dif = []
    for year, season, x in scenarios():
        for key, g in altered(x):
            store = raw.setdefault(key, {})
            from itertools import chain

            for name, p in chain(
                generate(year, season, g), equilibrium(year, season, g)
            ):
                if name not in methods:
                    continue
                details, _, _ = grade(year, season, g, name, p)
                store.setdefault(name, {}).update(details)
                if season == "summer" and key.endswith("0.3"):
                    for group in ("interior", "rivers"):
                        q = details[f"{year}-{season}-{group}-all"]
                        previous = prior[str(year)]["groups"][group]["shifts"][key][
                            "scores"
                        ]
                        for model in ("short", "smooth"):
                            for lag in ("whole", "week2", "day14"):
                                for metric, target in previous[lag][model].items():
                                    dif.append(abs(q[model][lag][metric] - target))
                                assert max(dif) < 1e-9
    summary = {"prior_max_difference": max(dif)}
    for key, v in raw.items():
        rows = summary[key] = {}
        for name, details in v.items():
            rows[name] = summarize(name, details)
            print(
                key,
                name,
                [
                    (round(float(s["pct"]), 2), s["all_safe"])
                    for s in rows[name].values()
                ],
            )
            compact(f"stress-{key}-{name}.json", details, f"stress-{key}-controls.json")
    save("sensor.json", summary)


if __name__ == "__main__":
    run()
