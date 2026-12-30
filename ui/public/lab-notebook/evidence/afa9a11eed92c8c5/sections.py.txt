"""Separate diagnostic conditioning on later measurements from forecast inputs."""

import numpy as np
from scenes import compact, compose
from targets import BASE, LAYOUT, U, campaign, each


def fraction(name, length, layout=LAYOUT):
    loc = layout[name]
    position = loc.get("position_m", loc.get("hydraulic_m"))
    if not 0 <= position <= length:
        raise ValueError("Location out of reach")
    return position / length


def through(frame, name):
    pos = fraction(name, frame.length)
    return frame.hydraulic @ np.array([1 - pos, pos])


def masks(frame, name):
    flow = through(frame, name)[672:]
    return {
        "forward": flow > 0,
        "reverse": flow < 0,
        "zero": flow == 0,
        "illuminated": frame.sun[672:] > 0,
        "dark": frame.sun[672:] <= 0,
    }


def summary(y, values):
    if not len(y):
        return None
    return [len(y), *np.sqrt(np.mean((values - y) ** 2, axis=1)).tolist()]


def retained(frame, name, index, y, x):
    return {
        k: summary(y[m[index]], x[:, m[index]]) for k, m in masks(frame, name).items()
    }


def review(study, modes, calc, describe=retained):
    methods = (*BASE, *modes)
    rec = {"archive": campaign.ARCHIVE, "methods": methods, "issues": {}}
    for day, params, db, source in each():
        reports = {}
        for name, (controls, _, index, y, lead) in source.items():
            frame = compose(db, name, params)
            np.testing.assert_allclose(
                frame.base, controls["rolling"], atol=1e-10, rtol=0
            )
            changed, meta = calc(frame, name, params, db)
            assert tuple(changed) == tuple(modes)
            candidates = controls | changed
            assert tuple(candidates) == methods
            x = np.array([candidates[k] for k in methods])
            assert np.isfinite(x).all() and x.min() >= -2 and x.max() <= 45
            sample = x[:, index]
            reports[name] = {
                "scores": compact(y, lead, sample),
                "details": meta,
                "phases": describe(frame, name, index, y, sample),
            }
        rec["issues"][day] = {
            "issue": params[0]["issue"],
            "receipt": params[0]["extended"],
            "sites": reports,
        }
    campaign.save(U / (study + ".json"), rec)
