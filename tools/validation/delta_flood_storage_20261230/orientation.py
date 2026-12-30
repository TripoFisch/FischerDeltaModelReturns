"""Reorient a trial water surface at fixed net water supply."""

import math
import sys
from pathlib import Path

import numpy as np

# Import the existing frozen comparison code, even in a fresh process.
assert (Path(sys.argv[1]) / "catalog.json").is_file()
sys.path[:0] = [
    str(Path(__file__).resolve().parents[1] / v)
    for v in ("delta_flood_front_20261230", "new_hope_outlet_20261230")
]

from frame import IDS, block, denominator, pixel_area, tile
from shoreline import Terrain, loss_rates, prepare, read, write

XY = np.stack([IDS % block.nx, IDS // block.nx], axis=1) * block.dx / 1000
XY = XY - XY.mean(axis=0)


class Surface(Terrain):
    def __init__(self, source, slope):
        # Constant offset per 100 m reporting footprint.
        self.ix = source.ix
        self.ground = source.ground - (XY @ slope)[self.ix]
        self.order = np.argsort(self.ground, kind="stable")
        self.ordered = self.ground[self.order]
        self.integral = np.r_[
            0.0,
            np.cumsum(
                np.diff(self.ordered) * pixel_area * np.arange(1, len(self.order))
            ),
        ]

    def volume(self, h):
        return float(np.maximum(h - self.ground, 0.0).sum() * pixel_area)

    def at_volume(self, v):
        assert 0 <= v < self.integral[-1]
        h = float(np.interp(v, self.integral, self.ordered))
        error = abs(self.volume(h) - v)
        assert error < 1e-4
        return h, error


def partial(terrain):
    order = np.lexsort((terrain.ground, terrain.ix))
    samples = terrain.ground[order]
    lengths = np.bincount(terrain.ix)
    starts = np.cumsum(lengths) - lengths
    assert len(lengths) == len(IDS) and min(lengths) > 0

    def regress(first, second, take):
        positions = []
        levels = []
        n = []
        for image in (first, second):
            rank = np.rint(image * denominator).astype(int)
            use = take & (rank > 0) & (rank < lengths)
            assert use.sum() >= 10
            n.append(int(use.sum()))
            split = starts[use] + rank[use]
            height = 0.5 * (samples[split - 1] + samples[split])
            levels.append(height - height.mean())
            x = XY[use]
            positions.append(x - x.mean(axis=0))
        raw, _, rank, _ = np.linalg.lstsq(
            np.vstack(positions), np.concatenate(levels), rcond=None
        )
        assert rank == 2
        bounded = raw / max(1.0, np.linalg.norm(raw) / 0.1)
        return bounded, {
            "raw_m_per_km": raw.tolist(),
            "used_m_per_km": bounded.tolist(),
            "partial": n,
        }

    return regress


def evaluate(cache, make_fit=partial):
    _, _, _, times, data = prepare()
    reference = read(cache / "fractions.json")["rows"]
    days = sorted(data)
    base = Terrain()
    fit = make_fit(base)
    flat = Surface(base, np.zeros(2))
    report = []
    for earlier, issue, test in zip(days, days[1:], days[2:]):
        first, second, truth = [data[d][0] for d in (earlier, issue, test)]
        elapsed = (times[issue] - times[earlier]).total_seconds()
        lead = (times[test] - times[issue]).total_seconds()
        for phase in (0, 1):
            ref = next(
                r for r in reference if r["test"] == test and r["phase"] == phase
            )
            valid = (tile == phase) & (first >= 0) & (second >= 0)
            target = (tile != phase) & (truth >= 0)
            for method, take in (
                ("fraction", valid),
                ("complete", valid & data[earlier][1] & data[issue][1]),
            ):
                slope, info = fit(first, second, take)
                masked = [np.where(take, y, -1.0) for y in (first, second)]
                np.testing.assert_allclose(fit(*masked, take)[0], slope, rtol=0, atol=0)
                tilted = Surface(base, slope)
                trials = {
                    "flat": flat,
                    "retained": tilted,
                    "decayed": Surface(base, slope * math.exp(-lead / (7 * 86400))),
                    "levelled": flat,
                    "reversed": Surface(base, -slope),
                }
                out = {}
                for name, forecast in trials.items():
                    model = flat if name == "flat" else tilted
                    h0, h1 = [model.matching(v, take) for v in (first, second)]
                    start = model.volume(h1)
                    rate = (model.volume(h0) - start) / elapsed
                    if name == "flat":
                        prior = ref["estimates"][method]
                        assert prior["earlier_m"] == h0 and prior["issue_m"] == h1
                        assert abs(prior["issue_m3"] - start) < 1e-4
                    result = {"estimate_m3s": rate, "initial_m3": start}
                    for rule, q in (
                        ("fixed", loss_rates()["jones"][1]),
                        ("estimated", rate),
                    ):
                        remaining = max(0.0, start - max(0.0, q) * lead)
                        h, err = forecast.at_volume(remaining)
                        x, y = forecast.observed(h)[target], truth[target]
                        result[rule] = {
                            "mae": float(np.abs(x - y).mean()),
                            "majority": int(((x > 0.5) != (y > 0.5)).sum()),
                            "core": int(((x >= 0.9) != (y >= 0.9)).sum()),
                            "n": len(x),
                            "volume_error_m3": err,
                            "remaining_m3": remaining,
                        }
                        if name == "flat":
                            truth0 = ref["estimates"][method][rule]
                            assert (
                                abs(truth0["absolute"] - result[rule]["mae"] * len(x))
                                < 1e-7
                            )
                    out[name] = result
                report.append(
                    {
                        "test": test,
                        "phase": phase,
                        "source": method,
                        "gradient": info,
                        "cases": out,
                    }
                )
    return report


def check(rows):
    outcomes = {}
    for name in ("retained", "decayed", "levelled"):
        for rule in ("fixed", "estimated"):
            checks = []
            for rec in rows:
                trial, null, opposed = [
                    rec["cases"][k][rule] for k in (name, "flat", "reversed")
                ]
                guard = all(trial[m] <= null[m] for m in ("core", "majority"))
                better = trial["mae"] < min(null["mae"], opposed["mae"])
                tail = trial["mae"] <= null["mae"]
                checks.append(guard and (tail if rec["test"] >= "1986-05" else better))
                assert trial["remaining_m3"] == opposed["remaining_m3"]
            outcomes[name + "_" + rule] = checks
    return outcomes


if __name__ == "__main__":
    dest = Path(sys.argv[2])
    records = evaluate(dest)
    checks = check(records)
    write(dest / "tilt.json", {"rows": records, "passes": checks})
    for entry in records:
        if entry["source"] == "fraction":
            print(
                entry["test"],
                entry["phase"],
                np.round(entry["gradient"]["raw_m_per_km"], 4),
                {
                    k: round(v["fixed"]["mae"] * 100, 2)
                    for k, v in entry["cases"].items()
                },
            )
    print({k: sum(x) for k, x in checks.items()})
