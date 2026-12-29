"""Three local bank rules and three spatially coupled paths on the same cross sections."""

from __future__ import annotations

import numpy as np
from im_geometry import length, line, mapping
from scipy.ndimage import distance_transform_edt, gaussian_filter1d

from ax_sources import endpoints, frames, normal, station_set, waters, xy

LATERAL = np.arange(-64.0, 65.0, 2.0)
METHODS = (
    "prior",
    "nearest",
    "middle",
    "smoothed",
    "continuity",
    "center",
    "confidence",
)


def segment(k):
    stations = station_set(k)
    centers = np.array(
        [
            mapping()[key][base]
            for key in stations
            for base in ("registered_m", "closest_m")
        ]
    )
    start = max(0.0, np.floor((centers.min() - 550.0) / 10.0) * 10.0)
    end = min(length(k), line(k).length, np.ceil((centers.max() + 550.0) / 10.0) * 10.0)
    q = np.arange(start, end + 1.0e-8, 10.0)
    base = xy(k, q)
    low, high = endpoints(frames()[k])
    # At least 80 m on each side even before judging any water pixels.
    ok = np.min(np.minimum(base - low, high - base), axis=1) >= 80.0
    idx = np.flatnonzero(ok)
    assert len(idx) > 3 and np.diff(idx).min() == np.diff(idx).max() == 1
    s = q[idx]
    targets = np.min(abs(s[:, None] - centers[None, :]), axis=1) <= 400.0
    return (
        s,
        base[ok],
        normal(k, s),
        targets,
        {
            "original": len(q),
            "clipped": int((~ok).sum()),
            "samples": len(s),
            "evaluated": int(targets.sum()),
            "start": s[0],
            "end": s[-1],
            "anchors": centers,
            "before_first": int(np.sum(s < line(k).chainage[0])),
        },
    )


def chord(wet, x):
    # The nearest run when multiple wet threads occur. Lexicographic
    # ties follow the signed lateral axis and are retained in the tests.
    j = np.flatnonzero(wet)
    if not len(j):
        return 0.0, 0.0
    ii = j[np.argmin(abs(x[j]))]
    a = b = ii
    while a > 0 and wet[a - 1]:
        a -= 1
    while b + 1 < len(x) and wet[b + 1]:
        b += 1
    return x[ii], 0.5 * (x[a] + x[b])


def local(raw, spacing=10.0):
    a, b = np.array([chord(row, LATERAL) for row in raw]).T
    # Preserve both ends, even when the registered river is dry.
    x = np.arange(len(a)) * spacing
    taper = np.minimum(1.0, np.minimum(x, x[-1] - x) / 100.0)
    blurred = gaussian_filter1d(b, 30.0 / spacing, mode="nearest")
    return {
        "nearest": a * taper,
        "middle": b * taper,
        "smoothed": blurred * taper * raw.any(axis=1),
    }


def optimize(cost):
    n, w = cost.shape
    assert w == len(LATERAL) and n > 1 and np.isfinite(cost).all()
    zero = w // 2
    assert LATERAL[zero] == 0
    d = LATERAL[:, None] - LATERAL[None, :]
    move = np.where(abs(d) <= 6.0, (d / 6.0) ** 2, np.inf)
    prior = (LATERAL / 50.0) ** 2
    # Every jump is finite-state and the end labels are pinned to the
    # original line. The transition bound alone does not guarantee topology.
    old = np.full(w, np.inf)
    old[zero] = cost[0, zero]
    parents = np.zeros((n, w), dtype=int)
    for i in range(1, n):
        trial = old[:, None] + move
        parents[i] = np.argmin(trial, axis=0)
        old = np.min(trial, axis=0) + cost[i] + prior
    assert np.isfinite(old[zero])
    ids = np.full(n, zero)
    for i in range(n - 1, 0, -1):
        ids[i - 1] = parents[i, ids[i]]
    path = LATERAL[ids]
    assert path[0] == path[-1] == 0 and max(abs(np.diff(path))) <= 6.0
    return path


def penalties(d, interior):
    # Distance to water is capped so a large dry patch does not
    # pull the complete river into an unrelated pool.
    cost = (np.minimum(d, 64.0) / 10.0) ** 2
    return cost, cost - 1.2 * np.minimum(interior / 8.0, 1.0)


def fit(base, normals, masks):
    probes = base[:, None, :] + normals[:, None, :] * LATERAL[None, :, None]
    confidence = np.zeros(probes.shape[:2])
    offsets = {"prior": np.zeros(len(base))}
    for sign, mask in masks.items():
        j, i, good = mask.indices(probes)
        assert good.all()
        interior = distance_transform_edt(mask.mask)[j, i] * mask.t.a
        a, b = penalties(mask.distance(probes), interior)
        if sign == 0.0:
            offsets.update(local(interior > 0.0))
            offsets["continuity"] = optimize(a)
            offsets["center"] = optimize(b)
        confidence += (0.5 if sign == 0.0 else 0.25) * b
    offsets["confidence"] = optimize(confidence)
    assert tuple(offsets) == METHODS
    return offsets


def paths(k):
    s, base, normals, chosen, meta = segment(k)
    masks = waters(frames()[k], 2020)
    corrections = fit(base, normals, masks)
    return {
        "labels": s,
        "origin": base,
        "normal": normals,
        "use": chosen,
        "corrections": corrections,
        "support": meta,
    }


def points(record, name):
    return (
        np.array(record["origin"])
        + np.array(record["normal"]) * np.array(record["corrections"][name])[:, None]
    )


def smoke():
    n = 101
    mid = np.full(n, 20.0)
    width = np.abs(LATERAL[None, :] - mid[:, None])
    water = width <= 4.0
    assert np.all(local(water)["nearest"][10:-10] == 16.0)
    assert np.all(local(water)["middle"][10:-10] == 20.0)
    a, b = penalties(np.maximum(0.0, width - 4.0), np.maximum(0.0, 6.0 - width))
    center = optimize(b)
    assert np.all(center[10:-10] == 20.0)
    assert (optimize(np.zeros_like(a)) == 0.0).all()
    b[47:54] = 0.0
    interrupted = optimize(b)
    assert np.min(interrupted[47:54]) > 0.0
    rivals = water.copy()
    rivals[:, LATERAL == -20.0] = True
    near = local(rivals)["nearest"]
    assert np.all(near[10:-10] == 16.0)
    assert chord(np.zeros(len(LATERAL), dtype=bool), LATERAL) == (0.0, 0.0)
    return {
        "center_matched": True,
        "invisible_preserves_line": True,
        "interruption_minimum": float(min(interrupted[47:54])),
        "competing_thread_nearest": True,
    }


if __name__ == "__main__":
    print(smoke())
