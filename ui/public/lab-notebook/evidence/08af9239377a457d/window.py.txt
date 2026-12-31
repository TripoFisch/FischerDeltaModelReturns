"""Score identical forecast windows under finite vertical heat exchange."""

import json
from pathlib import Path

import numpy as np
from acquire import ensure
from audit import save, utc
from bed_input import load
from delivery import layers
from exchange_kernel import contact
from exchange_step import integrate
from heat_kernel import compare
from layers import collapse, momentum, property_at, stacked
from march_inputs import parser, prepare, read_property
from surface import WATER_RHO_CP
from transport_check import WINDOWS, digest
from transport_steps import interval


def summarize(p, s, z, stop, duration, profile, diagnostics):
    area = p.g.area
    out = {}
    size = len(area)
    bed = s.V[2 * stop, -size:]
    for name, mask in p.sites.items():
        if not mask.any():
            continue
        scale = WATER_RHO_CP / float(duration * area[mask].sum())
        stats = {}
        for trial, terms in z.terms.items():
            coverage = {k: float(v[mask].sum()) * scale for k, v in terms.items()}
            difference = profile[trial][-size:][mask] - profile["unheated"][-size:][mask]
            coverage["bottom_rms_change"] = float(
                np.sqrt(np.average(difference**2, weights=bed[mask]))
            )
            coverage["bottom_max_change"] = float(np.max(abs(difference)))
            stats[trial] = coverage
        modes = ("diffusion", "wind", "contact", "upper_seconds", "lower_seconds", "bed_friction")
        mean = {
            m: float(np.average(v[mask], weights=area[mask]))
            for m, v in zip(modes, diagnostics, strict=True)
        }
        out[name] = {"energy": stats, "mixing": mean}
    return out


def trial(p, group, solar):
    source = (
        Path(__file__).resolve().parent.parent
        / "bay_pressure_penetration_20261231"
        / "delivery.json"
    )
    reference = json.loads(source.read_bytes())
    ensure(
        reference["source"] == group.info["source"]
        and reference["wind_sha256"] == digest(group.wind),
        "incompatible archive",
    )
    s = stacked(p, momentum(p, 4), True)
    ensure(reference["counts"] == s.counts.tolist(), "different clock")
    rows = []
    for i, (start, stop) in enumerate(WINDOWS):
        period = reference["windows"][i]
        plan = interval(s, start, stop)
        initial = property_at(p, 4, start)
        ensure(digest(initial) == period["initial_sha256"], "different start")
        matrix, means = contact(plan, initial, group, p.g.area, s.sigma, 2 * start)
        z = integrate(
            plan,
            initial,
            s.sigma,
            p.g.area,
            group.net,
            group.sun[2 * start : 2 * stop + 1],
            matrix,
            solar,
        )
        identity = digest(z.values[:2])
        ensure(identity == period["control_sha256"], "unheated control changed")
        ensure(digest(initial) == period["initial_sha256"], "modified initial data")
        profiles = {"hold": initial[1], "unheated": z.values[1]}
        for label, increment in zip(z.keys[2:], z.values[2:], strict=True):
            profiles[label] = z.values[1] + increment
        fields = {label: collapse(v[None, :], s.sigma)[0] for label, v in profiles.items()}
        summary = {
            label: {"sha256": digest(v), "low": float(v.min()), "high": float(v.max())}
            for label, v in profiles.items()
        }
        diagnostic = summarize(p, s, z, stop, (stop - start) * 3600.0, profiles, means)
        # Only after all candidates have been advanced, score original properties.
        target = read_property(p, stop)
        explicit = property_at(p, 4, stop)
        ensure(
            digest(target) == period["mean_target_sha256"]
            and digest(explicit) == period["target_sha256"],
            "target discrepancy",
        )
        score = compare(fields["hold"], target[1], fields, p.sites, p.g.area, p.V[2 * stop])
        by_depth = {}
        for key, mask in p.sites.items():
            if not mask.any():
                continue
            by_depth[key] = layers(s.sigma, profiles, explicit[1], p.V[2 * stop], mask)
            for label in ("hold", "unheated", "surface", "mixed"):
                test = label + ("_solar" if solar and label in ("surface", "mixed") else "")
                for metric in ("volume_rms", "area_rms", "volume_bias"):
                    ensure(
                        abs(score[key][label][metric] - period["scores"][key][test][metric])
                        < 1e-10,
                        "unmatched depth mean",
                    )
                for metric in ("profile", "top", "bottom"):
                    ensure(
                        abs(by_depth[key][label][metric] - period["profiles"][key][test][metric])
                        < 1.0e-10,
                        "unmatched layer reference",
                    )
        rows.append(
            {
                "start": utc(p.times[start]),
                "finish": utc(p.times[stop]),
                "hours": stop - start,
                "steps": z.steps,
                "control_sha256": identity,
                "initial_sha256": digest(initial),
                "target_sha256": digest(explicit),
                "mean_target_sha256": digest(target),
                "max_fraction": z.maximum,
                "matrix_relative": z.matrix_error,
                "excess": z.excess,
                "ledger": z.ledger,
                "diagnostics": diagnostic,
                "summary": summary,
                "scores": score,
                "profiles": by_depth,
            }
        )
        print("passed", solar, start, stop, z.maximum, z.matrix_error, z.excess, flush=True)
    return {
        "source": group.info["source"],
        "shear": group.info["mean_square_velocity_sha256"],
        "counts": s.counts.tolist(),
        "solar": solar,
        "windows": rows,
    }


if __name__ == "__main__":
    p = parser()
    p.add_argument("--sun", action="store_true")
    opts = p.parse_args()
    pressure = prepare(opts)
    bundle = load(pressure)
    if not opts.sun:
        save(opts.out.with_name("input.json"), bundle.info)
    save(opts.out, trial(pressure, bundle, opts.sun))
