"""Measure the volume and scalar effect of a fixed face transfer."""

import argparse
from pathlib import Path

import numpy as np
from face import candidates, controls, div, gauss, sample, total
from native import issued, reference, require

from audit import save


def metric(x):
    x = np.asarray(x)
    if not x.size:
        return {}
    return {
        "mean": float(x.mean()),
        "rms": float(np.sqrt(np.mean(x * x))),
        "max_abs": float(np.max(abs(x))),
    }


def inspect(case, method):
    cuts, maximum = method.support(case)
    t, w = gauss(cuts)
    v0 = sample(case.normal, t)
    v1 = method.evaluate(case, t)
    tangent = sample(case.tangent, t)
    h = sample(case.depth, t)
    base = h * w * case.length[None, :, None]
    flux = base * v1
    old = base * v0

    def sums(x):
        return total(case, x.sum(2))

    q = sums(flux)
    target = case.target
    miss = q - target
    tol = 0.01 + 2e-6 * abs(target)
    full = abs(miss) > tol
    wrong = (q * target < 0) & (abs(miss) > tol)
    support = ~method.rejected
    positive = np.maximum(flux, 0.0)
    negative = np.minimum(flux, 0.0)
    critical = maximum >= np.sqrt(9.81 * case.depth.min(2))
    control_peak = np.hypot(case.normal, case.tangent).max(2)
    energy_before = base * (v0**2 + tangent**2)
    energy_after = base * (v1**2 + tangent**2)
    opposed = (v0 * v1 < 0) & (w > 0)
    reversed_faces = opposed.any(2)
    inverted = sums(old * 0 + flux) * sums(old) < 0
    record = {
        "unserved": int(method.rejected.sum()),
        "accepted": int(support.sum()),
        "per_mouth": metric(miss),
        "accepted_residual": metric(miss[support]),
        "net": metric(miss.sum(1)),
        "failed_mouth_hours": int(full.sum()),
        "failed_net_hours": int((abs(miss.sum(1)) > 0.01 + 2e-6 * abs(target.sum(1))).sum()),
        "requested_change_at_inlet": metric((q - sums(old)).sum(1)),
        "wrong_way": int(wrong.sum()),
        "channel_sign_changes": int(inverted.sum()),
        "opposed_face_hours": int(reversed_faces.sum()),
        "reversed_q_m3_s": metric(sums(abs(flux) * opposed)),
        "max_speed": float(maximum.max()),
        "max_speed_ratio": float(maximum.max() / control_peak.max()),
        "suspected_new_critical": int(
            (critical & (control_peak < np.sqrt(9.81 * case.depth.min(2)))).sum()
        ),
        "rms_delta_speed": float(np.sqrt((base * (v1 - v0) ** 2).sum() / base.sum())),
        "largest_sampled_normal_edit": float(abs(v1 - v0).max()),
        "energy_ratio": float(energy_after.sum() / energy_before.sum()),
    }
    mid = case.normal.mean(2)
    middle = method.evaluate(case, 0.5 * np.ones_like(cuts[..., :1]))[..., 0]
    record["midpoint_shift_m_s"] = metric(middle - mid)
    record["endpoint_shift_m_s"] = metric(method.endpoints(case) - case.normal)
    net_mid = total(case, middle * case.depth.mean(2) * case.length)
    record["midpoint_net"] = metric((net_mid - target).sum(1))
    record["legacy_shift_net"] = metric((net_mid - controls(case)[-1]).sum(1))
    record["nominal_input_water"] = metric(sums(positive))
    record["nominal_output_water"] = metric(-sums(negative))
    record["unsupported_by_channel"] = {
        str(k): int(method.rejected[:, i].sum())
        for i, k in enumerate(case.labels)
        if method.rejected[:, i].any()
    }
    record["opposed_by_channel"] = {
        str(k): int(reversed_faces[:, case.ids == i].sum())
        for i, k in enumerate(case.labels)
        if reversed_faces[:, case.ids == i].any()
    }
    record["candidates_no_comparison_support"] = []
    field_ok = True
    for name, quality in (("bay", case.quality), ("source", case.source)):
        if quality is None:
            record["candidates_no_comparison_support"].append(name)
            continue
        for j, key in enumerate(("salinity", "temperature")):
            value = sample(quality[..., j], t)
            prior = sums(value * old)
            actual = sums(value * flux)
            area_mean = div(sums(value * base), sums(base))
            expected = area_mean * (q - sums(old))
            data = {
                "total_net": metric(actual.sum(1)),
                "net_added": metric((actual - prior).sum(1)),
                "excess_over_uniform": metric(actual - prior - expected),
            }
            for side, branch, former in (
                ("into_bay", positive, np.maximum(old, 0.0)),
                ("into_delta", negative, np.minimum(old, 0.0)),
            ):
                available = (abs(sums(branch)) > 1e-8) & (abs(sums(former)) > 1e-8)
                after = div(sums(branch * value), sums(branch))
                before = div(sums(former * value), sums(former))
                shift = (after - before)[available]
                side_change = metric(shift)
                side_change["supported"] = int(available.sum())
                side_change["over_tolerance"] = int((abs(shift) > 1e-4).sum())
                field_ok &= side_change["over_tolerance"] == 0
                data[side] = side_change
            if case.delta is not None:
                channel = case.delta[:, :, j]
                water_donor = sums(positive) * channel + sums(negative * value)
                data["donor_flux_net"] = metric(water_donor.sum(1))
                data["inbound_boundary_difference"] = metric(
                    sums(positive * value) - sums(positive) * channel
                )
            record[name + "_" + key] = data
    record["scalar_shape_pass"] = field_ok
    record["face_pass"] = bool(
        field_ok
        and record["max_speed_ratio"] <= 1.01
        and record["energy_ratio"] <= 1.01
        and not any(
            record[k]
            for k in (
                "failed_mouth_hours",
                "failed_net_hours",
                "wrong_way",
                "opposed_face_hours",
                "suspected_new_critical",
                "unserved",
            )
        )
    )
    return record


def split(case, mask):
    from dataclasses import replace

    return replace(
        case,
        **{
            k: v[mask]
            for k, v in vars(case).items()
            if k in ("clock", "normal", "depth", "tangent", "target", "quality", "source", "delta")
            and v is not None
        },
    ).lock()


def run(case):
    case.lock()
    seal = case.seal()
    output = {"inputs": case.manifest(), "methods": {}}
    for method in candidates(case):
        data = inspect(case, method)
        output["methods"][method.name] = data
        require(seal == case.seal(), "original fields touched")
        print(
            case.name,
            method.name,
            data["face_pass"],
            data["unserved"],
            data["failed_mouth_hours"],
            data["opposed_face_hours"],
            data["max_speed_ratio"],
            data["energy_ratio"],
            flush=True,
        )
    return output


def main(root, data, geo, extra):
    ed, c = reference(root)
    a, b = issued(ed, data, geo, extra)
    cases = {
        "primary": c,
        "native": split(c, c.clock <= c.end),
        "continued": split(c, c.clock > c.end),
        "later": a,
        "raw": b,
    }
    return {k: run(v) for k, v in cases.items()}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for name in ("source", "pair", "mesh", "delta", "output"):
        ap.add_argument(name, type=Path)
    args = ap.parse_args()
    save(args.output, main(args.source, args.pair, args.mesh, args.delta))
