"""Directional transport of a temperature profile under registered depth rules."""

import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from acquire import ensure
from audit import save, utc
from heat_kernel import compare
from layers import collapse, momentum, property_at, stacked
from march_inputs import parser, prepare, read_property
from penetration import deposit, derivative, feedback, profile, winds
from surface import WATER_RHO_CP, read_flux
from transport_check import WINDOWS, digest
from transport_steps import advance, directed, interval

LABELS = ("surface", "mixed", "entrain", "work", "response")
NAMES = ("salt", "unheated") + LABELS + tuple(k + "_solar" for k in LABELS)


def march(plan, initial, c, anchor, beta, area, net, sun):
    sigma = c.sigma
    owners = len(area)
    groups = len(sigma)
    upper = np.zeros((groups, owners))
    upper[0] = 1.0
    full = np.broadcast_to(sigma[:, None], upper.shape)
    fields = np.vstack((initial[0], np.tile(initial[1], (len(NAMES) - 1, 1))))
    start = fields @ plan.V[0]
    heat = np.zeros((len(NAMES), owners))
    scale = abs(fields) @ plan.V[0]
    boundary = np.zeros_like(scale)
    balance = np.zeros_like(scale)
    bound = 0.0
    shares = np.zeros((2, groups, owners))
    response_gap = 0.0
    maximum = 0.0
    for k, count in enumerate(plan.counts):
        v = plan.V[k]
        dt = plan.block / count
        entrain, work = deposit(c, (k + 0.5) * plan.block)
        shares += np.stack((entrain, work)) / len(plan.counts)
        paths = (upper, full, entrain, work, entrain)
        sunlight = (sun[k] + sun[k + 1]) * 0.5
        for j in range(count):
            f = (j + 0.5) / count
            b = (j + 1) / count
            w = (1 - b) * plan.V[k] + b * plan.V[k + 1]
            q = (1 - f) * plan.Q[k] + f * plan.Q[k + 1]
            s = directed(plan.L, plan.R, v, w, q, dt, False)
            maximum = max(maximum, s.cfl)
            outside = fields * s.adjustment
            boundary += outside.sum(1)
            scale += abs(outside).sum(1)
            for u in range(len(fields)):
                fields[u], _, _, _ = advance(s, fields[u], False)
            for i in range(2, len(fields)):
                method = (i - 2) % len(LABELS)
                weights = paths[method]
                power = net + sunlight if i >= 2 + len(LABELS) else net
                active = method == len(LABELS) - 1
                rate = (
                    feedback(
                        fields[i, :owners], anchor, beta, power, weights[0], area, dt, w[:owners]
                    )
                    if active
                    else power
                )
                source = rate * area * dt / WATER_RHO_CP
                deposited = weights * source
                bound = max(
                    bound,
                    float(np.max(abs(deposited.sum(0) - source) / np.maximum(1.0, abs(source)))),
                )
                fields[i] += deposited.ravel() / w
                heat[i] += source
                scale[i] += abs(source).sum()
                if active:
                    error = np.max(abs(rate - power + beta * (fields[i, :owners] - anchor)))
                    response_gap = max(response_gap, float(error))
            v = w
        residual = abs(fields @ v - start - boundary - heat.sum(1)) / np.maximum(1.0, scale)
        balance = np.maximum(balance, residual)
        ensure(np.max(balance) < 5e-12, "energy or scalar ledger")
    ensure(response_gap < 1.0e-8 and bound < 1.0e-11, "unaccounted source")
    ensure(np.isfinite(fields).all(), "nonfinite temperature")
    ledger = {
        k: {
            "initial": float(start[i]),
            "final": float(fields[i] @ v),
            "external": float(boundary[i]),
            "source": float(heat[i].sum()),
            "scale": float(scale[i]),
            "maximum_relative": float(balance[i]),
        }
        for i, k in enumerate(NAMES)
    }
    return SimpleNamespace(
        state=fields,
        ledger=ledger,
        maximum=maximum,
        heat=heat,
        shares=shares,
        response_gap=response_gap,
        bound=bound,
    )


def layers(sigma, values, target, volume, mask):
    a = target.reshape(len(sigma), -1)[:, mask]
    v = volume[mask]
    out = {}
    for key, trial in values.items():
        diff = trial.reshape(len(sigma), -1)[:, mask] - a
        layer = np.average(diff**2, axis=1, weights=v)
        rms = np.sqrt(layer)
        out[key] = {
            "top": float(rms[0]),
            "bottom": float(rms[-1]),
            "profile": float(np.sqrt(sigma @ layer)),
        }
    return out


def summarize(mask, c, area, z, beta, duration):
    w = area[mask]

    def avg(x):
        return float(np.average(x[mask], weights=w))

    return {
        "wind": avg(c.wind),
        "depth": avg(c.depth),
        "conductance": avg(beta),
        "density_difference": avg(c.rho[-1] - c.rho[0]),
        "weights": {
            tag: [avg(y) for y in group] for tag, group in zip(("entrain", "work"), z.shares)
        },
        "rates": {
            tag: float(y[mask].sum() * WATER_RHO_CP / w.sum() / duration)
            for tag, y in zip(NAMES, z.heat)
        },
    }


def trial(p):
    net, sun, receipt = read_flux(p)
    wind = winds(p)
    source = Path(__file__).resolve().parent.parent / "bay_pressure_heat_20261231" / "forcing.json"
    control = json.loads(source.read_bytes())
    s = stacked(p, momentum(p, 4), True)
    ensure(s.counts.tolist() == control["counts"], "prior clock")
    owners = len(p.g.area)
    anchor = property_at(p, 4, 0)[1, :owners]
    beta = derivative(anchor, wind)
    reports = []
    for i, (lo, hi) in enumerate(WINDOWS):
        a, b = 2 * lo, 2 * hi
        record = control["windows"]["4"][i]
        initial = property_at(p, 4, lo)
        ensure(digest(initial) == record["initial_sha256"], "different initial profile")
        depth = p.V[a] / p.g.area
        c = profile(initial, s.sigma, depth, wind)
        z = march(interval(s, lo, hi), initial, c, anchor, beta, p.g.area, net, sun[a : b + 1])
        ensure(digest(z.state[:2]) == record["control_sha256"], "salt or base temperature changed")
        ensure(digest(initial) == record["initial_sha256"], "initial property mutated")
        estimates = {"hold": initial[1], **{label: y for label, y in zip(NAMES[1:], z.state[1:])}}
        summaries = {
            label: {"low": float(y.min()), "high": float(y.max()), "sha256": digest(y)}
            for label, y in estimates.items()
        }
        means = {label: collapse(y[None, :], s.sigma)[0] for label, y in estimates.items()}
        # No future concentration enters march or the wind coefficients.
        later = property_at(p, 4, hi)
        target = read_property(p, hi)
        ensure(
            digest(target) == record["mean_target_sha256"]
            and np.max(abs(collapse(later, s.sigma) - target)) < 1.0e-10,
            "different target",
        )
        scores = compare(means["hold"], target[1], means, p.sites, p.g.area, p.V[b])
        by_depth = {}
        exposure = {}
        for key, mask in p.sites.items():
            if not mask.any():
                continue
            by_depth[key] = layers(s.sigma, estimates, later[1], p.V[b], mask)
            exposure[key] = summarize(mask, c, p.g.area, z, beta, (hi - lo) * 3600.0)
            for current, prior in (
                ("hold", "hold"),
                ("unheated", "unheated"),
                ("surface", "surface_signed"),
                ("surface_solar", "surface_signed_solar"),
                ("mixed", "mixed_signed"),
                ("mixed_solar", "mixed_signed_solar"),
            ):
                for metric in ("area_rms", "volume_rms", "volume_bias"):
                    ensure(
                        abs(scores[key][current][metric] - record["scores"][key][prior][metric])
                        < 1.0e-10,
                        "control changed",
                    )
        reports.append(
            {
                "start": utc(p.times[lo]),
                "finish": utc(p.times[hi]),
                "hours": hi - lo,
                "steps": int(s.counts[a:b].sum()),
                "max_fraction": z.maximum,
                "source_relative": z.bound,
                "response_gap": z.response_gap,
                "initial_sha256": digest(initial),
                "control_sha256": digest(z.state[:2]),
                "target_sha256": digest(later),
                "mean_target_sha256": digest(target),
                "summary": summaries,
                "ledger": z.ledger,
                "scores": scores,
                "profiles": by_depth,
                "exposure": exposure,
            }
        )
        print("ended", lo, hi, z.bound, z.response_gap, flush=True)
    return {
        "source": receipt["source"],
        "wind_sha256": digest(wind),
        "anchor_sha256": digest(anchor),
        "sigma": s.sigma.tolist(),
        "counts": s.counts.tolist(),
        "windows": reports,
    }


if __name__ == "__main__":
    opts = parser().parse_args()
    save(opts.out, trial(prepare(opts)))
