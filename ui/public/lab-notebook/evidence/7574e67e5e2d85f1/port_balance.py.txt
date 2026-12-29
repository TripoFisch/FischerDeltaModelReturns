"""Exercise field serialization, signed port flux and tracer conservation separately."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

import fdmr_py
import numpy as np
from fdmr_runner import bay

from read_gate_plot import lock, read, write


def geometry():
    routes = read("bridge")
    checks = read("chainage")
    assert routes["lock"] == lock("bridge") and checks["lock"] == lock("chainage")
    configurations = []
    for grid, classes in routes["groups"]["reciprocal"].items():
        for group in classes.values():
            assert not group["changes_to_existing_faces"]
            assert group["unchanged_old_cuts"]
            for key, r in group["rows"].items():
                tests = checks["grids"][grid]["bridges"][key]
                assert r["eligible"] and tests["supported"]
                p = (
                    r["midpoint"] - tests["cases"]["compiled"]["fractions"][0]
                ) / tests["cases"]["compiled"]["normalized_gradient"]
                for z in tests["cases"].values():
                    left, right = z["fractions"]
                    m = left + (right - left) * p
                    assert 0.0 <= left < m < right <= 1.0
                    for backward in (False, True):
                        c = (
                            (1 - right, 1 - m, 1 - left)
                            if backward
                            else (left, m, right)
                        )
                        configurations.append(
                            (*c, r["parent_length_m"], float(backward))
                        )
    return np.array(configurations).T


def pulses(n):
    a = np.ones(n)
    x = 2 * np.pi * (np.arange(n) + 0.5) / n
    return {
        "steady": (0.75 * a, 0.75 * a),
        "ebb": (-a, -a),
        "pulse": ((x < 0.6).astype(float), (x < 0.6).astype(float)),
        "still": (0.0 * a, 0.0 * a),
        "turn": (np.sin(x), np.sin(x)),
        "gradient": (np.sin(x), 0.8 * np.sin(x + 0.35)),
        "near_cancel": (0.95 * a, 0.95000001 * a),
    }


def signs(values, backwards):
    upstream, downstream = [t[:, None] for t in values]
    return (
        np.where(backwards, -downstream, upstream),
        np.where(backwards, -upstream, downstream),
    )


def lerp(a, b, x):
    return a * (1.0 - x) + b * x


def through_runner(fields, cross, root):
    assert fields.ndim == 3 and fields.shape[-1] == 2
    h, n, _ = fields.shape
    f = Path(root) / "delta/sample.fdf"
    f.parent.mkdir()
    (Path(root) / "reach.json").write_text(json.dumps({"id": "delta"}))
    layers = [
        (name, "m3/s", False, fields[:, :, i].ravel().tolist())
        for i, name in enumerate(("flow_up", "flow_down"))
    ]
    fdmr_py.write_field_file(str(f), "delta", 1, n, 1, h, 0, 15, layers)
    stored = fdmr_py.read_field_file(str(f))[-1]
    captured = np.stack([np.asarray(v).reshape(h, n) for _, _, v in stored], axis=-1)
    assert [s for s, _, _ in stored] == ["flow_up", "flow_down"]
    times, replay = bay.dsm2_cut_flows(Path(root), {"cuts": cross})
    np.testing.assert_array_equal(times, np.arange(h) * 15)
    return replay, captured


def pack(source):
    a, m, b, _, back = geometry()
    u, v = signs(source, back)
    middle = lerp(u, v, m)
    left = a / m
    right = (b - m) / (1.0 - m)
    analytic = np.column_stack((-lerp(u, v, a), lerp(u, v, b)))
    c = np.column_stack((-lerp(u, middle, left), lerp(middle, v, right)))
    np.testing.assert_allclose(c, analytic, rtol=0, atol=1.0e-12)
    fields = np.stack(
        [np.column_stack((u, middle)), np.column_stack((middle, v))], axis=-1
    )
    cuts = [
        {"element": i, "at": f, "inside": "up" if i < len(a) else "down"}
        for i, f in enumerate(np.concatenate((left, right)))
    ]
    with TemporaryDirectory() as t:
        passed, stored = through_runner(fields, cuts, t)
    dp = np.max(abs(stored - fields))
    split_err = np.max(abs(passed - analytic))
    assert split_err <= dp + 1.0e-12
    np.testing.assert_array_equal(stored[:, : len(a), 1], stored[:, len(a) :, 0])
    u1 = stored[:, : len(a), 0]
    v1 = stored[:, len(a) :, 1]
    parent = np.column_stack((-lerp(u1, v1, a), lerp(u1, v1, b)))
    # Alternative 1. Never store the neutral q. Compute at full precision on read.
    center = lerp(u1, v1, m)
    reconstructed = np.column_stack((-lerp(u1, center, left), lerp(center, v1, right)))
    np.testing.assert_allclose(parent, reconstructed, rtol=0, atol=1.0e-12)

    def net(s):
        return sum(np.split(s, 2, axis=1))

    return {
        "pairs": int(analytic.size // 2),
        "float_roundtrip_bound": dp,
        "predicted_crossing_error_max": split_err,
        "error_vs_same_endpoints": float(np.max(abs(passed - parent))),
        "net_error": float(np.max(abs(net(passed) - net(analytic)))),
        "net_parent_virtual_error": float(
            np.max(abs(net(reconstructed) - net(parent)))
        ),
        "within_exact_threshold": bool(split_err <= 1.0e-9),
    }


def dyadic():
    vals = np.array([[1.0, -1.0], [0.0, 0.0], [0.5, 0.25], [-0.75, 0.25]])
    u, v = vals.T
    q = lerp(u, v, 0.5)
    cuts = [
        {"element": 0, "at": 0.25, "inside": "up"},
        {"element": 1, "at": 0.75, "inside": "down"},
    ]
    with TemporaryDirectory() as tmp:
        passed, _saved = through_runner(
            np.stack((np.column_stack((u, q)), np.column_stack((q, v))), axis=1),
            cuts,
            tmp,
        )
    reference = np.column_stack((-lerp(u, v, 0.125), lerp(u, v, 0.875)))
    np.testing.assert_array_equal(reference, passed)
    return {
        "checks": len(vals),
        "crossing_error": float(np.max(abs(reference - passed))),
    }


def conserve(source, dt):
    # Equal explicit cells on either side of the neutral point for both references.
    a, m, b, length, back = geometry()
    u, v = signs(source, back)
    # Each reach faces one uniform boundary reservoir tagged with a separate dye.
    volume = 100.0 * np.stack(((m - a) * length, (b - m) * length))
    initial = volume.copy()
    dye = np.zeros((2, *volume.shape))
    single = volume.copy()
    mass = dye.copy()
    through = np.zeros_like(length)
    tagged = np.zeros((2, len(length)))
    lost = np.zeros_like(length)
    worst = np.zeros(6)
    least = np.inf
    minimum_dye = 0.0
    for up, dn in zip(u, v, strict=True):
        # Direct parent control on the identical two-cell partition.
        q = lerp(up, dn, np.stack((a, m, b)))
        l, r = mass / single
        outside_l = np.broadcast_to(np.array([1.0, 0.0])[:, None], l.shape)
        outside_r = np.broadcast_to(np.array([0.0, 1.0])[:, None], l.shape)
        c = np.stack(
            (
                np.where(q[0] >= 0.0, outside_l, l),
                np.where(q[1] >= 0.0, l, r),
                np.where(q[2] >= 0.0, r, outside_r),
            )
        )
        single -= dt * np.diff(q, axis=0)
        mass -= dt * np.diff(c * q[:, None, :], axis=0)
        # Child exchange computed independently. The neutral flux is internal.
        mean = lerp(up, dn, m)
        left = lerp(up, mean, a / m)
        right = lerp(mean, dn, (b - m) / (1.0 - m))
        ca, cb = dye / volume
        first = left * np.where(left > 0.0, outside_l, ca)
        last = right * np.where(right > 0.0, cb, outside_r)
        central = mean * np.where(mean > 0.0, ca, cb)
        volume[0] += dt * (left - mean)
        volume[1] += dt * (mean - right)
        dye[0] += dt * (first - central)
        dye[1] += dt * (central - last)
        through += dt * (left - right)
        tagged += dt * (first - last)
        lost += dt * right
        delta = volume.sum(axis=0) - initial.sum(axis=0) - through
        traces = dye.sum(axis=0) - tagged
        worst = np.maximum(
            worst,
            [
                np.max(abs(volume - single)),
                np.max(abs(dye - mass)),
                max(abs(delta)),
                np.max(abs(traces)),
                max(abs(lost)),
                np.max((dye.sum(axis=1) / volume.sum(axis=0)) - 1.0),
            ],
        )
        least = min(least, volume.min())
        minimum_dye = min(minimum_dye, dye.min())
    assert least > 0 and minimum_dye >= 0
    relative = max(worst[[0, 1, 2, 3]]) / min(initial.sum(axis=0))
    assert relative < 1.0e-9
    return {
        "max_parent_volume_error_m3": worst[0],
        "max_parent_mass_error": worst[1],
        "max_balance_m3": worst[2],
        "max_mass_balance": worst[3],
        "relative": relative,
        "omitted_return_error_m3": worst[4],
        "minimum_volume_m3": least,
        "minimum_mass": minimum_dye,
        "maximum_relative_total_excess": worst[5],
    }


def main():
    identity = lock("balance")
    tests = {}
    for step in (15, 7.5):
        for key, source in pulses(int(7200 / step)).items():
            sample = tests.setdefault(key, {})
            if step == 15:
                sample["files"] = pack(source)
            check = conserve(source, step)
            assert check["omitted_return_error_m3"] > 0 or key == "still"
            sample[str(step)] = check
    report = {
        "lock": identity,
        "configured": geometry().shape[1],
        "dyadic": dyadic(),
        "tests": tests,
    }
    write("balance", report)
    print(
        "field tests",
        [(k, r["files"]["within_exact_threshold"]) for k, r in tests.items()],
    )
    print(
        "conservation",
        max(q[step]["relative"] for q in tests.values() for step in ("15", "7.5")),
    )


if __name__ == "__main__":
    main()
