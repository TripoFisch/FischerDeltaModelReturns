"""Dynamic-angle alternatives and matched controls for Calcasieu. Exploratory only."""

from itertools import product

import numpy as np

from laboratory import AREA, OPENING, G, lock, save
from transfer import grade, head_for_flux, measures, reference


def hinge(e, load, curtain):
    low = np.zeros_like(e)
    high = np.full_like(e, np.pi * 0.5)
    for _ in range(60):
        t = (low + high) / 2
        a, b = np.sin(t), np.cos(t)
        # Upper and lower angles bracket unique passive equilibrium under either ansatz.
        more = 2 * e * b > load * a**3 if curtain else 2 * e * b**2 > load * a
        low = np.where(more, t, low)
        high = np.where(more, high, t)
    return low, load * np.sin(low) * np.cos(low)


def shapes(e, w, c, d):
    _, base = hinge(e, c, True)
    shapes = {
        "plain": np.zeros_like(e),
        "start_pressure": np.full_like(e, c),
        "series": head_for_flux("series", e, c, d) - e,
        "no_drag": head_for_flux("series", e, c, 1.0e30) - e,
    }
    angles = {"fixed45": np.full_like(e, 45.0)}
    for kind, load in (("opening", c), ("weight", w)):
        for tag, curtain in (("curtain", True), ("plate", False)):
            key = tag + "_" + kind
            theta, loss = hinge(e, load, curtain)
            shapes[key] = loss
            angles[key] = np.rad2deg(theta)
    assert np.allclose(shapes["curtain_opening"], base)
    for z in shapes.values():
        assert np.isfinite(z).all() and min(z) >= 0.0
    return shapes, angles


def values(traces, i, d, ratio, frame=0):
    z = traces[i, d]
    a = z["checks"]
    e = ((z["flow"] + frame * a["flow_marker_half_width_cfs"]) / AREA) ** 2 / (2 * G)
    # The weight plot used measured Q. Keep it explicitly diagnostic.
    w = traces[i, 1]["checks"]["equal_arm_weight_head_median_ft"]
    losses, angles = shapes(e, w, OPENING[i], ratio)
    u = a["head_marker_half_width_ft"] + 0.004
    return e, z["system_head"], losses, angles, z["angle"], u


def tune(traces, d, ratio):
    e, h, losses, *_ = values(traces, 0, d, ratio)
    return {k: max(float((h - v) @ e / (e @ e)), 0.0) for k, v in losses.items()}


def replay(traces, i, d, ratio):
    params = tune(traces, 1 - d, ratio)
    _, head, _, angles, obs, _ = values(traces, i, d, ratio)
    if (i, d) == (2, 1):
        # Alternate angle read to nearest degree from figures 11–12.
        alt = obs.copy()
        alt[1:3] = (55.0, 65.0)
    else:
        alt = obs
    errs = {}
    for m, n in product((-1, 0, 1), repeat=2):
        e, h, losses, _, _, u = values(traces, i, d, ratio, m)
        for tag, p in losses.items():
            for label, k in (("raw", 1.0), ("conduit", params[tag])):
                v = errs.setdefault(label + "_" + tag, np.empty((3, 3, 4)))
                v[m + 1, n + 1] = k * e + p - h - n * u
    return {
        "train_K": params,
        "head": head,
        "kinetic": traces[i, d]["kinetic"],
        "errors": errs,
        "angle": {
            k: {"Fig5": measures(a - obs), "Fig11": measures(a - alt)}
            for k, a in angles.items()
        },
    }


def score(blocks):
    head = np.concatenate([b["head"] for b in blocks])
    kinetic = np.concatenate([b["kinetic"] for b in blocks])
    errors = {
        k: np.concatenate([b["errors"][k] for b in blocks], axis=2)
        for k in blocks[0]["errors"]
    }
    out = {}
    for name, r in errors.items():
        m = grade(r, head, kinetic)
        for k in ("raw_plain", "conduit_plain"):
            control = errors[k]
            benefit = 0.95**2 * control**2 - r**2
            delete = benefit.sum(axis=2, keepdims=True) - benefit
            m["lower_by_5pc_than_" + k] = bool(benefit[1, 1].sum() > 0)
            m["robust_by_5pc_than_" + k] = bool(min(delete.ravel()) > 0)
        out[name] = m
    return out


def main():
    key = lock("torque.sha256")
    lock("transfer.sha256")
    curves, traces = reference()
    ratio = curves["series"]["scales_ft"][1] * 10 / 4
    report = {}
    for i in OPENING:
        a, b = [replay(traces, i, d, ratio) for d in (0, 1)]
        tests = {"low": score([a]), "high": score([b]), "all": score([a, b])}
        report[i] = {
            "train_low": b["train_K"],
            "train_high": a["train_K"],
            "low_angle": a["angle"],
            "high_angle": b["angle"],
            "tests": tests,
        }
        print(i, {k: round(float(m["rmse"]), 4) for k, m in tests["all"].items()})
    eligible = [
        k
        for k in tests["all"]
        if all(
            report[i]["tests"][d][k]["robust_by_5pc_than_" + base]
            for i in OPENING
            for d in ("low", "high")
            for base in ("raw_plain", "conduit_plain")
        )
    ]
    save(
        "torque.json",
        {
            "identity": key,
            "units": "Prototype feet of system head and degrees from vertical. Measured flow.",
            "by_inserts": report,
            "head_candidates": eligible,
        },
    )


if __name__ == "__main__":
    main()
