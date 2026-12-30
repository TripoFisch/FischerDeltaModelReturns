"""Spatial representativeness of the local gauge. No area or geometry is inferred."""

from scipy.stats import binned_statistic
from pyproj import Transformer
from scipy.spatial import Delaunay
import numpy as np
from cloud216 import point_groups
from geometry216 import relief, grid, SHAPE
from ncat216 import location
from sources216 import HERE, report, read, digest


def squares(raw):
    # Each projected ten metre square gets one vote per strip before grouping.
    _, _, k, height, classification, _, strip = raw
    keep = classification == 9
    out = {}
    for name in np.unique(strip):
        active = keep & (strip == name)
        if active.sum():
            out[str(name)] = (k[active], height[active])
    return out


def pool():
    plateau = (np.rint(relief()["median"] * 100) == 389).ravel()
    tabs = [squares(item) for item in point_groups()]
    gx, gy = Transformer.from_crs(4326, 32610, always_xy=True).transform(*location())
    out = {}
    for name in sorted(set().union(*(t.keys() for t in tabs))):
        pixels, height = map(np.concatenate, zip(*(t[name] for t in tabs if name in t)))
        keep = plateau[pixels]
        q = binned_statistic(
            pixels[keep],
            height[keep],
            statistic="median",
            bins=np.arange(len(plateau) + 1),
        ).statistic
        i, j = np.nonzero(np.isfinite(q.reshape(SHAPE)))
        xx, yy = grid * (j + 0.5, i + 0.5)
        z = q.reshape(SHAPE)[i, j]
        group = (i // 10) * 30 + j // 10
        rows = []
        for key in np.unique(group):
            k = group == key
            if k.sum() < 3:
                continue
            rows.append(
                [
                    np.median(xx[k]) - gx,
                    np.median(yy[k]) - gy,
                    np.median(z[k]),
                    int(key),
                ]
            )
        out[name] = np.array(rows)
    return out, (grid * (0, 99))[1] - gy


def huber(A, b):
    assert np.linalg.matrix_rank(A) == A.shape[1]
    beta = np.linalg.lstsq(A, b, rcond=None)[0]
    # The loss becomes linear beyond five centimetres.
    for _ in range(80):
        w = np.sqrt(0.05 / np.maximum(0.05, abs(A @ beta - b)))
        beta = np.linalg.lstsq(A * w[:, None], b * w, rcond=None)[0]
    return beta


def describe(delta):
    if not len(delta):
        return {"n": 0}
    return dict(
        n=len(delta),
        median_abs_m=float(np.median(abs(delta))),
        bias_m=float(np.median(delta)),
        p90_abs_m=float(np.percentile(abs(delta), 90)),
    )


def fold(train, test, gauge, divider):
    A = np.c_[np.ones(len(train)), train[:, :2] / 1000]
    B = np.c_[np.ones(len(test)), test[:, :2] / 1000]
    assert np.max(abs(huber(A, np.full(len(train), 7.0)) - [7, 0, 0])) < 1.0e-9
    b = train[:, 2]
    level = np.median(b)
    beta = huber(A, b)
    direct = Delaunay(train[:, :2]).find_simplex(test[:, :2]) >= 0
    seen = np.isin(test[:, 3], train[:, 3])
    near = np.hypot(*train[:, :2].T) <= 200.0
    distance = np.hypot(*train[:, :2].T)
    info = dict(
        train=len(b),
        test=len(test),
        p50_m=float(level),
        station_distance_m=float(min(distance)),
        x_range_m=[min(train[:, 0]), max(train[:, 0])],
        y_range_m=[min(train[:, 1]), max(train[:, 1])],
        near200_m=describe(b[near] - gauge["standard"]),
        coefficients_m_km=beta.tolist(),
        errors={},
        slices={},
    )
    for title, axis in [("columns", train[:, 3] % 30), ("rows", train[:, 3] // 30)]:
        info["slices"][title] = {
            str(int(k)): dict(
                n=int((k == axis).sum()), p50_m=float(np.median(b[k == axis]))
            )
            for k in np.unique(axis)
        }
    surface = B @ beta
    candidates = dict(
        free=surface,
        flat=np.full(len(test), level),
        north=B[:, [0, 2]] @ huber(A[:, [0, 2]], b),
    )
    if train[:, 1].min() < divider < train[:, 1].max():
        halves = [
            np.median(b[train[:, 1] <= divider]),
            np.median(b[train[:, 1] > divider]),
        ]
        candidates["two_reaches"] = np.where(test[:, 1] <= divider, *halves)
    for key, h in gauge.items():
        candidates[key] = np.full(len(test), h)
        candidates["pinned_" + key] = h + B[:, 1:] @ huber(A[:, 1:], b - h)
    for name, est in candidates.items():
        e = est - test[:, 2]
        info["errors"][name] = dict(
            all=describe(e), envelope=describe(e[direct]), same_square=describe(e[seen])
        )
    info["within_012"] = all(abs(beta[0] - h) <= 0.12 for h in gauge.values())
    info["better"] = all(
        info["errors"]["free"]["all"]["median_abs_m"]
        < info["errors"][k]["all"]["median_abs_m"]
        for k in ("flat", "standard", "seasonal")
    )
    return info


def run():
    samples, divider = pool()
    flight = read(HERE / "flight.json")
    assert len(samples) == 2 and set(flight["strips"]) == set(samples)
    result = dict(
        source=digest(HERE / "flight.json"),
        divider_north_of_station_m=divider,
        folds={},
    )
    for label, t in samples.items():
        other = next(k for k in samples if k != label)
        gauge = {
            z: d["surface_m"] for z, d in flight["strips"][label]["clocks"].items()
        }
        result["folds"][label] = fold(t, samples[other], gauge, divider)
    rows = list(result["folds"].values())
    direction = np.prod([r["coefficients_m_km"][1:] for r in rows], axis=0) > 0.0
    result["consistent"] = bool(direction.all())
    result["qualified"] = result["consistent"] and all(
        r["better"] and r["within_012"] and r["near200_m"]["n"] >= 2 for r in rows
    )
    return result


if __name__ == "__main__":
    assert __debug__
    receipt = run()
    print(receipt["qualified"])
    for k, r in receipt["folds"].items():
        print(k, {a: b for a, b in r.items() if a not in ("slices", "errors")})
        print(
            {
                name: round(v["all"]["median_abs_m"], 3)
                for name, v in r["errors"].items()
            }
        )
        print(
            {
                key: [round(r["p50_m"], 3) for r in cells.values()]
                for key, cells in r["slices"].items()
            }
        )
    report(receipt, "waterline")
