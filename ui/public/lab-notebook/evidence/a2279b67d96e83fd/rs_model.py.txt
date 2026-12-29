"""Freeze gravity-fed and stored scenarios without a future air record."""

from unittest.mock import patch

import numpy as np
import rx_schedule
from rc_kernel import convolve
from rr_energy import U, light
from rx_schedule import aim, alternatives, stamp
from rz_flux import inlet
from rz_route import branch

from rs_data import KEYS

PRIMARY = ("three", "three", "step_one", "step_one", "step_one")


def calendar(y, t, temp):
    # Calendar steps are annual. Preserve and verify the original equations
    # before using the same dates in the two earlier source archives.
    fields = {"start": t, "history": np.stack([temp, temp], axis=-1)[:, None, :]}

    def annual(year):
        assert year in (2021, 2022, 2023)
        return np.array([stamp(f"{year}-{s}") for s in rx_schedule.OFFSETS])

    with patch.object(rx_schedule, "marks", annual):
        options = alternatives(y, fields)
        objective = aim(y, t)[:, 1:]
    if y == 2023:
        for k, v in alternatives(y, fields).items():
            np.testing.assert_array_equal(v, options[k])
    return {
        "step": options["step"],
        "target": options["target"],
        "band": options["band"],
        "limited": options["partial"],
        "three": options["bounded_early_3"],
        "seven": options["bounded_early_7"],
    }, objective


def configuration(x):
    temp = x["FTA25"][:, None]
    total = x["THA85"][:, None]
    low = x["TFB20"] + x["ORF20"]
    f = {k: x[k] for k in ("TAB15", "TAB272", "TFB20", "ORF20", "ORF25")}
    f.update(
        FTA=temp[:, 0],
        FRA=x["FRA25"],
        checked_total=total[:, 0],
        total=np.broadcast_to(total, (len(temp), 14)),
        riffle=np.broadcast_to(x["FRA25"][:, None], (len(temp), 14)),
        branch=np.broadcast_to(temp[:, None, :], (len(temp), 3, 14)),
    )
    rate, weight, admit, gain, _ = branch(f, False)
    low_valid = (
        (low > 0)
        & np.isfinite(low + x["ORF25"])
        & (x["ORF20"] >= 0)
        & (x["TFB20"] >= 0)
    )
    return rate, weight, admit, gain, low_valid


def predict(y, x):
    inlet_change, objective = calendar(y, x["start"], x["ORF25"])
    q, w, ok, atten, low = configuration(x)
    paths = {"one": inlet(q, "one"), "two": inlet(q, "two")}
    sunlight = light(x["start"], np.zeros((len(q), 15, 3)))[0] / U
    additions = {}
    for k, v in inlet_change.items():
        shortcut = np.where(low[:, None], atten[:, None] * v, 0.0)
        direct = np.where(ok, (1 - w[:, None]) * shortcut, 0.0)
        additions[k] = direct
        for label, c in paths.items():
            change = np.where(ok, v, 0.0)
            storage = np.where(ok, w[:, None] * convolve(c, change), 0.0)
            additions[k + "_" + label] = direct + storage
    additions["reverse"] = -additions["step_one"]
    out = {}
    counts = {}
    for i, station in enumerate(KEYS):
        initial = x[station][:, None]
        end = x[station + "_last"][:, None]
        allowed = np.isfinite(initial + end)
        if i == 0:
            d = inlet_change
            mask = allowed[:, 0]
        elif i == 1:
            d = {
                k: np.where(low[:, None], atten[:, None] * v, 0.0)
                for k, v in inlet_change.items()
            }
            sun = np.where(low[:, None], (1 - atten[:, None]) * sunlight, 0.0)
            d.update(sun=sun, three_sun=sun + d["three"], step_sun=sun + d["step"])
            mask = low & allowed[:, 0]
        else:
            d = {k: v if i == 2 else 0.5 * v for k, v in additions.items()}
            mask = ok[:, 0] & allowed[:, 0]
        p = {k: initial + v for k, v in d.items()}
        p["mean"] = np.broadcast_to(initial, objective.shape)
        p["last"] = np.broadcast_to(end, objective.shape)
        if i < 2:
            p["objective"] = objective
        out[station] = {k: np.where(allowed, v, np.nan) for k, v in p.items()}
        for v in out[station].values():
            np.testing.assert_array_equal(
                np.isfinite(v), np.broadcast_to(allowed, v.shape)
            )
        counts[station] = {
            "valid": allowed.sum(),
            "physical": mask.sum(),
            "admission": mask,
        }
    return out, counts
