"""Retrospective optical diagnostics, never modifying modelled water."""

import hashlib
import json
from datetime import datetime
from pathlib import Path

import numpy as np
import shapely as sh
from order import geometry, satellite
from season import BASE, BAY, DATES


def load_evidence():
    xy, ij, bed, _, _, meta, origin, scale = geometry()
    area = meta["dx"] ** 2
    owner, z, _ = satellite(xy, ij, origin, scale, meta["dx"])
    fixed = sh.covers(sh.from_wkb((BASE / (BAY + ".wkb")).read_bytes()), sh.points(xy))
    filename = BASE / "stage" / "volumes.json"
    original = json.loads(
        (
            Path(__file__).resolve().with_name("plan.json").parents[1]
            / "mccormack_measured_stage_20261230"
            / "score.json"
        ).read_bytes()
    )
    assert (
        hashlib.sha256(filename.read_bytes()).hexdigest()
        == original["sha256"]["volumes.json"]
    )
    direct = json.loads(filename.read_bytes())
    t, _, values = zip(*direct["rows"], strict=True)
    indices = [direct["cells"].index(int(x + direct["nx"] * y)) for x, y in ij]
    sample = datetime.fromisoformat(DATES["2025-02"]["time"]).timestamp()
    v = np.array([np.interp(sample, t, col) for col in np.array(values)[:, indices].T])
    assert abs(v.sum() - original["offset_s"]["0"]["volume"]) < 1e-4
    return xy, bed, area, owner, z, fixed, v


def codes(owner, z):
    n = np.bincount(owner)

    def count(m):
        return np.stack([np.bincount(owner, weights=col) for col in m.T])

    support = count(np.isin(z, [4, 5, 6]))
    good = 2 * support > n[None, :]
    majority = np.zeros(good.shape, dtype=int)
    for k in [4, 5, 6]:
        majority[good & (2 * count(z == k) > support)] = k
    return good, majority


def category(use, c, other, year):
    n = use[other].sum(axis=0)
    valid = n >= (3 if year else 4)
    labels = ["vegetation", "bare", "water"]
    groups = {
        label: valid & ((c[other] == k).sum(axis=0) >= n - (0 if year else 1))
        for label, k in zip(labels, [4, 5, 6], strict=True)
    }
    groups["mixed"] = valid & ~np.any(list(groups.values()), axis=0)
    groups["unsupported"] = ~valid
    assert np.all(np.sum(list(groups.values()), axis=0) == 1)
    return groups


def evaluate(good, c, scope, year, fixed, v, area, detail):
    use = good[0] & scope
    target = c[0] == 6
    other = np.arange(4, 8) if year else np.arange(1, 8)
    groups = category(good, c, other, year)

    def score(pred):
        fp = use & pred & ~target
        fn = use & ~pred & target
        return {
            "fp": int(fp.sum()),
            "fn": int(fn.sum()),
            "misses": int(fp.sum() + fn.sum()),
            "fp_volume_m3": float(v[fp].sum()),
        }

    rows = {}
    for group, mask in groups.items():
        fp = use & mask & ~target & (v > 0)
        row = {
            "support": int((use & mask).sum()),
            "fp": int(fp.sum()),
            "fp_volume_m3": float(v[fp].sum()),
        }
        if detail:
            row.update(
                visible_vegetation=int((fp & (c[0] == 4)).sum()),
                visible_bare=int((fp & (c[0] == 5)).sum()),
                depth_m_10_50_90=np.quantile(v[fp] / area, [0.1, 0.5, 0.9]).tolist()
                if fp.any()
                else [],
            )
        rows[group] = row
    return {
        "groups": rows,
        "native": score(v > 0),
        "fixed": score(fixed),
        "cm": score(v > 0.01 * area),
        "cover": score((v > 0) & ~groups["vegetation"]),
    }


def run():
    xy, _, area, owner, z, fixed, v = load_evidence()
    west = xy[:, 0] < np.median(xy[:, 0])
    allcells = np.ones(len(v), dtype=bool)
    out = {}
    for year in [False, True]:
        rows = []
        for j in range(z.shape[2]):
            good, c = codes(owner, z[:, :, j])
            data = {"all": evaluate(good, c, allcells, year, fixed, v, area, True)}
            if j == 4:
                for key, mask in [("west", west), ("east", ~west)]:
                    data[key] = evaluate(good, c, mask, year, fixed, v, area, True)
            rows.append(data)
        out["2026" if year else "seven"] = rows
    return out


if __name__ == "__main__":
    print(json.dumps(run(), indent=1, allow_nan=False))
