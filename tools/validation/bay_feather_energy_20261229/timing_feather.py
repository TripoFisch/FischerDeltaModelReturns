"""Flux timing and effective short memory with exact day-mean preservation."""

import sys

import numpy as np

from assess_feather import years
from energy_feather import isolate, sun
from feather_data import launch
from feather_inputs import H, read, save
from flow_feather import CP, assert_mean
from merge_feather import merged
from skill_feather import errors, exposures, grouped


def rebuild(box, kind):
    # Day labels 01–24 PST. The three six-hour means cover 04–22 PST.
    reordered = box[:, :, :, [1, 2, 3, 0]].transpose(0, 1, 3, 2)
    r = np.zeros((*reordered.shape[:3], 24))
    shape = np.ones((3, 6))
    if kind == "sunlit":
        t = np.arange(4, 22) + 0.5
        # Preserve each block's energy. A smooth proxy gives little weight
        # to its first and last hour even if the model predicts some flux.
        weights = np.maximum(0.01, np.cos(np.pi * (t - 12) / 14)).reshape(3, 6)
        shape = weights / weights.mean(1, keepdims=True)
    r[..., 4:22] = (reordered[..., None] * shape).reshape(*r.shape[:3], 18)
    assert np.allclose(r.mean(-1), 0.25 * reordered.sum(-1))
    return r


def transfer(load, tau):
    forcing = load.transpose(0, 2, 1, 3).reshape(len(load), 4, -1)
    response = np.zeros_like(forcing)
    carry = np.exp(-1 / tau)
    for k in range(forcing.shape[2]):
        response[:, :, k] = (
            carry * response[:, :, k - 1] + (1 - carry) * forcing[:, :, k]
        )
    return response.reshape(len(load), 4, 15, 24).transpose(0, 2, 1, 3)


def trials(x, radiation, level, hourly):
    src = hourly - level[..., None]
    ref = sun(x["start"])
    t = np.arange(24) + 0.5
    curve = np.maximum(0, np.cos(np.pi * (t - 12) / 14))
    clear = ref[:, :, None, None] * curve / curve.mean()
    proposals = {"original": hourly}
    for variant in ("uniform", "sunlit"):
        flux = rebuild(radiation, variant)
        for tau in (1, 3, 6):
            heat = transfer(flux, tau)
            clean = transfer(clear.repeat(4, axis=2), tau)
            ref_profile = heat[:, 1:] - heat[:, 1:].mean(-1, keepdims=True)
            scale = np.ptp(src, axis=-1, keepdims=True) / np.maximum(
                1, np.ptp(ref_profile, axis=-1, keepdims=True)
            )
            prefix = variant + str(tau)
            proposals[prefix + "_direct"] = level[..., None] + scale * ref_profile
            for rule, prior in (("initial", heat[:, :1]), ("sky", clean[:, 1:])):
                shift = heat[:, 1:] - prior
                shift -= shift.mean(-1, keepdims=True)
                for depth in (0.5, 1.0, 2.0):
                    gain = 0.9 * H * tau / (CP * depth)
                    proposals[f"{prefix}_{rule}_{depth:.1f}m"] = hourly + gain * shift
    for q in proposals.values():
        assert_mean(q, level)
    return proposals


def run(y):
    x, z = launch(y)
    ix, power = isolate(x)
    small = {k: v[ix] for k, v in x.items()}
    a, b = merged(small, "main")
    truth = z["observed"][ix]
    complete = np.isfinite(truth).all(-1)
    goal = np.where(complete[..., None], truth, np.nan)
    reports = {}
    for key, v in trials(small, power, a, b).items():
        reports[key] = {
            "hourly": grouped(v, goal),
            "minimum": errors(v.min(-1) - goal.min(-1)),
            "maximum": errors(v.max(-1) - goal.max(-1)),
            "warm": exposures(v, goal, 17.5),
            "high": exposures(v, goal, 20.5),
        }
    if y == 2023:
        opts = [k for k in reports if k != "original"]
        winner = min(opts, key=lambda k: reports[k]["hourly"]["all"]["all"]["rmse"])
        save("shape-choice", {"method": winner, "tested": len(opts)})
    winner = read("shape-choice")["method"]
    save("flux-timing-" + str(y), reports)
    for key in ("original", winner):
        v = reports[key]
        print(
            y,
            key,
            v["hourly"]["all"]["all"]["rmse"],
            v["maximum"]["rmse"],
            v["warm"]["sustained"],
            v["high"]["sustained"],
        )


if __name__ == "__main__":
    for y in years(sys.argv[1]):
        run(y)
