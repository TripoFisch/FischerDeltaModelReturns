"""Use isolated thermal histories, then pool the resulting thermometer forecasts."""

import numpy as np
from jointclock import OMIT
from pairedair import rebuild
from physicalshadow import ingredients
from scenes import compose
from targets import LAYOUT, U, campaign, each
from thermal_point import estimate
from tidalreach import metrics

CORE = ("water", "hold", "rolling", "physical", "matched", "pair")
BANDS = ("all", "day_one", "days_8_14", "changes", "day_14")
RUNS = ("original", "regional", "difference")


def members(name, db, schedules):
    table = {"0": {}, "4": {}}
    for driver in RUNS:
        params, hyp = schedules[driver]
        state = compose(db, name, params)
        for h, (clock, feeds) in hyp.items():
            t, r, z = ingredients(state, name, clock, feeds)
            predictions = {}
            for key in OMIT:
                skip = () if key == "all" else (LAYOUT["cdec:" + key]["channel"],)
                members = [a for a in z if a.channel not in skip]
                trial = estimate(t, r, members, allow_unverified_archive=True)
                assert trial.missing_receipts and not trial.issued
                predictions[key] = trial.temperature_c
            table[str(h)][driver] = (r, predictions)
    return table


def assess(controls, record, idx, y, lead, alternate):
    local, phys = record["original"]
    a, regional = record["regional"]
    b, daily = record["difference"]
    paired = {m: 0.5 * (regional[m] + daily[m]) for m in OMIT}
    current = local.observations_c
    snapshot = current[np.isfinite(current)][-1]
    water = local.water_c
    match = 0.5 * (a.water_c + b.water_c)
    choice = paired["all"]
    out = {
        "water": water,
        "hold": np.full_like(water, snapshot),
        "rolling": controls,
        "physical": phys["all"],
        "matched": match,
        "pair": choice,
    }
    info = {}
    if alternate:
        for k, v in alternate(regional["all"], daily["all"]).items():
            assert np.isfinite(v).all() and v.min() >= -2 and v.max() <= 45
            out[k] = v
    else:
        info["omissions"] = {
            k: float(np.sqrt(np.mean((v[idx] - y) ** 2)))
            for k, v in paired.items()
            if k != "all"
        }
    scores = metrics(y, lead, np.array(list(out.values()))[:, idx])
    return {
        "band": {
            b: ([scores[b]["n"], *scores[b]["rmse"]] if scores[b] else None)
            for b in BANDS
        },
        **info,
    }


def run(study="pairshadow", modes=(), alternate=None):
    from clockset import projected

    raw = {"archive": campaign.ARCHIVE, "methods": (*CORE, *modes), "issues": {}}
    for d, params, db, source in each():
        sched = rebuild(d, params)
        reports = {}
        for name, (_, _, idx, y, lead) in source.items():
            fields = members(name, db, sched)
            original = compose(db, name, params)
            reports[name] = {}
            for h, values in fields.items():
                r, _ = projected(original, name, *sched["original"][1][int(h)])
                reports[name][h] = assess(r.base, values, idx, y, lead, alternate)
        raw["issues"][d] = {
            "sites": reports,
            "issue": params[0]["issue"],
            "receipt": params[0]["extended"],
        }
    campaign.save(U / (study + ".json"), raw)


if __name__ == "__main__":
    run()
