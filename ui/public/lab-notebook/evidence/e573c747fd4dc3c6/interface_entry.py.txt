"""Separate a contact's hydraulic location from the first parcel displacement."""

import numpy as np

from depth import EDGES, coeff, geometry, terms
from mouth_grid import MESHES, array, freeze, read, save
from normal import model
from pin import contacts

OPTIONS = ("axis", "near", "limited")
KINDS = ("mesh", "stored", "rounded")


def place(xy, h, contact, q, kind, label):
    face = contact["mesh" if kind == "mesh" else "stored"]
    width = face["width"]
    depth = face["depth"]
    direction = np.array(face["normal"])
    distance = face["setback"]
    nominal = np.array(contact["point"])
    exact = nominal + distance * direction
    speed = abs(q) / (width * depth)
    candidates = {
        "axis": np.full(len(q), distance),
        "near": np.full(len(q), 0.01 * distance),
        "limited": np.clip(speed * 7.5, 0.001, distance),
    }
    point = exact - candidates[label][:, None] * direction
    if kind == "rounded":
        point = np.round(point, 1)
    matrix = np.vstack((xy.T, np.ones(3)))
    weights = np.column_stack((point, np.ones(len(q)))) @ np.linalg.inv(matrix).T
    return point, weights, (exact - point) @ direction


def corrected(triangle, h, velocity, edge, weights):
    normals, _, grad = geometry(triangle)
    n = normals[edge]
    origin = np.einsum("ti,tij->tj", weights, velocity)
    profile = coeff(n, h, velocity, edge, "transport")
    factor = terms(triangle, grad, n, edge, weights)
    current = origin + np.einsum("tk,ktj->tj", profile, factor) / (weights @ h)[:, None]
    return origin @ n, current @ n


def directions(z, meta, u, q, kind, order, selection=None):
    probes = contacts(meta)
    xy = np.column_stack((z.x, z.y))
    depth = z.depth
    if kind != "mesh":
        xy = np.round(xy, 1)
        depth = np.round(depth, 2)
    table = {}
    for key, site in probes.items():
        f = site["mesh" if kind == "mesh" else "stored"]
        branch = site["index"]
        target = q[:, branch]
        active = abs(target) > 1.0e-6
        tri = z.tri[f["cell"]]
        (edge,) = np.flatnonzero(np.isin(tri[EDGES], f["nodes"]).all(1))
        field = u[:, tri if selection is None else selection[tri]].astype(float)
        contour = xy[tri]
        h = depth[tri]
        point, w, d = place(contour, h, site, target, kind, order)
        owner = np.argmin(
            np.linalg.norm(point[:, None, :] - z.cc[None, :, :], axis=2), axis=1
        )
        inside = (np.min(w, axis=1) > 1.0e-10) & (d > 1.0e-8)
        valid = (owner == branch) & inside & active
        original, recomputed = corrected(contour, h, field, edge, w)
        assert np.all(np.isfinite(recomputed))
        table[key] = {
            "candidate": recomputed,
            "before": original,
            "active": active,
            "valid": valid,
            "outside": ~inside,
            "wrong_owner": owner != branch,
            "distance": d,
            "target": target,
            "point": point,
        }
    return table


def count(table, strong=None):
    totals = {}
    bysite = {}
    for key, r in table.items():
        valid = r["valid"]
        baseline = (r["before"] * r["target"] >= 0.0) & valid
        wrong = (r["candidate"] * r["target"] >= 0.0) & valid
        stats = {
            "total": int(r["active"].sum()),
            "usable": int(valid.sum()),
            "outside": int(r["outside"].sum()),
            "owner": int(r["wrong_owner"].sum()),
            "wrong_before": int(baseline.sum()),
            "wrong_corrected": int(wrong.sum()),
        }
        if strong is not None:
            large = (abs(r["target"]) > strong[key]) & valid
            stats.update(
                strong=int(large.sum()), strong_wrong=int((large & wrong).sum())
            )
        for m, v in stats.items():
            totals[m] = totals.get(m, 0) + v
        bysite[key] = {
            **stats,
            "offset_range_m": np.quantile(r["distance"], [0.0, 0.5, 1.0]).tolist(),
        }
    return {"totals": totals, "by_site": bysite}


def main():
    key = freeze("entry")
    opened = read("normal")
    extra = read("transfer")
    inventory = read("interfaces")
    study = {"identity": key, "meshes": {}}
    for name in MESHES:
        meta = inventory["meshes"][name]
        z = model(meta, name)
        targets = array(
            "current_" + name + "_replay", opened["meshes"][name]["replay"]["private"]
        )
        rest = array("later_" + name, extra["meshes"][name]["private"])
        q = np.vstack((targets["target"], rest["target"]))
        u = np.concatenate((targets["velocity"], rest["velocity"]))
        assert np.array_equal(q, z.q[::4])
        per = study["meshes"][name] = {}
        for kind in KINDS:
            results = per[kind] = {}
            for option in OPTIONS:
                data = directions(z, meta, u, q, kind, option)
                record = results[option] = count(data)
                focus = data["464_0"]
                record["hour37"] = {
                    k: np.array(v[37]).tolist() for k, v in focus.items()
                }
                print(
                    name,
                    kind,
                    option,
                    record["totals"]["outside"],
                    record["totals"]["owner"],
                    record["totals"]["wrong_corrected"],
                )
    allowed = [
        k
        for k in ("limited", "near")
        if all(
            row[fmt][k]["totals"]["usable"] == 906
            and not row[fmt][k]["totals"]["wrong_corrected"]
            for row in study["meshes"].values()
            for fmt in ("mesh", "stored")
        )
    ]
    study["eligible"] = allowed
    study["selection"] = allowed[0] if allowed else None
    save("entry", study)


if __name__ == "__main__":
    main()
