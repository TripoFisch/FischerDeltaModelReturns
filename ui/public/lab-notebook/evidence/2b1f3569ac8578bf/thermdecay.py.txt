"""Estimate thermal anomaly damping from local depth and weather forecasts."""

import os
from pathlib import Path

import harbortrend
import numpy as np
from fdmr_plugins.river_routing import heat
from origin import cross
from thermfront import run

MODES = ("damped", "initial", "permanent")


def survival(sensitivity, depth):
    """Remaining anomaly from the first predicted quarter, piecewise constant rate."""
    assert np.all(sensitivity >= 0) and np.all(depth > 0)
    rate = sensitivity / (heat.RHO_CP * depth)
    return np.exp(-900 * (np.cumsum(rate, axis=0) - rate[0]))


def decompose(pred, fraction):
    raw = pred["channel"]
    difference = pred["routine"] - raw
    initial = difference[0]
    change = difference - initial
    return {
        "damped": raw + fraction * difference,
        "initial": raw + fraction * initial + change,
        "permanent": raw + initial + fraction * change,
    }


def prepare(db, d, cols, times, values, meta, record=None):
    orig, log = harbortrend.prepare(db, d, cols, times, values, meta)
    case, packet, _, receipt = cross.prepare(
        d, Path(os.environ["W"]), Path(os.environ["X"])
    )
    _, water, _, _, g, w, sections, clock = case
    _, _, air = cross.inputs(case, packet, "C")
    assert receipt["cycle"] < packet["issue"] == times[0] - 900
    active = np.searchsorted(clock, times)
    np.testing.assert_array_equal(clock[active], times)
    assert np.all(air.future[active])
    used = [
        j
        for j, s in enumerate(cols["names"])
        if meta[s]["original"] or meta[s]["eligible"]
    ]
    codes = [g.channel_ids.index(cols["channel_ids"][i]) for i in used]
    area = sections.surface[np.ix_(active, codes)].astype(float)
    volume = w.volume[np.ix_(active, codes)].astype(float)
    assert np.all(area > 0.0) and np.all(volume > 0.0)
    depth = volume / area
    t = values[:, used].astype(float)
    q = np.stack(
        [
            (air.flux(i, v - 0.1) - air.flux(i, v + 0.1)) / 0.2
            for i, v in zip(active, t, strict=True)
        ]
    )
    f = survival(q, depth)
    assert np.all(np.diff(f, axis=0) <= 0) and np.all(f[0] == 1.0)
    log.update({"water": water, "cycle": int(receipt["cycle"]), "ranges": {}})
    indices = {}
    for n, j in enumerate(used):
        s = cols["names"][j]
        indices[s] = n
        if record is not None:
            record[s] = f[:, n]
        log["ranges"][s] = {
            "q_w_m2_k": [float(q[:, n].min()), float(q[:, n].max())],
            "depth_m": [float(depth[:, n].min()), float(depth[:, n].max())],
            "remaining": [float(f[i, n]) for i in (0, 95, 671, -1)],
        }

    def apply(site, pred, detail):
        orig(site, pred, detail)
        pred.update(decompose(pred, f[:, indices[site]]))
        for k in MODES:
            assert (
                np.isfinite(pred[k]).all()
                and -2 <= pred[k].min() <= pred[k].max() <= 45
            )

    return apply, log


if __name__ == "__main__":
    run("thermdecay", prepare)
