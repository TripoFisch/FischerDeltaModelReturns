"""Linear time operators on pressure alone. All real contact targets retained."""

from time import perf_counter
from unittest.mock import patch

import numpy as np
from fdmr_plugins.fvcom.flux import edge_normals
from pressure_space import Core
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import splu

import affine_split as affine
import energy
import shear
from hourly import port_flow
from pressure_clock import coefficients
from stream_trial import pointwise
from subframe_data import WINDOW, N, case, old, save, weights, write_private
from triangle_flux import Domain
from withheld import assess, scores


def solve(d, ids, u, blocks, change, law):
    tic = perf_counter()
    cost, shear, target = blocks
    layout, active = energy.freedoms(d, ids)
    rows = np.repeat(layout, 12, axis=1).ravel()
    cols = np.tile(layout, (1, 12)).ravel()
    n = len(d.xy)
    ndof = 3 * n + len(d.first)
    weight = 0.5 * d.double / d.hcell
    update = {"gradient": True, "projection": False, "combined": True}[law]
    block = weight[:, None, None] * ((cost + shear) if update else cost)
    external = np.zeros((d.size, 8, N))
    external[:, :2] = u
    if law != "gradient":
        external[:, 2:] = target
    right = np.einsum("kij,kjn->kin", block[:, :12, 12:], external)
    a = coo_matrix(
        (block[:, :12, :12].ravel(), (rows, cols)), shape=(ndof, ndof)
    ).tocsr()
    shore = d.edges[d.shore]
    count = np.bincount(shore.ravel(), minlength=n)
    free = np.flatnonzero(count == 1)
    which = np.full(n, -1, dtype=int)
    which[shore.ravel()] = np.repeat(d.shore, 2)
    tangent = d.tangent[which[free]]
    dry_normal = d.normal[which[free]] / d.width[which[free], None]
    # A sparse change of basis with one unit tangent per eligible bank node.
    tx = np.column_stack((n + 2 * free, n + 2 * free + 1)).ravel()
    ty = np.repeat(np.arange(len(free)) + len(active), 2)
    transform = coo_matrix(
        (
            np.r_[np.ones(len(active)), tangent.ravel()],
            (np.r_[active, tx], np.r_[np.arange(len(active)), ty]),
        ),
        shape=(ndof, len(active) + len(free)),
    ).tocsr()
    a = (transform.T @ a @ transform).tocsr()
    rhs = np.zeros((ndof, N))
    np.add.at(rhs, layout, -right)
    rhs = transform.T @ rhs
    normal = diags(1.0 / np.sqrt(a.diagonal()))
    solver = splu((normal @ a @ normal).tocsc(), permc_spec="MMD_AT_PLUS_A")
    unknown = normal @ solver.solve(normal @ rhs)
    residual = np.linalg.norm(a @ unknown - rhs, axis=0) / np.maximum(
        np.linalg.norm(rhs, axis=0), 1.0e-14
    )
    values = transform @ unknown
    reference = np.einsum("kij,kij->j", external, block[:, 12:, 12:] @ external)
    state = np.concatenate((values[layout], external), axis=1)
    objective = np.einsum("kij,kij->j", state, block @ state)
    ratio = objective / reference
    transport = u + change @ values[d.tri]
    vertex = values[n : 3 * n].reshape(n, 2, 1, N)
    middle = d.tangent[:, :, None, None] * values[3 * n :, None, None, :]
    record = {
        "freedoms": len(active) + len(free),
        "released": len(free),
        "bank_normal": float(
            abs(np.einsum("ij,ijmn->imn", dry_normal, vertex[free])).max()
        ),
        "residual": float(residual.max()),
        "ratio": ratio.tolist(),
        "positive": bool((objective > 0.0).all()),
        "prepare_s": perf_counter() - tic,
    }
    return (transport, vertex, middle), record


def test(d, c, state, step, law):
    z = d.z
    basis, port, current, vertex, mass, precision, metadata = state
    normal = edge_normals(z, z.join.tolist())[:, 2:]
    base, target, _ = weights(step)
    selected = np.flatnonzero(target % 4 == 0)
    target = target[selected]
    truth = z.q[WINDOW]
    ix = np.searchsorted(c.rows, WINDOW)
    ix[np.arange(len(WINDOW)) % 4 != 0] = 0
    assert np.array_equal(c.rows[ix[::4]], WINDOW[::4])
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
        t = t[selected]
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
    truth_uv = c.ref[ix[target]][:, d.tri].astype(float).mean(axis=2)
    t = coefficients(step)["linear"][selected]
    stats = {}
    for name, predicted in (("velocity", vel), ("transport", vel * h[base, :, None])):
        got = (t @ predicted.reshape(len(base), -1)).reshape(truth_uv.shape)
        if name == "transport":
            got /= (t @ h[base])[:, :, None]
        stats[name] = scores(
            np.linalg.norm(got - truth_uv, axis=2).astype(np.float32), d
        )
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
    assessment = assess(stats)
    for m, v in info.items():
        v["eligible"] = bool(
            v["passes"]
            and assessment[m]["all_velocity"]
            and metadata["residual"] <= 1.0e-7
            and max(metadata["ratio"]) <= 1.0000001
            and metadata["positive"]
        )
        print(law, step, m, v["eligible"], stats[m]["domain"]["max_ms"], flush=True)
    return {
        "stats": stats,
        "assessment": assessment,
        "time": info,
        "hidden": len(target),
        "series": write_private("shoretransfer-" + law + "-" + str(step), archive),
    }


def run():
    z, _m, c = case("sleeve")
    d = Domain(z, c)
    ids = energy.edge_index(d)
    u, port, _, _ = d.unit("geometry")
    native = (
        Core(z, c).fixed_impulse.reshape(2, len(z.x), N).transpose(1, 0, 2)
        * z.depth[:, None, None]
    )
    target = native[d.tri].reshape(d.size, 6, N)
    change = energy.potential(d)
    cost, shear_cost, _checks = shear.templates(d, ids, change)
    result = {}
    for law in ("combined", "projection", "gradient"):
        state, meta = solve(d, ids, u, (cost, shear_cost, target), change, law)
        correction, v, mid = state
        port, mass = energy.mass(d, ids, correction)

        def controls(domain, source, vectors=v, centres=mid):
            return vectors, centres, ids

        with (
            patch.object(affine, "shapes", controls),
            patch.object(affine, "METHODS", ("combined",)),
        ):
            out, _, a, _ = affine.compute(d, correction)
        inp = out[:, :, 0, :], port, correction, v, mass, a["combined"], meta
        cases = {str(s): test(d, c, inp, s, law) for s in (16,)}
        joint = [
            k
            for k, q in cases["16"]["time"].items()
            if q["eligible"]
            and cases["16"]["time"][k]["eligible"]
            and meta["bank_normal"]
            * max(x["time"][k]["signal"] for x in cases.values())
            < 1.0e-7
        ]
        result[law] = {"cases": cases, "both": joint, "solve": meta}
    return {"laws": result}


if __name__ == "__main__":
    save("shoretransfer", run())
