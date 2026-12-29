"""Refine only the edge with two points without moving its original vertices."""

import itertools

import numpy as np

from mouth_grid import MESHES, freeze, read, save
from normal import model
from pin import contacts, samples, speed


def integrate(depth, s):
    dh = np.diff(depth)
    dx = np.diff(s)
    coeff = (depth[:-1] + depth[1:]) * dx * 0.25
    mean = np.r_[coeff, 0.0] + np.r_[0.0, coeff]
    direct = mean + np.r_[0.0, dh * dx / 12] - np.r_[dh * dx / 12, 0.0]
    return np.vstack((mean, direct))


def shape(p):
    ds = np.linalg.norm(p - np.roll(p, 1, 0), axis=1)
    a, b, c = ds, np.roll(ds, 1), np.roll(ds, 2)
    return float(
        np.degrees(
            np.arccos(np.clip((a * a + b * b - c * c) / (2 * a * b), -1, 1))
        ).min()
    )


def wrong(values, s):
    out = np.zeros(len(values))
    for j, dx in enumerate(np.diff(s)):
        a, b = np.sort(values[:, j : j + 2], axis=1).T
        share = np.divide(-a, b - a, out=np.zeros_like(a), where=b != a)
        share = np.where(b < 0.0, 1.0, np.clip(share, 0.0, 1.0))
        out += dx * share
    return out


def trial(z, site, u, target, eps, kind):
    xy = np.column_stack((z.x, z.y))
    f = site["mesh"]
    a, b = f["nodes"]
    c = f["opposite"]
    positions = np.array([0.0, eps, 1.0 - eps, 1.0])
    line = xy[a] + positions[:, None] * (xy[b] - xy[a])
    mid = 0.5 * (line[1:] + line[:-1])
    contacts = np.argmin(
        np.linalg.norm(mid[:, None, :] - z.cc[None, :, :], axis=2), axis=1
    )
    angles = [shape(np.vstack((p, r, xy[c]))) for p, r in itertools.pairwise(line)]
    depth = z.depth[a] + positions * (z.depth[b] - z.depth[a])
    q = target[:, site["index"]]
    n = np.asarray(f["normal"])
    weight = integrate(depth, positions)
    rank = np.linalg.matrix_rank(weight[:, 1:3])
    tag = {
        "support": True,
        "angles_deg": angles,
        "smallest_face_m": eps * f["width"],
        "owner_ok": bool(np.all(contacts == site["index"])),
        "rank": int(rank),
    }
    proposal = np.zeros((len(q), 4))
    proposal[:, [0, 3]] = u[:, [a, b]] @ n
    center = 0.5 * (proposal[:, 0] + proposal[:, 3])
    target_mean = f["depth"] * center
    if kind == "uniform":
        proposal[:, 1:3] = center[:, None]
    else:
        if rank != 2:
            return {**tag, "support": False}
        rhs = target_mean[:, None] - proposal @ weight.T
        proposal[:, 1:3] = np.linalg.solve(weight[:, 1:3], rhs.T).T
    # Insert the two points with normal change only.
    blended = (
        u[:, a, None, :] * (1 - positions[None, :, None])
        + u[:, b, None, :] * positions[None, :, None]
    )
    child = blended + (proposal - (blended @ n))[:, :, None] * n
    child = child.astype(np.float32).astype(float)
    v = child @ n
    width = f["width"]
    solve = -width * (v @ weight.T)
    residual = abs(solve - q[:, None])
    # Position on the subdivided face along the ray through the fixed third vertex.
    tri = z.tri[f["cell"]]
    w = dict(zip(tri, f["weights"], strict=True))
    pos = w[b] / (w[a] + w[b])
    m = np.clip(np.searchsorted(positions, pos) - 1, 0, 2)
    scale = (pos - positions[m]) / (positions[m + 1] - positions[m])
    launch = w[c] * (u[:, c] @ n) + (1.0 - w[c]) * (
        (1 - scale) * v[:, m] + scale * v[:, m + 1]
    )
    sign = -np.sign(q)
    opposing = wrong(v * sign[:, None], positions)
    ratio = speed(child) / speed(u)
    tag.update(
        max_speed_ratio=float(ratio),
        worst_opposing=float(max(opposing)),
        launch_errors=int(np.sum(sign * launch <= 0)),
        worst_mean_error=float(residual[:, 0].max()),
        worst_integral_error=float(residual[:, 1].max()),
        fails=int(np.sum((residual > 0.0001 + 1.0e-5 * abs(q[:, None])).any(1))),
    )
    tag["passes"] = bool(
        tag["owner_ok"]
        and not tag["launch_errors"]
        and not tag["fails"]
        and tag["worst_opposing"] <= 0.05
        and ratio <= 1.1
    )
    return tag


def main():
    key = freeze("split")
    source = read("normal")
    inventory = read("interfaces")
    report = {"identity": key, "meshes": {}}
    for name in MESHES:
        meta = inventory["meshes"][name]
        z = model(meta, name)
        u, q = samples(z, name, source)
        results = report["meshes"][name] = {}
        for eps in (0.02, 0.01, 0.05):
            for kind in ("uniform", "solve"):
                d = results[f"{kind}_{eps}"] = {}
                for k, s in contacts(meta).items():
                    d[k] = trial(z, s, u, q, eps, kind)
                print(
                    name,
                    eps,
                    kind,
                    sum(x.get("passes", False) for x in d.values()),
                    sum(x.get("fails", 0) for x in d.values()),
                    sum(x.get("launch_errors", 0) for x in d.values()),
                    max(x.get("worst_opposing", 0.0) for x in d.values()),
                    min(min(x["angles_deg"]) for x in d.values()),
                )
    save("split", report)


if __name__ == "__main__":
    main()
