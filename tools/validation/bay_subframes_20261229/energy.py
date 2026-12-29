"""Energy-minimizing cubic streamfunctions with prescribed boundary fluxes."""

from time import perf_counter
from unittest.mock import patch

import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import splu

import affine_split as affine
import withheld
from smooth_graph import SIDES, field
from stream_trial import corrections, pointwise
from subframe_data import WINDOW, N, case, read, save, weights, write_private
from triangle_flux import Domain


def edge_index(d):
    ids = np.full(3 * d.size, -1)
    ids[d.first] = np.arange(len(d.first))
    ids[d.second[d.internal]] = d.internal
    assert np.all(ids >= 0)
    return ids.reshape(d.size, 3)


def freedoms(d, ids):
    n = len(d.xy)
    # The scalar correction is zero on all boundary edges. Solid-wall
    # endpoint vectors are zero rather than extrapolated through a corner.
    boundary = np.unique(d.edges[d.second < 0])
    bank = np.unique(d.edges[d.shore])
    scalar = np.arange(n)
    vectors = n + np.arange(2 * n).reshape(-1, 2)
    mid = 3 * n + np.arange(len(d.first))
    layout = np.column_stack(
        [scalar[d.tri], vectors[d.tri].reshape(d.size, -1), mid[ids]]
    )
    active = np.setdiff1d(np.unique(layout), np.r_[boundary, vectors[bank].ravel()])
    return layout, active


def potential(d):
    # Every increment in psi corresponds to the constant rotated gradient
    # of its linear interpolant. The local cubic uses those endpoint differences.
    p = d.xy[d.tri]
    a = p[:, 1] - p[:, 0]
    b = p[:, 2] - p[:, 0]
    determinant = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    return (
        (p[:, SIDES[:, 1]] - p[:, SIDES[:, 0]]) / determinant[:, None, None]
    ).transpose(0, 2, 1)


def gram(v, basis, edges):
    k = len(v)
    # Local map from three scalar changes, six vertex components, three
    # midpoint tangent speeds and two prescribed transport components.
    u = np.zeros((k, 2, 14))
    u[:, :, :3] = basis
    u[:, :, 12:] = np.eye(2)
    node = np.zeros((k, 3, 2, 1, 14))
    mid = np.zeros_like(node)
    for j in range(3):
        node[:, j, :, 0, 3 + 2 * j : 5 + 2 * j] = np.eye(2)
        mid[:, j, :, 0, 9 + j] = edges[:, j]
    coeff, up, _, res = affine.shape_multiplier(v, u, node, mid)
    # A Duffy map from a square. The degree-four square of each vector
    # has degree at most five after including the Jacobian 1-s.
    t, w = np.polynomial.legendre.leggauss(3)
    t = 0.5 * (1 + t)
    w *= 0.5
    total = np.zeros((k, 14, 14))
    control = 0.0
    for m, (l, r) in enumerate(SIDES):
        for i, s in enumerate(t):
            for j, q in enumerate(t):
                x = np.broadcast_to(
                    s * affine.REF[l] + (1 - s) * q * affine.REF[r], (k, 2)
                )
                vel = affine.push(up, field(coeff[:, m], x))[:, :, 0, :]
                weight = (2.0 / 3.0) * w[i] * w[j] * (1.0 - s)
                control += weight
                total += weight * (vel.transpose(0, 2, 1) @ vel)
    assert abs(control - 1.0) < 1.0e-13
    return total, res


def templates(d, ids):
    change = potential(d)
    cost = np.empty((d.size, 14, 14))
    residual = 0.0
    check = 0.0
    test = np.array([1.0, 0.41])
    for i in range(0, d.size, 180):
        sel = slice(i, i + 180)
        p = d.xy[d.tri[sel]]
        v = (p - p.mean(axis=1)[:, None, :]) / d.width[ids[sel]].max(axis=1)[
            :, None, None
        ]
        tangent = d.tangent[ids[sel]]
        cost[sel], error = gram(v, change[sel], tangent)
        # A constant vector with matching endpoint and middle controls
        # must retain the original squared speed per unit area.
        x = np.zeros((len(p), 14))
        x[:, 3:9] = np.tile(test, 3)
        x[:, 9:12] = tangent @ test
        x[:, 12:] = test
        sq = np.einsum("ki,kij,kj->k", x, cost[sel], x)
        check = max(check, float(abs(sq - test @ test).max()))
        residual = max(residual, error)
    return cost, change, {"constant_energy": check, "algebra": residual}


def solve(d, ids, u, cost, change, law):
    tic = perf_counter()
    layout, active = freedoms(d, ids)
    rows = np.repeat(layout, 12, axis=1).ravel()
    cols = np.tile(layout, (1, 12)).ravel()
    n = len(d.xy)
    ndof = 3 * n + len(d.first)
    weight = 0.5 * d.double / (d.hcell**law)
    block = cost * weight[:, None, None]
    a = coo_matrix(
        (block[:, :12, :12].ravel(), (rows, cols)), shape=(ndof, ndof)
    ).tocsr()
    a = a[active, :][:, active]
    rhs = np.zeros((ndof, N))
    np.add.at(rhs, layout, -(block[:, :12, 12:] @ u))
    rhs = rhs[active]
    # Jacobi scaling handles the different units of scalar and derivative.
    normal = diags(1.0 / np.sqrt(a.diagonal()))
    pre = normal @ a @ normal
    solver = splu(pre.tocsc(), permc_spec="MMD_AT_PLUS_A")
    unknown = normal @ solver.solve(normal @ rhs)
    err = a @ unknown - rhs
    rnorm = np.linalg.norm(err, axis=0) / np.maximum(
        np.linalg.norm(rhs, axis=0), 1.0e-14
    )
    values = np.zeros((ndof, N))
    values[active] = unknown
    energy0 = np.einsum("kij,kij->j", u, block[:, 12:, 12:] @ u)
    assembled = np.concatenate((values[layout], u), axis=1)
    energy = np.einsum("kij,kij->j", assembled, block @ assembled)
    ratio = energy / energy0
    scalar = values[:n]
    transport = u + change @ scalar[d.tri]
    vertex = values[n : 3 * n].reshape(n, 2, 1, N)
    middle = d.tangent[:, :, None, None] * values[3 * n :, None, None, :]
    record = {
        "freedoms": len(active),
        "nonzero": int(a.nnz),
        "factor_nonzero": int(solver.nnz),
        "residual": float(rnorm.max()),
        "ratio": ratio.tolist(),
        "positive": bool((energy > 0.0).all()),
        "prepare_s": perf_counter() - tic,
    }
    actual = (transport, vertex, middle)
    return actual, record


def mass(d, ids, transport):
    flow = np.einsum("id,idj->ij", d.normal, transport[d.first // 3])
    ii = d.internal
    other = np.einsum("id,idj->ij", d.normal[ii], transport[d.second[ii] // 3])
    local = (
        flow[ids]
        * np.where(d.first[ids] // 3 == np.arange(d.size)[:, None], 1.0, -1.0)[
            :, :, None
        ]
    )
    port = np.zeros((N, N))
    np.add.at(port, d.z.owner, -flow[d.joins])
    check = {
        "shared": float(abs(flow[ii] - other).max()),
        "contact": float(abs(port - np.eye(N)).max()),
        "balance": float(abs(local.sum(axis=1)).max()),
        "sea": float(abs(flow[d.sea].sum(axis=0) - 1.0).max()),
        "bank": float(abs(flow[d.shore]).max()),
    }
    return port, check


def one(d, c, ids, geometry, cost, change, law):
    state, report = solve(d, ids, geometry[0], cost, change, law)
    u, vertex, mid = state
    port, report["flux"] = mass(d, ids, u)

    def controls(domain, units):
        assert domain is d and units is u
        return vertex, mid, ids

    t = perf_counter()
    with (
        patch.object(affine, "shapes", controls),
        patch.object(affine, "METHODS", ("minimum",)),
    ):
        out, _, checks, notes = affine.compute(d, u)
    report["basis_s"] = perf_counter() - t
    report["affine"] = notes
    fields = {"geometry": geometry, "minimum": (out[:, :, 0, :], port)}
    valid = (
        report["residual"] <= 1.0e-7
        and max(report["ratio"]) <= 1.0000001
        and report["positive"]
    )
    for step in (4, 16):
        _, positions, _ = weights(step)
        cert = {}
        for kind, v in corrections(d, c, step).items():
            scale = float(abs(v).sum(axis=1).max())
            error = {k: scale * x for k, x in checks["minimum"].items()}
            boundary = max(report["flux"].values()) * scale
            precise = (
                max(error["flux"], error["divergence"], boundary) < 1.0e-6
                and max(2 * error["shared_trace"], error["bank"], error["spoke"])
                < 1.0e-7
            )
            cert[kind] = {
                "ratio_scale": scale,
                "bounds": error,
                "boundary": boundary,
                "holds": precise,
                "profile": pointwise(d, vertex, 0, u, v),
            }
        previous = withheld.scores
        peaks = []

        def score(e, g, prior=previous, checkpoint=peaks, times=positions):
            i, j = np.unravel_index(e.argmax(), e.shape)
            checkpoint.append(
                {"row": int(WINDOW[times[i]]), "cell": affine.describe(g, int(j))}
            )
            return prior(e, g)

        def store(name, pairs):
            return write_private("cost-" + str(law) + "-" + name, pairs)

        with (
            patch.object(withheld, "write_private", store),
            patch.object(withheld, "scores", score),
        ):
            result = withheld.compare(d, c, step, fields)
        reference = read("withheld")["records"][str(step)]["stats"]
        assert result["stats"]["tide_geometry"] == reference["tide_geometry"]
        qualified = {}
        for test, clock in (("minimum", "primary"), ("tide_minimum", "with_tide")):
            qualified[test] = (
                valid
                and cert[clock]["holds"]
                and result["assessment"][test]["all_velocity"]
                and not result["tide_contact"]["minimum"]["release"]
            )
        report[str(step)] = {
            "cert": cert,
            "methods": result,
            "decision": qualified,
            "peak": dict(zip(result["stats"], peaks, strict=True)),
        }
        print(
            law,
            step,
            "residual",
            report["residual"],
            "ratio",
            max(report["ratio"]),
            "velocity",
            result["stats"]["tide_minimum"]["domain"],
            qualified,
            flush=True,
        )
    return report


def run():
    z, _m, c = case("original")
    d = Domain(z, c)
    ids = edge_index(d)
    geometry = d.unit("geometry")[:2]
    t = perf_counter()
    cost, change, stats = templates(d, ids)
    stats["seconds"] = perf_counter() - t
    print(stats, flush=True)
    return {
        "templates": stats,
        "laws": {
            k: one(d, c, ids, geometry, cost, change, p)
            for k, p in (("energy", 1), ("speed", 2), ("shallow", 5.0 / 3.0))
        },
    }


if __name__ == "__main__":
    save("variational", run())
