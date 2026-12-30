"""Hold the launch fixed while restricting thermometer histories to a single cutoff."""

from dataclasses import replace

import numpy as np
from fdmr_plugins.river_routing.heat import RHO_CP
from jointclock import clipped, donors
from jointlag import effect as joint
from point_shadow import Source, estimate
from scenes import compose, transport
from targets import LAYOUT, U, campaign, each
from tidalreach import metrics

CORE = ("channel", "hold", "rolling", "joint", "volume")
BANDS = ("all", "day_one", "days_8_14", "changes")


def projected(frame, name, clock, feeds):
    v = clipped(frame, clock.cutoff)
    assert v is not None and v.last <= clock.cutoff
    ch = LAYOUT[name]["channel"]
    depth = v.stage_volume[672:] / v.area[672:]
    movement = [y for q, (_src, y) in feeds.items() if q != ch]
    assert len(movement) >= 3
    steps = np.median(movement, axis=0)
    r = replace(v, steps=steps, trend=transport(v.response, steps))
    check, proof = estimate(
        clock,
        r.t,
        ch,
        r.anchor,
        Source(r.last),
        feeds,
        r.thermal,
        r.fast,
        r.energy,
        depth,
        r.wind_loss,
        RHO_CP,
        rolling=True,
    )
    assert not proof["issued"] and not proof["fallback"]
    np.testing.assert_allclose(check, r.base, rtol=0, atol=1e-10)
    amended, debug = joint(r, name)
    assert "fallback" not in debug["joint"]
    controls = {
        "channel": r.thermal,
        "hold": np.full_like(r.thermal, r.anchor),
        "rolling": r.base,
        "joint": amended["joint"],
        "volume": amended["volume"],
    }
    return r, controls


def run(study, modes, effect):
    methods = (*CORE, *modes)
    raw = {"archive": campaign.ARCHIVE, "methods": methods, "issues": {}}
    for day, params, db, source in each():
        prepared = {str(h): donors(day, params, h) for h in (0, 4)}
        report = {}
        for name, (_, _, index, y, lead) in source.items():
            frame = compose(db, name, params)
            report[name] = {}
            for h, (clock, feeds) in prepared.items():
                r, controls = projected(frame, name, clock, feeds)
                changed, details = effect(r, name, clock, controls)
                candidates = controls | changed
                assert tuple(candidates) == methods
                vals = np.array(list(candidates.values()))
                assert np.isfinite(vals).all() and vals.min() >= -2 and vals.max() <= 45
                series = metrics(y, lead, vals[:, index])
                row = {k: [series[k]["n"], *series[k]["rmse"]] for k in BANDS}
                report[name][h] = {"latest": r.last, "scores": row, "details": details}
        raw["issues"][day] = {
            "receipt": params[0]["extended"],
            "issue": params[0]["issue"],
            "sites": report,
        }
    campaign.save(U / (study + ".json"), raw)
