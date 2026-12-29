"""Linear time operators on pressure alone. All real contact targets retained."""

from unittest.mock import patch

import numpy as np
from fdmr_plugins.fvcom.flux import edge_normals
from pressure_space import Core
from scipy.interpolate import CubicSpline

import affine_split as affine
import energy
import shear
from clock_error import fit
from hourly import port_flow
from stream_trial import pointwise
from subframe_data import WINDOW, N, case, old, read, save, weights, write_private
from triangle_flux import Domain
from withheld import assess, scores


def coefficients(step):
    base, target, w = weights(step)
    unit = np.eye(len(base))
    ind = target // step
    linear = (1 - w[:, None]) * unit[ind] + w[:, None] * unit[ind + 1]
    cubic = CubicSpline(base, unit, bc_type="natural")(target)
    local = np.zeros_like(cubic)
    for ix, pos in enumerate(target):
        ids = np.arange(4) + np.clip(ind[ix] - 1, 0, len(base) - 4)
        for j in ids:
            others = base[ids[ids != j]]
            local[ix, j] = np.prod((pos - others) / (base[j] - others))
    harmonic, _ = fit(base, unit, step)
    return {
        "linear": linear,
        "spline": cubic,
        "local": local,
        "tidal": harmonic[target],
    }


def prepare(d, c):
    z = d.z
    ids = energy.edge_index(d)
    u, port, _, _ = d.unit("geometry")
    native = (
        Core(z, c).fixed_impulse.reshape(2, len(z.x), N).transpose(1, 0, 2)
        * z.depth[:, None, None]
    )
    target = native[d.tri].reshape(d.size, 6, N)
    change = energy.potential(d)
    cost, shear_cost, _checks = shear.templates(d, ids, change)
    state, meta = shear.solve(d, ids, u, (cost, shear_cost, target), change, "combined")
    correction, v, mid = state
    port, mass = energy.mass(d, ids, correction)
    with (
        patch.object(affine, "shapes", lambda *_: (v, mid, ids)),
        patch.object(affine, "METHODS", ("combined",)),
    ):
        out, _, a, _ = affine.compute(d, correction)
    return out[:, :, 0, :], port, correction, v, mass, a["combined"], meta


def test(d, c, state, step):
    z = d.z
    basis, port, current, vertex, mass, precision, metadata = state
    normal = edge_normals(z, z.join.tolist())[:, 2:]
    base, target, _ = weights(step)
    truth = z.q[WINDOW]
    ix = np.searchsorted(c.rows, WINDOW)
    assert np.array_equal(c.rows[ix], WINDOW)
    a = c.a[ix]
    depth = z.depth[None, :] + a @ c.m
    ocean = np.einsum("ij,jnd->ind", a, c.base)
    original = port_flow(z, normal, depth, ocean)
    stored = c.ref[ix[base]]
    actual = port_flow(z, normal, depth[base], stored)
    delta = truth - original
    h = d.hcell + a @ c.m[:, d.tri].mean(axis=2)
    ambient = np.einsum("ij,jnd->ind", a, c.base[:, d.tri].mean(axis=2))
    vel = stored[:, d.tri].astype(float).mean(axis=2)
    pressure = ((vel - ambient[base]) * h[base, :, None]).reshape(len(base), -1)
    errors = {}
    info = {}
    archive = {"rows": WINDOW[target]}
    for label, t in coefficients(step).items():
        assert abs(t.sum(axis=1) - 1.0).max() < 1.0e-7
        rhs = delta[target] - t @ delta[base]
        raw = original[target] + t @ (actual - original[base])
        adjusted = raw + rhs @ port.T
        scale = float(abs(rhs).sum(axis=1).max())
        bounds = {k: s * scale for k, s in precision.items()}
        budget = old.residual(adjusted, truth[target])
        bank = scale * max(mass.values())
        valid = (
            max(bank, bounds["flux"], bounds["divergence"]) < 1.0e-6
            and max(2 * bounds["shared_trace"], bounds["bank"], bounds["spoke"])
            < 1.0e-7
            and not budget["release"]
            and not budget["sign"]
        )
        row = {
            "max_weight": float(abs(t).max()),
            "sum_abs_weight": float(abs(t).sum(axis=1).max()),
            "signal": scale,
            "bounds": bounds,
            "budget": budget,
            "raw": old.residual(raw, truth[target]),
            "local": bank,
            "passes": valid,
            "point": pointwise(d, vertex, 0, current, rhs),
        }
        for name in (label, "raw_" + label):
            errors[name] = np.empty((len(target), d.size), np.float32)
        for begin in range(0, len(target), 12):
            sl = slice(begin, begin + 12)
            frame = target[sl]
            measured = c.ref[ix[frame]][:, d.tri].astype(float).mean(axis=2)
            shape = measured.shape
            coarse = (t[sl] @ pressure).reshape(shape)
            extra = (rhs[sl] @ basis.reshape(-1, N).T).reshape(shape)
            for name, value in ((label, coarse + extra), ("raw_" + label, coarse)):
                errors[name][sl] = np.linalg.norm(
                    ambient[frame] + value / h[frame, :, None] - measured, axis=2
                )
        info[label] = row
        archive[label + "_rates"] = rhs
        archive[label + "_weights"] = t
    initial = read("viscosity")["laws"]["combined"][str(step)]["methods"]["stats"]
    stats = {k: initial[k] for k in ("velocity", "transport")}
    for name, e in errors.items():
        stats[name] = scores(e, d)
        archive[name + "_trace"] = np.column_stack(
            (np.sqrt((e.astype(float) ** 2).mean(1)), e.max(1))
        )
        i, j = np.unravel_index(e.argmax(), e.shape)
        if name in info:
            info[name]["witness"] = {
                "row": int(WINDOW[target[i]]),
                "cell": affine.describe(d, int(j)),
            }
    reproduction = max(
        abs(initial[ref][r][k] - stats[current][r][k])
        for current, ref in (("linear", "tide_minimum"), ("raw_linear", "tide"))
        for r in stats[current]
        for k in stats[current][r]
    )
    assert reproduction <= 1.0e-6
    assessment = assess(stats)
    for m, v in info.items():
        v["eligible"] = bool(
            v["passes"]
            and assessment[m]["all_velocity"]
            and metadata["residual"] <= 1.0e-7
            and max(metadata["ratio"]) <= 1.0000001
            and metadata["positive"]
        )
        print(
            step,
            m,
            v["eligible"],
            stats[m]["domain"],
            v["budget"]["release"],
            flush=True,
        )
    return {
        "stats": stats,
        "assessment": assessment,
        "time": info,
        "replay": reproduction,
        "series": write_private("pressure-" + str(step), archive),
    }


def run():
    z, _m, c = case("original")
    d = Domain(z, c)
    state = prepare(d, c)
    cases = {str(s): test(d, c, state, s) for s in (4, 16)}
    joint = [
        k
        for k, v in cases["4"]["time"].items()
        if v["eligible"] and cases["16"]["time"][k]["eligible"]
    ]
    return {"cases": cases, "both": joint, "solve": state[-1]}


if __name__ == "__main__":
    save("pressuretime", run())
