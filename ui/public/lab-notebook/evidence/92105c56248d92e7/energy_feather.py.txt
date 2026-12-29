"""Bounded surface energy increments and an atmosphere-only alternative."""

import sys
from datetime import UTC, datetime

import numpy as np

from assess_feather import years
from feather_data import launch
from feather_inputs import WEATHER, H, read, save
from flow_feather import AREA, CFS, CP, filtered, prepare, storage_state
from merge_feather import merged
from skill_feather import daily, exposures, grouped


def isolate(x):
    dates = np.array(
        [datetime.fromtimestamp(int(d), UTC).strftime("%Y%m%d") for d in x["start"]]
    )
    ix = np.flatnonzero([d[4:] in WEATHER for d in dates])
    assert len(ix) == len(WEATHER)
    # Preserve the registered cap. Omit this start only in the two tests
    # requiring all 45 radiation fields, retaining its air and water tests.
    if "20260831" in dates:
        assert read("unsupported-20260831")["reason"] == "field byte limit"
        ix = ix[dates[ix] != "20260831"]
    boxes = []
    for n in ix:
        record = read("supplied-" + dates[n])
        assert (
            record["launch"] == x["start"][n]
            and record["cycle"] == x["start"][n] - 20 * H
        )
        fields = record["records"]
        vals = [
            fields[str(d * 24 + h)]["values"] for d in range(15) for h in (6, 12, 18)
        ]
        boxes.append(vals)
    return ix, np.array(boxes).reshape(-1, 15, 3, 4)


def sun(t):
    # FAO-56 equations 21–25. Six evening/night hours are omitted
    # from the GEFS calculation and assigned no incoming solar flux.
    j = np.array([datetime.fromtimestamp(int(u), UTC).timetuple().tm_yday for u in t])
    day = j[:, None] + np.arange(-1, 14)
    angle = 2 * np.pi * day / 365
    dr = 1 + 0.033 * np.cos(angle)
    dec = 0.409 * np.sin(angle - 1.39)
    lat = np.deg2rad(39.45)
    sunset = np.arccos(-np.tan(lat) * np.tan(dec))
    top = (
        (0.082 * 1e6 / 60 / np.pi)
        * dr
        * (
            sunset * np.sin(lat) * np.sin(dec)
            + np.cos(lat) * np.cos(dec) * np.sin(sunset)
        )
    )
    return 0.75 * top


def estimate(x, box, base):
    q = x["days"][:, -1, 4]
    valid, share, _, time = storage_state(x)
    low = np.minimum(q, CFS * 600)
    total = np.where(valid, q, 1.0)
    sunshine = box.sum(2) / 4
    expected = sun(x["start"])[:, :, None]
    clear = np.broadcast_to(expected, sunshine.shape)
    air = np.ptp(x["met"], -1)
    centered = air - air.mean(-1, keepdims=True)
    relative = sunshine - sunshine.mean(1, keepdims=True)
    # Remove only co-variation internal to the issued trajectory.
    coef = (centered[:, :, None] * relative).sum(1) / np.maximum(
        1.0, (centered * centered).sum(-1, keepdims=True)
    )
    residual = sunshine - centered[:, :, None] * coef[:, None, :]
    fields = {
        "incoming": sunshine,
        "residual": residual,
        "sky": clear,
        "cloud": sunshine - clear,
    }
    result = {}
    for name, energy in fields.items():
        change = 0.9 * (energy[:, 1:] - energy[:, :1])
        # Use geometric scenarios above the outlet. The measured continuous
        # footprint of 0.39 km² applies only below FOW.
        for k, scale in (("small", 0.5), ("middle", 1.0), ("large", 2.0)):
            riffle = (
                0.35e6 * scale * change[:, :, 0] / (CP * np.maximum(1.0, low[:, None]))
            )
            pond = filtered(energy[:, :, 1], time)
            storage = (
                0.9
                * (pond[:, 1:] - pond[:, :1])
                * AREA
                / (CP * (share * total) + AREA * 20)[:, None]
            )
            mixture = share[:, None] * storage + (1 - share[:, None]) * riffle
            full = mixture + 0.35e6 * scale * change[:, :, 2] / (CP * total[:, None])
            down = full + 0.39e6 * change[:, :, 3] / (CP * total[:, None])
            thermal = np.stack([mixture, full, down, riffle], axis=-1)
            thermal = np.where(
                valid[:, None, None] & np.isfinite(thermal), thermal, 0.0
            )
            result[name + "_" + k] = base + thermal
            if k == "middle":
                result[name + "_half"] = base + 0.5 * thermal
                result[name + "_basin"] = base + np.stack(
                    [storage * share[:, None]] * 3 + [np.zeros_like(storage)], axis=-1
                )
    return prepare(x, result)


def selected(x, mode):
    ix, sunlight = isolate(x)
    inputs = {k: v[ix] for k, v in x.items()}
    original, profile = merged(inputs, mode)
    terms = estimate(inputs, sunlight, original)
    terms["air_only"] = original
    terms["measured_day"] = np.broadcast_to(
        inputs["days"][:, -1, None, :4], original.shape
    )
    return ix, terms, profile - original[..., None]


def evaluate(y, calibrate=False):
    x, z = launch(y)
    ix, options, profile = selected(x, "main")
    daily_truth = z["daily"][ix]
    hourly_truth = z["observed"][ix]
    valid = np.logical_and.reduce([np.isfinite(v) for v in options.values()])
    y0 = np.where(valid, daily_truth, np.nan)
    comparisons = {}
    for k, v in options.items():
        p = v[..., None] + profile
        res = {"times": grouped(v, y0)}
        for threshold in (17.5, 20.5):
            res[str(threshold)] = {
                "riffle": daily(v[:, :, 3], y0[:, :, 3], threshold),
                "lower": daily(v[:, :, :3], y0[:, :, :3], threshold),
                "duration": exposures(p, hourly_truth, threshold),
            }
        comparisons[k] = res
    save("light-" + str(y), comparisons)
    if calibrate:
        names = [k for k in comparisons if k not in ("air_only", "measured_day")]
        winner = min(names, key=lambda n: comparisons[n]["times"]["all"]["all"]["rmse"])
        save("light-choice", {"method": winner, "n": len(names)})
    winner = read("light-choice")["method"]
    stress = {}
    for case in ("civil", "embargo", "warm", "cold", "verify_warm", "verify_cold"):
        if case.startswith("verify"):
            q = options
            target = daily_truth + (0.3 if case.endswith("warm") else -0.3)
        else:
            a, b = launch(y, case)
            j, q, _ = selected(a, case)
            np.testing.assert_array_equal(j, ix)
            target = b["daily"][ix]
        stress[case] = {
            n: grouped(q[n], target) for n in (winner, "air_only", "measured_day")
        }
    save("light-stress-" + str(y), stress)
    print(
        y,
        winner,
        {k: round(v["times"]["all"]["all"]["rmse"], 4) for k, v in comparisons.items()},
    )


if __name__ == "__main__":
    for y in years(sys.argv[1]):
        evaluate(y, y == 2023)
