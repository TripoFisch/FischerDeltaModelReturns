"""Fractional shoreline from full and partial cells on each earlier date."""

import sys
from pathlib import Path

import numpy as np
import rasterio

# Import the existing frozen comparison code, even in a fresh process.
assert (Path(sys.argv[1]) / "catalog.json").is_file()
sys.path[:0] = [
    str(Path(__file__).resolve().parents[1] / v)
    for v in ("delta_flood_front_20261230", "new_hope_outlet_20261230")
]

from forward import fit
from frame import IDS, block, denominator, imagery, index, inside, scale, tile, z
from trial import HERE, digest, geometry, inputs, loss_rates, read, write


def fractions(day, info, labels):
    row = info["photos"][day]
    path = imagery.root / (row["item"] + ".tif")
    assert digest(path) == row["sha256"]
    with rasterio.open(path) as src:
        lon, lat, qa = imagery.read_pixels(src)
    x = np.floor((lon - block.lon0) * scale / block.dx).astype(int)
    y = np.floor((lat - block.lat0) * imagery.KY / block.dx).astype(int)
    take = (x >= 0) & (x < block.nx) & (y >= 0) & (y < block.ny)
    ids = x[take] + y[take] * block.nx
    flags = qa[take]

    def count(weights):
        return np.bincount(ids, weights=weights, minlength=len(block.bed))[IDS].astype(
            int
        )

    total = count(None)
    clear = (flags & 59) == 0
    good = count(clear)
    wet = count(clear & ((flags & 128) != 0))
    out = np.where(2 * good >= total, wet / np.maximum(1, good), -1.0)
    assert np.array_equal(labels[0], np.where(out < 0, -1, out > 0.5))
    assert np.array_equal(labels[1], np.where(out < 0, -1, out >= 0.9))
    return out, good == total


class Terrain:
    """The area-matching inversion uses equal cell footprints. Hydraulic volume
    continues to use actual sample areas, exactly as in the original hindcast.
    """

    def __init__(self):
        self.ground = z[inside]
        self.ix = np.searchsorted(IDS, index[inside])
        assert np.array_equal(IDS[self.ix], index[inside])
        self.order = np.argsort(self.ground, kind="stable")

    def observed(self, h):
        return (
            np.bincount(self.ix, weights=(self.ground < h), minlength=len(IDS))
            / denominator
        )

    def matching(self, obs, cells):
        count = float(obs[cells].sum())
        assert np.all(obs[cells] >= 0)
        ix = self.order[cells[self.ix[self.order]]]
        heights = self.ground[ix]
        area = np.cumsum(1.0 / denominator[self.ix[ix]])
        assert len(area) > 0 and 0.0 < count < area[-1]
        k = np.searchsorted(area, count)
        # Choose whichever side of an elevation tie better matches the target.
        low, high = (
            np.searchsorted(heights, heights[k]),
            np.searchsorted(heights, heights[k], side="right"),
        )
        before = area[low - 1] if low else 0.0
        n = low if count - before <= area[high - 1] - count else high
        assert 0 < n < len(heights)
        h = float((heights[n - 1] + heights[n]) / 2.0)
        assert abs(self.observed(h)[cells].sum() - area[n - 1]) < 1e-6
        return h


def score(pred, truth, mask, b, h):
    x, y = pred[mask], truth[mask]
    assert np.all((0 <= y) & (y <= 1) & (0 <= x) & (x <= 1))
    assert np.array_equal(x > 0.5, b[0][mask] < h)
    assert np.array_equal(x >= 0.9, b[1][mask] < h)
    return {
        "count": len(x),
        "absolute": float(np.abs(x - y).sum()),
        "bias_sum": float((x - y).sum()),
        "majority": int(np.sum((x > 0.5) != (y > 0.5))),
        "core": int(np.sum((x >= 0.9) != (y >= 0.9))),
    }


def prepare():
    info, labels, times = inputs()
    assert info == read(HERE / "fields.json")
    model, beds, _ = geometry()
    data = {
        d: fractions(d, info, labels[d])
        for d in ["1986-03-14", "1986-03-21", "1986-04-06", "1986-04-22", "1986-05-08"]
    }
    return model, beds, labels, times, data


def levels(terrain, beds, labels, data, phase, dates):
    early, issue = dates
    a, b = [data[d][0] for d in dates]
    out = {}
    for i, name in enumerate(["majority", "core"]):
        out[name] = fit(beds[i], labels[early][i], labels[issue][i], phase)
    common = (tile == phase) & (a >= 0) & (b >= 0)
    assert common.sum() == out["majority"][2] == out["core"][2]
    for name, take in [
        ("fraction", common),
        ("complete", common & data[early][1] & data[issue][1]),
    ]:
        out[name] = (
            terrain.matching(a, take),
            terrain.matching(b, take),
            int(take.sum()),
        )
    return out


def run():
    model, beds, labels, times, data = prepare()
    terrain = Terrain()
    reference = read(HERE / "scores.json")
    out = []
    days = sorted(data)
    for early, issue, test in zip(days, days[1:], days[2:]):
        elapsed = (times[issue] - times[early]).total_seconds()
        lead = (times[test] - times[issue]).total_seconds()
        for phase in (0, 1):
            cases = levels(terrain, beds, labels, data, phase, (early, issue))
            sample = (tile != phase) & (data[test][0] >= 0)
            forecasts = {}
            for method, (h0, h1, n) in cases.items():
                rate = model.estimate("volume", h0, h1, elapsed)
                record = {
                    "training": n,
                    "earlier_m": h0,
                    "issue_m": h1,
                    "issue_m3": model.at("volume", h1),
                    "earlier_rate_m3s": rate,
                }
                for task, q in [
                    ("fixed", loss_rates()["jones"][1]),
                    ("estimated", rate),
                ]:
                    h, _ = model.advance("volume", h1, q, lead)
                    mark = terrain.observed(h)
                    stats = score(mark, data[test][0], sample, beds, h)
                    if method in ("majority", "core"):
                        ctrl = reference[method][issue]["folds"][phase]["methods"][
                            "jones" if task == "fixed" else "volume"
                        ]
                        assert stats[method] == ctrl["scores"][test]["error"]
                    record[task] = dict(
                        stats, final_m=h, final_m3=model.at("volume", h)
                    )
                forecasts[method] = record
            out.append({"test": test, "phase": phase, "estimates": forecasts})
    return out


def summary(rows):
    result = {}
    for task in ["fixed", "estimated"]:
        for name in ["majority", "core", "fraction", "complete"]:
            a = [r["estimates"][name][task] for r in rows]

            def pairs(column, items=a):
                return [
                    sum(r[column] for r in items[k : k + 2])
                    for k in range(0, len(items), 2)
                ]

            checks = []
            for j, r in enumerate(rows):
                est = r["estimates"]
                checks.append(
                    all(
                        (
                            a[j]["absolute"] < est[m][task]["absolute"]
                            or r["test"] >= "1986-05"
                        )
                        and a[j][m] <= est[m][task][m]
                        for m in ["majority", "core"]
                    )
                )
            result[task + "_" + name] = {
                "mae": [
                    x / n
                    for x, n in zip(pairs("absolute"), pairs("count"), strict=True)
                ],
                "majority": pairs("majority"),
                "core": pairs("core"),
                "count": pairs("count"),
                "passes": checks,
            }
    return result


if __name__ == "__main__":
    results = run()
    out = summary(results)
    write(Path(sys.argv[2]) / "fractions.json", {"rows": results, "summary": out})
    for k, v in out.items():
        print(
            k,
            [round(x * 100, 2) for x in v["mae"]],
            v["majority"],
            v["core"],
            v["passes"],
        )
