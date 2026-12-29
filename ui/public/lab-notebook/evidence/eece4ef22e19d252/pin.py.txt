"""Minimal corrections of nodal velocities on the actual estuarine mouths."""

import numpy as np
from fdmr_plugins.fvcom.flux import edge_normals
from fdmr_plugins.fvcom.mesh import boundary_edges

from mouth_grid import MESHES, ROUTES, array, freeze, read, save
from normal import cross_section, model


def contacts(meta):
    return {
        f"{k}_{j}": site
        for k in ROUTES
        for j, site in enumerate(meta["routes"][k]["ends"])
    }


def speed(uv):
    return float(np.max(np.hypot(uv[:, :, 0], uv[:, :, 1])))


def samples(z, name, src):
    ref = src["meshes"][name]["replay"]
    assert ref["success"]
    block = array("current_" + name + "_replay", ref["private"])
    velocity = block["velocity"].astype(float)
    q = block["target"]
    assert np.array_equal(q, z.q[:97:4])
    return velocity, q


def flux_basis(z, ring, pinned):
    outline = boundary_edges(z.tri)
    fixed = np.unique(np.vstack((z.join[:-6], z.sea)))
    added = z.join[-6:]
    if ring is None:
        subset = added
        nodes = np.unique(added)
    else:
        affected = np.unique(added)
        for _ in range(ring):
            affected = np.unique(outline[np.isin(outline, affected).any(1)])
        nodes = np.setdiff1d(affected, fixed) if pinned else affected
        subset = outline[np.isin(outline, nodes).any(1)]
    normal = edge_normals(z, added.tolist())[:, 2:]
    normal /= np.linalg.norm(normal, axis=1)[:, None]
    adjacent = edge_normals(z, subset.tolist())[:, 2:]
    adjacent /= np.linalg.norm(adjacent, axis=1)[:, None]
    loc = {int(k): i for i, k in enumerate(nodes)}
    matrix = np.zeros((6 + len(subset), len(nodes), 2))
    for i, ((a, b), v) in enumerate(zip(added, normal, strict=True)):
        if a in loc:
            matrix[i, loc[a]] = v
        if b in loc:
            matrix[i, loc[b]] = -v
    for i, ((a, b), v) in enumerate(zip(subset, adjacent, strict=True), 6):
        if a in loc:
            matrix[i, loc[a]] = v
        if b in loc:
            matrix[i, loc[b]] = v
    pin = matrix.reshape((len(matrix), 2 * len(nodes)))
    # The projection is linear and independent of the forcing.
    R = np.linalg.pinv(pin, rcond=1.0e-11)[:, :6]
    mapping = R.reshape((len(nodes), 2, 6))
    residual = float(abs(pin @ R - np.eye(len(matrix), 6)).max())
    return nodes, normal, mapping, residual


def project(z, uv, basis):
    nodes, normal, proj, _ = basis
    a, b = z.join[-6:].T
    relative = uv[:, b] - uv[:, a]
    d = np.einsum("tij,ij->ti", relative, normal)
    new = uv.copy()
    new[:, nodes] += np.einsum("ioj,tj->tio", proj, d)
    return new


def edges_all(z):
    side = np.sort(
        np.vstack((z.tri[:, [0, 1]], z.tri[:, [1, 2]], z.tri[:, [2, 0]])), axis=1
    )
    edges, labels, count = np.unique(
        side, return_inverse=True, return_counts=True, axis=0
    )
    assert np.all((count == 1) | (count == 2))
    return edges, labels.reshape((3, -1)).T, count == 1


def flux_change(z, edges, delta):
    a, b = edges.T
    vector = np.column_stack((z.y[b] - z.y[a], z.x[a] - z.x[b]))
    product = np.einsum("ijk,jk->ij", 0.5 * (delta[:, a] + delta[:, b]), vector)
    return product * 0.5 * (z.depth[a] + z.depth[b])


def compare(z, meta, uv, trial, target, vertices):
    just = trial - uv
    external, slots, boundary = edges_all(z)
    touched = np.flatnonzero(np.isin(external, vertices).any(1))
    ds = flux_change(z, external[touched], just)
    allowed = 0.0001 + 0.00001 * abs(flux_change(z, external[touched], uv))
    old_faces = boundary[touched]
    den = np.max(abs(ds[:, old_faces]), initial=0.0)
    bad = int(np.sum(abs(ds[:, old_faces]) > allowed[:, old_faces]))
    internal = float(np.max(abs(ds[:, ~old_faces]), initial=0.0))
    # Triangle integrated residual of the *change*, outwards from each face.
    tagged = np.where(np.isin(slots, touched).any(1))[0]
    tri = z.tri[tagged]
    net = np.zeros((len(uv), len(tri)))
    for j in range(3):
        net += flux_change(z, tri[:, [j, (j + 1) % 3]], just)
    budget = {}
    for label, site in contacts(meta).items():
        q = target[:, site["index"]]
        summary = cross_section(z, site, trial, q)
        budget[label] = summary
    ok = max(row["worst_reverse_length_fraction"] for row in budget.values()) < 0.05
    signs = sum(row["wrong_launch_sign"] for row in budget.values())
    speed_ratio = speed(trial) / speed(uv)
    added = np.max(np.linalg.norm(just[:, vertices], axis=2))
    return {
        "worst_boundary_delta": float(den),
        "boundary_misses": bad,
        "interior_changed_max": internal,
        "affected_triangles": len(tagged),
        "max_added_imbalance_m3s": float(abs(net).max()),
        "max_added_velocity": float(added),
        "maximum_speed_ratio": speed_ratio,
        "wrong_direction": signs,
        "passes": bool(ok and not signs and not bad and speed_ratio <= 1.1),
        "contacts": budget,
    }


def test(z, meta, uv, q, label):
    pinned = label.startswith("pinned")
    rings = None if label == "unconstrained" else int(label[-1])
    basis = flux_basis(z, rings, pinned)
    candidate = project(z, uv, basis)
    report = {"nodes": basis[0].tolist(), "residual": basis[3]}
    for variant, u in (
        ("exact", candidate),
        ("single", candidate.astype(np.float32).astype(float)),
    ):
        result = compare(z, meta, uv, u, q, basis[0])
        if variant == "exact":
            result.pop("contacts")
        report[variant] = result
    report["qualifies"] = bool(
        report["residual"] < 1.0e-9
        and all(report[tag]["passes"] for tag in ("exact", "single"))
    )
    return report


def main():
    key = freeze("pin")
    source = read("normal")
    layouts = read("interfaces")
    labels = ["unconstrained"] + [
        f"{p}{i}" for p in ("pinned", "free") for i in range(4)
    ]
    checks = {}
    for name in MESHES:
        meta = layouts["meshes"][name]
        z = model(meta, name)
        uv, q = samples(z, name, source)
        checks[name] = {}
        for label in labels:
            r = test(z, meta, uv, q, label)
            checks[name][label] = r
            t = r["single"]
            print(
                name,
                label,
                r["qualifies"],
                f"pin={r['residual']:.2g}",
                t["wrong_direction"],
                t["boundary_misses"],
                round(t["max_added_imbalance_m3s"], 2),
                flush=True,
            )
    eligible = [
        k for k in labels[1:] if all(row[k]["qualifies"] for row in checks.values())
    ]
    save(
        "pin",
        {
            "identity": key,
            "meshes": checks,
            "eligible": eligible,
            "selected": eligible[0] if eligible else None,
        },
    )


if __name__ == "__main__":
    main()
