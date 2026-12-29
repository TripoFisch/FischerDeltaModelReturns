"""Preserve topology independently from photographic proximity."""

from __future__ import annotations

import numpy as np

from ax_line import METHODS, paths, points, smoke
from ax_sources import frames, save


def cross(a, b):
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


def touches(a):
    # Include non-adjacent touches and collinear overlaps as extra
    # intersections. Work in meters relative to segment endpoints.
    i, j = np.triu_indices(len(a) - 1, k=2)
    x, y, u, v = a[i], a[i + 1], a[j], a[j + 1]
    low = np.maximum(np.minimum(x, y), np.minimum(u, v))
    high = np.minimum(np.maximum(x, y), np.maximum(u, v))
    boxes = np.all(low <= high + 1.0e-9, axis=1)
    ab = cross(y - x, u - x) * cross(y - x, v - x) <= 1.0e-12
    cd = cross(v - u, x - u) * cross(v - u, y - u) <= 1.0e-12
    return [
        (int(p), int(q))
        for p, q in zip(i[boxes & ab & cd], j[boxes & ab & cd], strict=True)
    ]


def shifted(record, name):
    raw = np.array(record["origin"])
    x = points(record, name)
    steps = np.diff(x, axis=0)
    ds = np.linalg.norm(steps, axis=1)
    direction = np.diff(raw, axis=0)
    stretch = np.linalg.norm(direction, axis=1)
    zero = np.sum(ds <= 1.0e-6)
    backward = np.flatnonzero((steps * direction).sum(axis=1) < 0.0).tolist()
    turn = (
        np.abs(
            np.arctan2(
                cross(steps[:-1], steps[1:]), (steps[1:] * steps[:-1]).sum(axis=1)
            )
        )
        * 180.0
        / np.pi
    )
    idx = np.flatnonzero(stretch > 1.0e-6)
    ratio = ds[idx] / stretch[idx]
    relative = float(sum(ds) / sum(stretch) - 1.0)
    original = set(touches(raw))
    changes = touches(x)
    extra = [v for v in changes if v not in original]
    ends = np.linalg.norm((x - raw)[[0, -1]], axis=1)
    shift = np.linalg.norm(x - raw, axis=1)
    accepted = bool(
        not zero
        and not backward
        and not extra
        and not max(ends)
        and abs(relative) < 0.10
    )
    return {
        "length_m": ds.sum(),
        "change": relative,
        "arc_min": min(ratio),
        "arc_max": max(ratio),
        "crossings": changes,
        "added": extra,
        "backward": backward,
        "zero": zero,
        "max_turn_deg": max(turn),
        "turn_over_75": np.sum(turn > 75),
        "endpoints": ends,
        "largest_displacement_m": max(shift),
        "average_displacement_m": np.mean(shift),
        "accepted": accepted,
    }


def checks():
    assert len(touches(np.array([[0.0, 0.0], [1.0, 1.0], [0.0, 1.0], [1.0, 0.0]]))) == 1
    assert not touches(np.array([[0.0, 0.0], [1.0, 1.0], [2.0, 1.0], [3.0, 1.0]]))
    assert touches(np.array([[0.0, 0.0], [1.0, 0.0], [0.5, 0.0], [2.0, 0.0]])) == [
        (0, 2)
    ]
    assert touches(np.array([[0.0, 0.0], [1.0, 1.0], [2.0, 1.0], [1.0, 1.0]])) == [
        (0, 2)
    ]
    return {
        "tested_crossing": True,
        "tested_collinear": True,
        "tested_touch": True,
        **smoke(),
    }


def run():
    save("synthetic", checks())
    tracks = {k: paths(k) for k in frames()}
    save("paths", tracks)
    report = {}
    for k, t in tracks.items():
        report[k] = {name: shifted(t, name) for name in METHODS}
    save("topology", report)


if __name__ == "__main__":
    from ax_lock import check

    check()
    run()
