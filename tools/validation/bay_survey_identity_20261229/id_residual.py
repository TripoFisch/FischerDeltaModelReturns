"""Reconstruct the old keyed control, then vary only evaluation weights or groups."""

from __future__ import annotations

import numpy as np
from sv_fold import fit
from sv_measure import year_of

from id_sources import (
    BYPASS,
    FREEPORT,
    WHEATLAND,
    archive,
    by,
    groups,
    keyed,
    previous,
    rows,
    save,
)

METER = ("area", "width", "depth", "bulk")
PICKS = (FREEPORT, WHEATLAND, BYPASS)
INFO = (
    "channel_stability",
    "channel_material",
    "channel_evenness",
    "horizontal_velocity_description",
    "vertical_velocity_description",
    "longitudinal_velocity_description",
)
CONTRAST = {
    "channel_stability": ("Firm", "Soft"),
    "channel_evenness": ("Even", "Uneven"),
    "horizontal_velocity_description": ("Even", "Uneven"),
    "vertical_velocity_description": ("Standard", "NonStandard"),
    "longitudinal_velocity_description": ("Steady", "Pulsating"),
}


def values(data, models):
    out = {}
    for v in data:
        if v.site not in models or not v.v.valid:
            continue
        model = models[v.site]
        a, w = model.area(v.m.flow), model.width(v.m.flow)
        x, y = np.log(a / v.m.area), np.log(w / v.m.width)
        out[v.id] = np.array([x, y, x - y, -x])
    return out


def rounded(a):
    return {k: float(z) for k, z in zip(METER, a, strict=True)}


def summarize(data, errors):
    if not data:
        return {"n": 0}
    all_e = np.stack([errors[v.id] for v in data])
    return {
        "n": len(data),
        "rmsle": rounded(np.sqrt(np.mean(all_e**2, axis=0))),
        "p50": rounded(100.0 * np.median(abs(np.expm1(all_e)), axis=0)),
    }


def grouped(units, errors):
    if not units:
        return {"groups": 0}
    mse = [np.mean(np.stack([errors[v.id] for v in g]) ** 2, axis=0) for g in units]
    return {"groups": len(mse), "rmsle": rounded(np.sqrt(np.mean(mse, axis=0)))}


def station_balance(data, errors):
    st = groups(data, "site")
    out = {"n": len(data), "sites": len(st)}
    if not st:
        return out
    for label in ("row", "visit", "measurement"):
        mses = {}
        for key, values in st.items():
            units = list(groups(values, "id" if label == "row" else label).values())
            weighted = grouped(units, errors)["rmsle"]
            mses[key] = np.array([weighted[k] for k in METER]) ** 2
        out[label] = rounded(np.sqrt(np.mean(list(mses.values()), axis=0)))
    out["pooled"] = summarize(data, errors)
    out["visits"] = len(groups(data, "visit"))
    out["measurements"] = len(groups(data, "measurement"))
    return out


def conditions(data, errors, field):
    result = {}
    cells = by(data, lambda v: v.props[field])
    for key, units in cells.items():
        stations = groups(units, "site")
        result[key] = {
            "n": len(units),
            "visits": len(groups(units, "visit")),
            "stations": len(stations),
            "measurements": len(groups(units, "measurement")),
        }
        if len(units) >= 8:
            result[key]["equal_station"] = grouped(list(stations.values()), errors)
    paired = {}
    if field in CONTRAST:
        left, right = CONTRAST[field]
        unique = {}
        for s, group in groups(data, "site").items():
            codes = by(group, lambda v: v.props[field])
            if not (codes[left] and codes[right]):
                continue
            a, b = (summarize(codes[name], errors) for name in (left, right))
            unique[s] = {
                "reference_n": a["n"],
                "other_n": b["n"],
                "delta": {k: b["rmsle"][k] - a["rmsle"][k] for k in METER},
            }
        paired = {
            "reference": left,
            "other": right,
            "pairs": len(unique),
            "site_changes": unique,
        }
        if unique:
            paired["median_change"] = {
                k: np.median([r["delta"][k] for r in unique.values()]) for k in METER
            }
    return {"classes": result, "paired": paired}


def yearly(all_records, year, errors):
    f = [r for r in all_records if year_of(r.t) == year]
    primary = [r for r in keyed(f) if r.id in errors]
    complete = [r for r in f if r.id in errors]
    singles = [u[0] for u in groups(complete, "visit").values() if len(u) == 1]
    measured = [u[0] for u in groups(complete, "measurement").values() if len(u) == 1]
    variants = {
        "keyed": primary,
        "all": complete,
        "single_complete_visit": singles,
        "single_complete_measurement": measured,
    }
    out = {}
    for key, g in variants.items():
        summary = station_balance(g, errors)
        sites = {
            s: station_balance([r for r in g if r.site == s], errors) for s in PICKS
        }
        out[key] = {
            "network": summary,
            "sites": sites,
            "without_freeport": station_balance(
                [v for v in g if v.site != FREEPORT], errors
            ),
        }
    old = previous("scores-" + str(year))["aggregate"]["production"]
    x = out["keyed"]["network"]
    for k in METER:
        np.testing.assert_allclose(x["row"][k], old[k]["rmsle"], atol=1.0e-10, rtol=0)
        assert x["n"] == old[k]["n"]
    return out, {field: conditions(primary, errors, field) for field in INFO}, primary


def main():
    models = {}
    for key in archive():
        shape, _ = fit(key, 2023)
        if shape:
            models[key] = shape.shape
    data = rows()
    errors = values(data, models)
    result = {}
    field = {}
    subset = []
    for year in (2023, 2024):
        result[year], field[year], picked = yearly(data, year, errors)
        subset += picked
    field["later"] = {name: conditions(subset, errors, name) for name in INFO}
    field["inventory"] = {
        name: {
            key: {
                "n": len(g),
                "sites": len(groups(g, "site")),
                "visits": len(groups(g, "visit")),
            }
            for key, g in by(data, lambda v, name=name: v.props[name]).items()
        }
        for name in INFO
    }
    save("weighting", result)
    save("conditions", field)
    for key, x in result.items():
        print(
            key,
            [
                (
                    name,
                    y["network"]["n"],
                    round(y["network"]["row"]["area"], 4),
                    round(y["network"]["visit"]["area"], 4),
                )
                for name, y in x.items()
            ],
        )


if __name__ == "__main__":
    main()
