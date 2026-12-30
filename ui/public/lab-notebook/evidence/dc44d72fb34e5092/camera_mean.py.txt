"""Compute several camera locations from one conservative quarter-cell projection."""

from functools import lru_cache
import numpy as np
from pyproj.enums import TransformDirection
from rebank_inputs import HERE, read, sha, emit
from pixel_overlaps import grid_weights
from cell_owner import geometry, assess, gate, show
from area_receipt import footprint, projected
from compare import back
from margin import BOX_ALL
from label_bounds import check_vectors, verdict


def fine(g):
    mask = np.isfinite(g["surface"])
    lon = -121.51 + np.arange(mask.shape[1] + 1)[None, :] * 0.0001
    lat = 38.27 - np.arange(mask.shape[0] + 1)[:, None] * 0.0001
    x, y = back.transform(
        *np.broadcast_arrays(lon, lat), direction=TransformDirection.INVERSE
    )
    west, _, _, top = BOX_ALL
    shape = tuple(item * 4 for item in g["use"].shape)
    matrix, _ = grid_weights(x, y, mask, west, top, 7.5, shape)
    return matrix, shape, mask


def integrate(image):
    if (
        image.ndim != 2
        or any(n % 4 for n in image.shape)
        or not np.isfinite(image).all()
    ):
        raise ValueError("Expected complete quarter-pixel cells")
    y, x = image.shape
    expected = image.sum() / 16.0
    result = {}
    frame = np.pad(image, 2)
    if (
        image[:2, :].any()
        or image[-2:, :].any()
        or image[:, :2].any()
        or image[:, -2:].any()
    ):
        raise ValueError("Camera boundary truncation")

    @lru_cache(None)
    def at(i, j):
        view = frame[2 - j : 2 - j + y, 2 + i : 2 + i + x]
        fraction = view.reshape(y // 4, 4, x // 4, 4).mean(axis=(1, 3))
        assert abs(fraction.sum() - expected) < 0.0001
        return fraction

    for name, size in [("cardinal", 2), ("quarter", 1)]:
        result[name] = 0.5 * at(0, 0) + 0.125 * sum(
            at(i, j) for i, j in [(-size, 0), (size, 0), (0, -size), (0, size)]
        )
    points = [(-2, 0.25), (0, 0.5), (2, 0.25)]
    result["independent"] = sum(
        wx * wy * at(i, j) for i, wx in points for j, wy in points
    )
    result["reference"] = at(0, 0)
    for v in result.values():
        assert abs(v.sum() - expected) < 0.0001
    return result


def tests():
    from shapely.geometry import Polygon, box

    x = np.array([[3.5, 6.25], [2.25, 4.75]])
    y = np.array([[4.5, 3.25], [1.5, 1.75]])
    q = Polygon([(3.5, 4.5), (6.25, 3.25), (4.75, 1.75), (2.25, 1.5)])
    a, _ = grid_weights(x, y, np.ones((1, 1), bool), 0.0, 8.0, 0.25, (32, 32))
    trial = integrate((a @ np.ones(1)).reshape(32, 32))
    for name, value in trial.items():
        for row in range(8):
            for col in range(8):

                def sample(i, j):
                    lo, hi = col + i, 8.0 - row + j
                    return q.intersection(box(lo, hi - 1.0, lo + 1.0, hi)).area

                if name == "reference":
                    z = sample(0, 0)
                elif name == "independent":
                    group = [(-0.5, 0.25), (0, 0.5), (0.5, 0.25)]
                    z = sum(w * v * sample(i, j) for i, w in group for j, v in group)
                else:
                    d = 0.25 if name == "quarter" else 0.5
                    z = 0.5 * sample(0, 0) + 0.125 * sum(
                        sample(i, j) for i, j in [(d, 0), (-d, 0), (0, d), (0, -d)]
                    )
                assert abs(z - value[row, col]) < 1.0e-12
    for arr in (np.ones((16, 8)), np.ones((5, 2))):
        try:
            integrate(arr)
        except ValueError:
            pass
        else:
            raise AssertionError("Truncated support")
    return dict(angles=True, maps=4, individual_values=256, no_wrapping=True)


def expected(g):
    alpha = footprint(g)
    grid, shape, mask = fine(g)
    for step, views, info in projected(g, alpha):
        water = g["surface"][mask] < step["h"]
        little = grid @ water.astype(float)
        assert little.min() >= 0 and little.max() < 1.0 + 1.0e-9
        candidate = integrate(np.clip(little, 0.0, 1.0).reshape(shape))
        changes = {}
        for k, v in candidate.items():
            visible = v[g["use"]]
            diff = abs(float(v.sum()) * 900.0 - info["intersection"]["projected_m2"])
            assert diff < 0.0001 * 900
            changes[k] = dict(
                area_error_m2=diff, omitted_m2=float(v[~g["use"]].sum()) * 900.0
            )
            if k == "reference":
                departure = float(np.abs(visible - views["area"]).max())
                assert departure < 1.0e-9
                changes[k]["max_change"] = departure
                changes[k]["ties"] = int(
                    ((visible > 0.5) != (views["area"] > 0.5)).sum()
                )
            else:
                views[k] = visible
        info["poses"] = changes
        yield step, views, info


def run():
    controls = tests()
    g = geometry()
    rows = list(expected(g))
    data = assess(g, rows)
    previous = read(HERE / "projection.json")
    for rate, h in data["scores"].items():
        for d, s in h.items():
            for key, v in previous["scores"][rate][d].items():
                assert v == s[key]
    gates = {
        m + "_versus_" + k: gate(data, m, k)
        for m in ("cardinal", "quarter", "independent")
        for k in ("center", "symmetric", "single_symmetric", "area")
    }
    data.update(
        controls=controls, projection=sha(HERE / "projection.json"), gates=gates
    )
    pairs = [
        (k, m)
        for k in ("symmetric", "area")
        for m in ("cardinal", "quarter", "independent")
    ]
    sensitivity = check_vectors(g, rows, pairs, ["total"])
    data.update(
        secondary=sensitivity,
        secondary_gates={
            m + "_versus_" + k: verdict(sensitivity, k, m) for k, m in pairs
        },
    )
    return data


if __name__ == "__main__":
    result = run()
    show(result)
    print(result["secondary_gates"]["cardinal_versus_symmetric"])
    emit(result, "combined")
