"""Conservative mouth profiles on triangles. Independent of nodal smoothing."""

import numpy as np

from mouth_grid import MESHES, freeze, read, save
from normal import model
from pin import contacts, samples, speed

EDGES = np.array([[0, 1], [1, 2], [2, 0]])


def geometry(xy):
    a = xy[EDGES[:, 1]] - xy[EDGES[:, 0]]
    length = np.linalg.norm(a, axis=1)
    normal = np.column_stack((a[:, 1], -a[:, 0])) / length[:, None]
    inward = xy.mean(0) - xy[EDGES].mean(1)
    normal[(inward * normal).sum(1) > 0] *= -1.0
    grad = np.linalg.inv(np.vstack((xy.T, np.ones(3))))[:, :2]
    return normal, length, np.column_stack((grad[:, 1], -grad[:, 0]))


def boundary(normals, uv):
    return np.einsum("tepk,ek->tep", uv[:, EDGES], normals)


def reconstruct(normals, face):
    # Each vertex sees two nonparallel normals, giving an affine vector field.
    out = np.zeros((len(face), 3, 2))
    for j in range(3):
        pair = normals[[j, j - 1]]
        out[:, j] = (
            np.column_stack((face[:, j, 0], face[:, j - 1, 1])) @ np.linalg.inv(pair).T
        )
    assert np.allclose(boundary(normals, out), face, atol=1.0e-9, rtol=1.0e-11)
    return out


def curl(uv, normals, gradient, sites):
    # Rotate grad(lambda_a lambda_b). This has no normal part on other edges.
    profile = boundary(normals, uv)
    update = np.zeros_like(uv)
    for k in sites:
        a, b = EDGES[k]
        unit = gradient[b] @ normals[k]
        desired = (profile[:, k, 1] - profile[:, k, 0]) * 0.5
        scale = desired / unit
        update[:, a] += scale[:, None] * gradient[b]
        update[:, b] += scale[:, None] * gradient[a]
    modified = uv + update
    curves = boundary(normals, modified)
    expected = profile.copy()
    for k in sites:
        expected[:, k] = expected[:, k].mean(1, keepdims=True)
    assert np.allclose(curves, expected, atol=1.0e-9, rtol=1.0e-12)
    return modified


def local(xy, depth, u, sites, kind):
    normal, width, basis = geometry(xy)
    h = depth[EDGES]
    hm = h.mean(1)
    assert np.all(depth > 0)
    v = boundary(normal, u)
    midpoint = v.mean(2) * hm * width
    exact = midpoint + (v[:, :, 1] - v[:, :, 0]) * (h[:, 1] - h[:, 0]) * width / 12.0
    if kind == "velocity":
        original = u
        new = curl(u, normal, basis, sites)
        after = boundary(normal, new)
        end = after.mean(2) * hm * width
        integrated = (
            end + (after[:, :, 1] - after[:, :, 0]) * (h[:, 1] - h[:, 0]) * width / 12.0
        )
        along = after * h
        checkmass = exact
    elif kind == "transport":
        # Use the solver's midpoint discharge plus a zero-mean affine component.
        # The same rule applies to the neighboring triangle's shared edge.
        phi = hm[:, None] * v
        original = reconstruct(normal, phi)
        new = curl(original, normal, basis, sites)
        along = boundary(normal, new)
        end = along.mean(2) * width
        integrated = end
        checkmass = midpoint
    else:
        raise ValueError(kind)
    off = sorted(set(range(3)) - set(sites))
    assert np.max(abs(end - midpoint)) < 1.0e-8
    reference = v * h if kind == "velocity" else phi
    previous = boundary(normal, original)
    now = boundary(normal, new)
    change = now - previous
    # Unit-normal agreement controls continuity along each whole linear face.
    lateral = abs(along[:, off] - reference[:, off])
    linear = abs(along[:, off] - v[:, off] * h[off])
    imbalance = np.sum(change.mean(2) * width, axis=1)
    physical = np.sum(integrated - checkmass, axis=1)
    stats = {
        "normal_jump_change": float(lateral.max(initial=0.0)),
        "local_only_normal_jump": float(linear.max(initial=0.0)),
        "neighbor_flux_change": float(
            abs(integrated[:, off] - checkmass[:, off]).max(initial=0.0)
        ),
        "max_numerical_flux_change": float(abs(end - midpoint).max()),
        "max_exact_product_change": float(abs(integrated - exact).max()),
        "max_divergence_integral": float(abs(imbalance).max()),
        "max_water_imbalance_change_m3s": float(abs(physical).max()),
        "max_speed": speed(new if kind == "velocity" else new / depth[:, None]),
        "old_speed": speed(u),
    }
    return new, stats, now, normal, width


def ideal():
    xy = np.array([[0.0, 0.0], [8.0, 0.0], [4.0, 3.0]])
    constant = np.array([[[0.0, 1.0], [0.0, 1.0], [0.0, 1.0]]])
    skew = np.array([[[0.0, 4.0], [0.0, -2.0], [0.1, 1.0]]])
    report = {}
    for kind in ("velocity", "transport"):
        for label, h, u in (
            ("uniform", np.ones(3), constant),
            ("sloping", np.array([1.0, 3.0, 4.0]), skew),
        ):
            new, checks, _, _, _ = local(xy, h, u, [0], kind)
            if label == "uniform":
                np.testing.assert_allclose(new, u, atol=1.0e-10)
            if label == "sloping":
                expected = 8.0 if kind == "velocity" else 0.0
                assert abs(checks["max_water_imbalance_change_m3s"] - expected) < 1.0e-8
            report[kind + "_" + label] = checks
    return report


def review(z, meta, uv, target, kind, details=False):
    xy = np.column_stack((z.x, z.y))
    labels = contacts(meta)
    groups = {}
    for label, mouth in labels.items():
        f = mouth["mesh"]
        tri = z.tri[f["cell"]]
        (edge,) = np.flatnonzero(np.isin(tri[EDGES], f["nodes"]).all(1))
        groups.setdefault(f["cell"], {})[int(edge)] = label
    report = {}
    cells = {}
    tests = {}
    series = {}
    for cell, table in groups.items():
        tri = z.tri[cell]
        h = z.depth[tri]
        new, ledger, face, norm, width = local(
            xy[tri], h, uv[:, tri], list(table), kind
        )
        cells[str(cell)] = ledger
        for edge, label in table.items():
            site = labels[label]
            f = site["mesh"]
            w = np.asarray(f["weights"])
            assert np.allclose(f["normal"], norm[edge])
            q = target[:, site["index"]]
            sign = -np.sign(q)
            requested = abs(q) > 0.000001
            attarget = face[:, edge]
            entered = np.einsum("j,tjk,k->t", w, new, norm[edge])
            middle = (
                0.5 * (new[:, EDGES[edge, 0]] + new[:, EDGES[edge, 1]]) @ norm[edge]
            )
            if kind == "velocity":
                solved = -attarget.mean(1) * width[edge] * f["depth"]
            else:
                solved = -attarget.mean(1) * width[edge]
                entered /= w @ h
                middle /= f["depth"]
            wrong_source = (sign * entered <= 0) & requested
            wrong_middle = (sign * middle <= 0) & requested
            miss = abs(q - solved)
            tests[label] = {
                "supported": int(requested.sum()),
                "wrong_launch": int(wrong_source.sum()),
                "wrong_middle": int(wrong_middle.sum()),
                "worst_target_delta": float(miss.max()),
                "flux_failures": int(np.sum(miss > 0.0001 + 1.0e-5 * abs(q))),
                "launch_ratio": np.quantile(
                    (-entered[requested] * f["section"]) / q[requested], [0, 0.5, 1]
                ).tolist(),
            }
            if details:
                series[label] = {"vertices": new, "kind": kind, "cell": cell}
    metric = {k: max(x[k] for x in cells.values()) for k in next(iter(cells.values()))}
    maxratio = max(1.0, metric["max_speed"] / speed(uv))
    report.update(
        contacts=tests,
        peak=metric,
        peak_speed_ratio=maxratio,
        wrong_launch=sum(x["wrong_launch"] for x in tests.values()),
        wrong_middle=sum(x["wrong_middle"] for x in tests.values()),
        flux_failures=sum(x["flux_failures"] for x in tests.values()),
    )
    report["passes_algebra"] = bool(
        not report["wrong_launch"]
        and not report["wrong_middle"]
        and not report["flux_failures"]
        and maxratio <= 1.1
        and metric["normal_jump_change"] < 1.0e-9
        and metric["neighbor_flux_change"] < 1.0e-8
        and metric["max_water_imbalance_change_m3s"] < 1.0e-8
    )
    return report, series


def main():
    identity = freeze("stream")
    source = read("normal")
    grids = read("interfaces")
    result = {"identity": identity, "synthetic": ideal(), "meshes": {}}
    for name in MESHES:
        chart = result["meshes"][name] = {}
        meta = grids["meshes"][name]
        z = model(meta, name)
        uv, q = samples(z, name, source)
        for kind in ("velocity", "transport"):
            r, _ = review(z, meta, uv, q, kind)
            chart[kind] = r
            print(
                name,
                kind,
                r["passes_algebra"],
                r["wrong_launch"],
                r["wrong_middle"],
                r["flux_failures"],
                r["peak_speed_ratio"],
                r["peak"]["max_water_imbalance_change_m3s"],
            )
    save("stream", result)


if __name__ == "__main__":
    main()
