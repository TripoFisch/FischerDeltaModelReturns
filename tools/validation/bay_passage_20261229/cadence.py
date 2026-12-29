"""Reconstruct a quarter-hour crossing response at unchanged mean depth."""

from unittest.mock import patch

import numpy as np
from fdmr_plugins.fvcom.flux import edge_normals

import normal
from interface_entry import OPTIONS, count, directions
from mouth_grid import MESHES, array, freeze, read, save
from pin import contacts


def sample_direct(z, meta, q):
    times = z.t[: len(q)]

    def feed(g, layout, mode):
        assert g is z and layout is meta and mode == "extra"
        return times, q, g.cc, g.join

    with patch.object(normal, "vectorized", feed):
        result, arrays = normal.exercise(z, meta, "extra")
    if not result["success"]:
        raise ValueError(result["error"])
    return arrays["velocity"]


def select(z, meta):
    required = list(z.join.ravel())
    for p in contacts(meta).values():
        required.extend(z.tri[p["mesh"]["cell"]])
    nodes = np.unique(required)
    labels = np.full(len(z.x), -1)
    labels[nodes] = np.arange(len(nodes))
    return nodes, labels


def response(coeff, table):
    n, f, d = table.shape
    assert d == 2 and coeff.shape[1] == n
    return (coeff @ table.reshape(n, -1)).reshape(len(coeff), f, d)


def direct_peak(basis, q, direct):
    errors = []
    for j in range(0, len(q), 8):
        v = response(q[j : j + 8], basis)
        errors.append(float(abs(v - direct[j : j + 8]).max()))
    return max(errors)


def flux(z, idx, u, target):
    edges = edge_normals(z, z.join.tolist())
    a, b = z.join.T
    area = 0.5 * (z.depth[a] + z.depth[b])
    v = 0.5 * (u[:, idx[a]] + u[:, idx[b]])
    q = -np.sum(v * edges[None, :, 2:], axis=2) * area[None, :]
    columns = np.eye(len(z.cc))[z.owner]
    achieved = q @ columns
    miss = achieved - target
    bound = 0.0001 + 0.00001 * abs(target)
    return {
        "failures": int((abs(miss) > bound).sum()),
        "worst_m3s": float(abs(miss).max()),
        "rms_m3s": float(np.sqrt(np.mean(miss**2))),
        "new_worst_m3s": float(abs(miss[:, -6:]).max()),
        "new_rms_m3s": float(np.sqrt(np.mean(miss[:, -6:] ** 2))),
    }


def evaluate(z, u, idx, q, meta, thresholds):
    stats = {"flux": flux(z, idx, u, q)}
    for label in OPTIONS:
        result = directions(z, meta, u, q, "mesh", label, idx)
        stats[label] = count(result, thresholds)
    return stats


def staggered(z, meta, basis, fields, targets):
    nodes, idx = select(z, meta)
    rows = np.flatnonzero((z.t < z.t[600]) & ((z.t - z.t[0]) % 3600 != 0))
    assert np.array_equal(rows.reshape(150, 3) % 4, np.tile([1, 2, 3], (150, 1)))
    left = rows // 4
    vals = fields[:, nodes].astype(float)
    share = (rows % 4) / 4
    averaged = (
        vals[left] * (1 - share)[:, None, None] + vals[left + 1] * share[:, None, None]
    )
    mean = targets[left] * (1 - share)[:, None] + targets[left + 1] * share[:, None]
    q = z.q[rows]
    direct = response(q, basis[:, nodes])
    latest = direct.astype(np.float32).astype(float)
    strong = {
        label: float(abs(targets[:25, p["index"]]).max() * 0.1)
        for label, p in contacts(meta).items()
    }
    stats = {
        "n": len(rows),
        "stored_nodes": len(nodes),
        "first_last": rows[[0, -1]].tolist(),
    }
    for code, vector in (("linear", averaged), ("basis", direct), ("rounded", latest)):
        stats[code] = evaluate(z, vector, idx, q, meta, strong)
    events = {}
    for label, p in contacts(meta).items():
        i = p["index"]
        difference = q[:, i] - mean[:, i]
        wrong = q[:, i] * mean[:, i] < 0
        events[label] = {
            "rmse": float(np.sqrt(np.mean(difference**2))),
            "worst": float(abs(difference).max()),
            "wrong": int(wrong.sum()),
            "strong_wrong": int((wrong & (abs(q[:, i]) > strong[label])).sum()),
            "threshold": strong[label],
            "rows_wrong": rows[wrong].tolist(),
        }
    stats["flow"] = events
    return stats


def main():
    key = freeze("cadence")
    dev = read("normal")
    hold = read("transfer")
    inventory = read("interfaces")
    prior = read("entry")
    result = {"identity": key, "previous": prior["selection"], "meshes": {}}
    for name in MESHES:
        meta = inventory["meshes"][name]
        z = normal.model(meta, name)
        first = array(
            "current_" + name + "_replay", dev["meshes"][name]["replay"]["private"]
        )
        armed = array("later_" + name, hold["meshes"][name]["private"])
        fields = np.vstack((first["velocity"], armed["velocity"]))
        targets = np.vstack((first["target"], armed["target"]))
        assert np.array_equal(targets, z.q[::4])
        del first, armed
        impulse = np.eye(len(z.cc)) * 256.0
        basis = sample_direct(z, meta, impulse).astype(float) / 256.0
        picks = np.r_[1:4, 301:304, 597:600]
        q = z.q[picks]
        actual = sample_direct(z, meta, q)
        hourly = direct_peak(basis, targets, fields)
        spot = direct_peak(basis, q, actual)
        stats = staggered(z, meta, basis, fields, targets)
        stats.update(
            solves=len(basis),
            bytes=basis.nbytes,
            peak_hourly_ms=hourly,
            peak_direct_ms=spot,
            verification_rows=picks.tolist(),
            passes_linearity=max(hourly, spot) < 1.0e-5,
        )
        result["meshes"][name] = stats
        print(name, stats["passes_linearity"], hourly, spot, flush=True)
        for label in ("linear", "basis", "rounded"):
            item = stats[label]
            print(
                label,
                item["flux"],
                [item[k]["totals"]["wrong_corrected"] for k in OPTIONS],
                flush=True,
            )
        del z, fields, targets, basis
    save("cadence", result)


if __name__ == "__main__":
    main()
