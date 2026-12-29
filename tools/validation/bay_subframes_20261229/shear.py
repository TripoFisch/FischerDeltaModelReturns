"""Projected native pressure and gradient costs for continuous marine transport."""

from time import perf_counter
from unittest.mock import patch

import numpy as np
from pressure_space import Core
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import splu

import energy
from affine_split import REF, describe, push, shape_multiplier
from smooth_graph import SIDES, field
from subframe_data import N, case, read, save, write_private
from triangle_flux import Domain


def templates(d, ids, change):
    # Twenty local inputs. The first 14 are the original free and prescribed
    # controls. The last six describe the linear native transport target.
    cost = np.zeros((d.size, 20, 20))
    shear = np.zeros_like(cost)
    error = 0.0
    t, w = np.polynomial.legendre.leggauss(3)
    t = 0.5 * (1 + t)
    w *= 0.5
    test = np.array([1.0, 0.41])
    check = np.zeros(2)
    for i in range(0, d.size, 128):
        sub = slice(i, i + 128)
        p = d.xy[d.tri[sub]]
        edges = d.tangent[ids[sub]]
        lengths = d.width[ids[sub]]
        span = lengths.max(axis=1)
        radius = d.double[sub] / lengths.sum(axis=1)
        v = (p - p.mean(axis=1)[:, None, :]) / span[:, None, None]
        k = len(v)
        u = np.zeros((k, 2, 14))
        u[:, :, :3] = change[sub]
        u[:, :, 12:] = np.eye(2)
        node = np.zeros((k, 3, 2, 1, 14))
        mid = np.zeros_like(node)
        for j in range(3):
            node[:, j, :, 0, 3 + 2 * j : 5 + 2 * j] = np.eye(2)
            mid[:, j, :, 0, 9 + j] = edges[:, j]
        coeff, up, inv, res = shape_multiplier(v, u, node, mid)
        error = max(error, res)
        for m, (l, r) in enumerate(SIDES):

            def velocity(x, part=coeff[:, m], map_to_physical=up):
                return push(map_to_physical, field(part, x))[:, :, 0, :]

            for ti, s in enumerate(t):
                for tj, q in enumerate(t):
                    bary = np.ones(3) * (1 - s) * (1 - q) / 3
                    bary[l] += s
                    bary[r] += (1 - s) * q
                    x = np.broadcast_to(bary @ REF, (k, 2))
                    weight = (2.0 / 3.0) * w[ti] * w[tj] * (1.0 - s)
                    vel = np.zeros((k, 2, 20))
                    vel[:, :, :14] = velocity(x)
                    vel[:, :, 14:] = -np.kron(bary, np.eye(2))
                    cost[sub] += weight * (vel.transpose(0, 2, 1) @ vel)
                    # Exact for a quadratic within the current polynomial
                    # piece. The extension is evaluated in reference space.
                    slopes = np.stack(
                        [
                            velocity(x + 0.5 * a) - velocity(x - 0.5 * a)
                            for a in np.eye(2)
                        ],
                        axis=2,
                    )
                    grad = np.einsum("kian,kaj->kijn", slopes, inv).reshape(k, 4, 14)
                    grad *= (radius / span)[:, None, None]
                    shear[sub, :14, :14] += weight * (grad.transpose(0, 2, 1) @ grad)
        # Constant exact match gives neither a shear nor projection penalty.
        x = np.zeros((k, 20))
        x[:, 3:9] = np.tile(test, 3)
        x[:, 9:12] = edges @ test
        x[:, 12:] = np.tile(test, 4)
        for j, block in enumerate((cost, shear)):
            diff = np.einsum("ki,kij,kj->k", x, block[sub], x)
            check[j] = max(check[j], float(abs(diff).max()))
    return cost, shear, {"matrix": error, "uniform_error": check.tolist()}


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
    a = a[active, :][:, active]
    rhs = np.zeros((ndof, N))
    np.add.at(rhs, layout, -right)
    rhs = rhs[active]
    normal = diags(1.0 / np.sqrt(a.diagonal()))
    solver = splu((normal @ a @ normal).tocsc(), permc_spec="MMD_AT_PLUS_A")
    unknown = normal @ solver.solve(normal @ rhs)
    residual = np.linalg.norm(a @ unknown - rhs, axis=0) / np.maximum(
        np.linalg.norm(rhs, axis=0), 1.0e-14
    )
    values = np.zeros((ndof, N))
    values[active] = unknown
    reference = np.einsum("kij,kij->j", external, block[:, 12:, 12:] @ external)
    state = np.concatenate((values[layout], external), axis=1)
    objective = np.einsum("kij,kij->j", state, block @ state)
    ratio = objective / reference
    transport = u + change @ values[d.tri]
    vertex = values[n : 3 * n].reshape(n, 2, 1, N)
    middle = d.tangent[:, :, None, None] * values[3 * n :, None, None, :]
    record = {
        "freedoms": len(active),
        "residual": float(residual.max()),
        "ratio": ratio.tolist(),
        "positive": bool((objective > 0.0).all()),
        "prepare_s": perf_counter() - tic,
    }
    return (transport, vertex, middle), record


def location(d, ids, triangle):
    ix = int(np.flatnonzero(d.orig == triangle)[0])
    close = ids[ix]
    incident = np.unique(np.r_[d.first[close], d.second[close]])
    p = d.centre[ix]
    points = d.xy[d.edges[d.joins]]
    line = points[:, 1] - points[:, 0]
    shift = np.einsum("ij,ij->i", p - points[:, 0], line) / (line**2).sum(axis=1)
    offset = p - points[:, 0] - np.clip(shift, 0.0, 1.0)[:, None] * line
    distances = np.linalg.norm(offset, axis=1)
    j = int(np.argmin(distances))
    return {
        "cell": describe(d, ix),
        "adjacent": [
            describe(d, int(i))
            for i in np.unique(incident[incident >= 0] // 3)
            if i != ix
        ],
        "port": int(d.z.owner[j]),
        "face_nodes": d.edges[d.joins[j]].tolist(),
        "distance_m": float(distances[j]),
        "closer_restored_m": float(distances[d.z.owner >= 25].min()),
    }


def run():
    z, _info, c = case("original")
    d = Domain(z, c)
    ids = energy.edge_index(d)
    geo = d.unit("geometry")[:2]
    core = Core(z, c)
    impulse_error = core.impulse_check()
    print("native unit", impulse_error, flush=True)
    direct = (
        core.fixed_impulse.reshape(2, len(z.x), N).transpose(1, 0, 2)
        * z.depth[:, None, None]
    )
    target = direct[d.tri].reshape(d.size, 6, N)
    tic = perf_counter()
    change = energy.potential(d)
    cost, shear, checks = templates(d, ids, change)
    checks.update(impulse=impulse_error, seconds=perf_counter() - tic)
    print("template", checks, flush=True)
    scenarios = {}

    def private(name, samples):
        return write_private("visc-" + name, samples)

    with (
        patch.object(energy, "solve", solve),
        patch.object(energy, "write_private", private),
    ):
        for name in ("gradient", "projection", "combined"):
            scenarios[name] = energy.one(
                d, c, ids, geo, (cost, shear, target), change, name
            )
    base = read("variational")["laws"]["energy"]
    cells = set()
    for row in (base, *scenarios.values()):
        for t in ("4", "16"):
            for m in ("minimum", "tide_minimum"):
                cells.add(row[t]["peak"][m]["cell"]["original_triangle"])
    context = {str(i): location(d, ids, i) for i in sorted(cells)}
    return {"templates": checks, "laws": scenarios, "context": context}


if __name__ == "__main__":
    save("viscosity", run())
