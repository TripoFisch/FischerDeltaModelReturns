"""Force late and missing source observations for the solar and tidal estimates."""

import os
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import numpy as np
from clockgrid import donor_inputs, local_state
from dailyrange import fast_terms, fit
from fdmr_plugins.river_routing.heat import RHO_CP
from jointlag import effect
from networklag import SITES, latest, setup
from point_shadow import Source, estimate
from scenes import compose
from targets import LAYOUT, U, campaign, each

METHODS = ("channel", "hold", "rolling", "joint", "volume")
OMIT = ("all", *SITES)


def donors(day, params, h):
    with patch.object(campaign, "LOCAL", Path(os.environ["WX"])):
        meta, x, data = setup(day)
    assert meta["issue"] == params[0]["issue"]
    issued = replace(params[4], cutoff=meta["issue"] - 3600 * h)
    issued.check(x["times"])
    masked = x.copy()
    masked["observed"] = np.where(
        (x["history"] <= issued.cutoff)[:, None], x["observed"], np.nan
    )
    recorded = local_state(masked, h)
    groups, increments = donor_inputs(masked, data, h)
    feeds = {}
    for s in SITES:
        ch = LAYOUT["cdec:" + s]["channel"]
        if ch in groups:
            stamp = recorded[s][2]
            feeds[ch] = (Source(stamp), increments[ch]["tendency"])
            assert stamp <= issued.cutoff
    return issued, feeds


def clipped(frame, end):
    clock = frame.observed_clock
    data = np.where(clock <= end, frame.observed, np.nan)
    stamp, y = latest(clock, data, end)
    result = fit((clock - frame.issue) / 3600, data)
    if result is None or stamp is None:
        return None
    coef, _, _ = result
    cycle = fast_terms(
        (frame.t - frame.issue) / 3600, (stamp - frame.issue) / 3600, coef, None
    )
    return replace(
        frame,
        observed=data,
        last=stamp,
        anchor=y,
        daily=cycle["diurnal"],
        lunar=cycle["lunar"],
    )


def cases(frame, name, eligible):
    forecasts = {}
    details = {}
    for h, (clock, peers) in eligible.items():
        altered = clipped(frame, clock.cutoff)
        if altered is None:
            return None
        # The fitted cycle changes are independent of the slow donor trend.
        # Remove the trend entirely here. Supply the authorized one separately.
        applied = replace(altered, trend=np.zeros_like(altered.trend))
        changes, debug = effect(applied, name)
        corrections = {key: changes[key] - applied.base for key in METHODS[3:]}
        veto = [key for key in corrections if "fallback" in debug[key]]
        target = LAYOUT[name]["channel"]
        depth = frame.stage_volume[672:] / frame.area[672:]
        claims = {}
        for omitted in OMIT:
            removed = (
                () if omitted == "all" else (LAYOUT["cdec:" + omitted]["channel"],)
            )
            chosen = {k: v for k, v in peers.items() if k not in removed}
            guess, proof = estimate(
                clock,
                frame.t,
                target,
                applied.anchor,
                Source(applied.last),
                chosen,
                frame.thermal,
                applied.fast,
                frame.energy,
                depth,
                frame.wind_loss,
                RHO_CP,
                rolling=True,
            )
            assert not proof["issued"] and proof["missing_thermometer_receipt"]
            adjusted = [
                guess + c if not proof["fallback"] else guess
                for c in corrections.values()
            ]
            forecasts[str(h) + "_" + omitted] = np.array([guess, *adjusted])
            claims[omitted] = proof["donors"]
        forecasts["hold" + str(h)] = np.full_like(frame.t, applied.anchor, dtype=float)
        details[str(h)] = {
            "last": applied.last,
            "donors": claims,
            "cycle_fallback": veto,
        }
    return forecasts, details


def rmse(y, x):
    return np.sqrt(np.mean((x - y) ** 2, axis=-1))


def run():
    raw = {"archive": campaign.ARCHIVE, "methods": METHODS, "omit": OMIT, "issues": {}}
    for d, params, db, source in each():
        prepared = {h: donors(d, params, h) for h in (0, 4)}
        report = {}
        for name, (controls, _, idx, y, lead) in source.items():
            frame = compose(db, name, params)
            result = cases(frame, name, prepared)
            if result is None:
                report[name] = None
                continue
            fc, notes = result
            np.testing.assert_allclose(
                fc["0_all"][0], controls["rolling"], rtol=0, atol=1e-8
            )
            assert all(
                np.isfinite(x).all() and -2 <= x.min() <= x.max() <= 45
                for x in fc.values()
            )
            series = {
                str(h): [
                    float(rmse(y, fc["hold" + str(h)][idx])),
                    *[rmse(y, fc[str(h) + "_" + k][:, idx]).tolist() for k in OMIT],
                ]
                for h in prepared
            }
            report[name] = {
                "notes": notes,
                "scores": series,
                "n": len(y),
                "channel": float(rmse(y, frame.thermal[idx])),
            }
        raw["issues"][d] = {
            "receipt": params[0]["extended"],
            "issue": frame.issue,
            "dates": {
                str(h): {str(k): v[0].sampled for k, v in levels.items()}
                for h, (clock, levels) in prepared.items()
            },
            "sites": report,
        }
    campaign.save(U / "jointclock.json", raw)


if __name__ == "__main__":
    run()
