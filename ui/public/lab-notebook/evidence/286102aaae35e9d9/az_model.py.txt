"""Transfer the spring forecast differences. No architecture selection here."""

import os
from pathlib import Path

import numpy as np
from cp_fit import ref
from cp_model import replay, subset
from dynamic_source import forecast
from forcing_source import launch, stamp
from hz_model import scenarios
from prepare_spawn import average

from az_records import hourly

PRIMARY = "low_two_difference"
CASES = (
    PRIMARY,
    "low_short_difference",
    "low_even_difference",
    "split_two_difference",
    "split_short_difference",
    "split_even_difference",
    "split_strong_difference",
    "low_coupled_difference",
    "low_weak_difference",
)
TRIALS = (
    "control",
    "pulse",
    "last",
    "mean",
    *CASES,
    "original_difference",
    "half",
    "reverse",
    "air",
    "release",
    "interaction",
)


def inputs(y, mode, source):
    issue, target, truth, count, models = replay(y, mode)
    fields = launch(y, "summer", mode)[0]
    x = subset(fields, np.searchsorted(fields["time"], issue))
    np.testing.assert_array_equal(issue, x["time"])
    previous = forecast(x, ref(mode), mode)
    np.testing.assert_array_equal(models["base"], previous["fortnight"][:, :8])
    dt, history, _flags, pivot = hourly(y, source, mode)
    loc = np.searchsorted(dt, issue)
    np.testing.assert_array_equal(dt[loc], issue)
    daily = {}
    for k, v in history.items():
        a = v.copy()
        if mode == "embargo":
            a[:, -1] = np.nan
        if mode == "civil":
            a[dt < pivot, -1] = np.nan
        avg = average(a[loc])
        for i, index in enumerate(loc):
            # Rebuild the new initial condition after dropping every later observation.
            copy = a.copy()
            copy[index + 1 :] = np.nan
            np.testing.assert_array_equal(average(copy[index]), avg[i])
        daily["FRA" if k == "FRA25" else k] = avg
    pulse = models["pulse"]
    total = previous["local_average"][:, 10]
    # The low branch temperature cancels in two-minus-one differences.
    # Hold it fixed for common support instead of forecasting new thermal targets.
    f = daily | {
        "issue": issue,
        "branch": pulse[:, 5:8],
        "air": x["met"].mean(-1),
        "checked_total": x["history"][:, 10, -1],
        "FTA": x["history"][:, 5, -1],
        "total": total,
        "riffle": np.broadcast_to(daily["FRA"][:, None], total.shape),
    }
    assert (issue >= stamp(f"{y}-08-01")).all() and np.all(target > issue[:, None])
    return f, target, truth, count, models


def change(branches, f, name=PRIMARY):
    return np.where(np.isfinite(f["branch"]), branches[name] - f["branch"], 0.0)


def make(f, models, strict=False):
    p, b = scenarios(f, strict=strict)
    base = models["base"]
    pulse = models["pulse"]
    d = change(p, f)
    corrected = {
        "pulse": pulse,
        "last": models["last"],
        "mean": models["mean"],
        "control": base,
    }
    for k in CASES:
        z = pulse.copy()
        z[:, 5:8] = p[k]
        corrected[k] = z
    for k, initial, scale in (
        ("original_difference", base, 1.0),
        ("half", pulse, 0.5),
        ("reverse", pulse, -1.0),
    ):
        z = initial.copy()
        z[:, 5:8] += scale * d
        corrected[k] = z
    fixed = f["TFB20"] + f["ORF20"] + f["TAB272"]
    still = np.where(np.isfinite(f["total"]), fixed[:, None], np.nan)
    fixed_air = np.broadcast_to(f["air"][:, :1], f["air"].shape)
    air = scenarios(f | {"total": still}, strict=strict)[0]
    release = scenarios(f | {"air": fixed_air}, strict=strict)[0]
    air_effect = change(air, f)
    flow_effect = change(release, f)
    # Under unchanging weather and flow the difference is exactly zero.
    for key, v in (
        ("air", air_effect),
        ("release", flow_effect),
        ("interaction", d - air_effect - flow_effect),
    ):
        z = pulse.copy()
        z[:, 5:8] += v
        corrected[key] = z
    assert set(corrected) == set(TRIALS)
    z = corrected[PRIMARY]
    np.testing.assert_array_equal(np.isfinite(z), np.isfinite(pulse))
    details = {
        "available": b["admissible"],
        "valid_source": b["stated_branch"],
        "gap": b["gap"],
        "share": b["share"],
        "use": b["selected"],
        "starts": f["issue"],
        "paths": {
            k: {name: v[name] for name in ("days", "final", "max_conservation_error")}
            for k, v in b["checks"]["low"].items()
        },
    }
    return corrected, details


def clean(y, targets):
    with np.load(Path(os.environ["TS"]) / f"water-{y}.npz", allow_pickle=False) as raw:
        names = ("KWK", "CCR", "BSF", "BND", "RDB", "FTA", "FOW", "GRL")
        days = raw["hours"][23::24]
        good = np.stack(
            [(raw[k + "25_flags"] == "").reshape(-1, 24).all(-1) for k in names], axis=1
        )
        index = np.searchsorted(days, targets)
        np.testing.assert_array_equal(days[index], targets)
        return good[index].transpose(0, 2, 1)
