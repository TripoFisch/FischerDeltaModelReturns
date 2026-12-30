"""Date-gap test on the observed recession of standing water from land.

Only the two bounding dates set levels via a training footprint. The inner
date, earlier date and later tail are scored on disjoint cells. All imagery
is retrospective. An inferred net loss is never sent to a hydraulic model.
"""

import json
import numpy as np

from imagery import BLOCK, IDS, HERE
from recession import tile, level, states, times, choices, bed
from terrain import z, index, inside, denominator, pixel_area


class Curve:
    """Piecewise linear storage of a common surface over surveyed heights."""

    def __init__(self, heights, area):
        self.z = np.sort(np.asarray(heights, dtype=np.float64))
        self.total = np.r_[0.0, self.z.cumsum()]
        self.area = area
        self.breakpoints = self.volume(self.z)

    def volume(self, h):
        n = self.z.searchsorted(h)
        return self.area * (n * h - self.total[n])

    def elevation(self, target):
        if target <= 0:
            return self.z[0]
        n = self.breakpoints.searchsorted(target, side="right")
        return (target / self.area + self.total[n]) / n


def representation(fine):
    if not fine:
        return bed, Curve(bed, BLOCK.dx**2)
    # The first elevation wetting a strict majority of subcells in each
    # footprint. Permanently mapped water is excluded from stored land water.
    cells = index[inside]
    heights = z[inside]
    group = np.lexsort((heights, cells))
    ordered = cells[group]
    starts = np.searchsorted(ordered, IDS)
    ends = np.searchsorted(ordered, IDS, side="right")
    k = starts + denominator.astype(int) // 2
    threshold = np.full(len(IDS), np.inf)
    enough = k < ends
    threshold[enough] = heights[group[k[enough]]]
    return threshold, Curve(heights, pixel_area)


def score(mark, ref):
    union = np.logical_or(mark, ref).sum()
    return dict(
        error=int(np.sum(mark != ref)),
        wet=int(mark.sum()),
        iou=float((mark & ref).sum() / union) if union else None,
    )


def study(fine, field, images=states):
    thresh, curve = representation(fine)
    start, end = "1986-03-21", "1986-04-22"
    duration = (times[end] - times[start]).total_seconds()
    out = {}
    for day in times:
        if day in (start, end) or day not in images:
            continue
        fraction = (times[day] - times[start]).total_seconds() / duration
        image = images[day][field]
        target = image >= 0
        before = images[start][field]
        assert np.all(before[target] >= 0)
        predicted = {
            name: np.zeros(len(IDS), bool)
            for name in ("hold_level", "linear_level", "linear_volume")
        }
        result = dict(
            fraction=fraction,
            eligible=int(target.sum()),
            water=int((image == 1).sum()),
            folds=[],
        )
        for phase in range(2):
            fit = tile == phase
            test = (~fit) & target
            first, last = [
                level(thresh[fit], images[label][field][fit]) for label in (start, end)
            ]
            assert np.isfinite(first) and np.isfinite(last)
            va, vb = curve.volume(first), curve.volume(last)
            wanted = max(0.0, va + fraction * (vb - va))
            heads = dict(
                hold_level=first,
                linear_level=first + fraction * (last - first),
                linear_volume=curve.elevation(wanted),
            )
            err = abs(curve.volume(heads["linear_volume"]) - wanted)
            assert err <= 1.0e-6 + max(1.0, wanted) * 1.0e-10
            report = dict(
                train=phase,
                start_m=float(first),
                end_m=float(last),
                target_m3=wanted,
                residual_m3=float(err),
                scores={},
            )
            for name, h in heads.items():
                predicted[name][test] = thresh[test] < h
                report["scores"][name] = score(predicted[name][test], image[test])
            result["folds"].append(report)
        predicted["hold_observed"] = before == 1
        predicted["all_dry"] = np.zeros_like(target)
        result["scores"] = {
            name: score(array[target], image[target])
            for name, array in predicted.items()
        }
        out[day] = result
    return out


def main():
    demo = Curve([1, 1, 3, 4], 2.0)
    for h in [1.0, 1.1, 2.0, 3.0, 3.999, 4.0, 12.0]:
        assert abs(demo.elevation(demo.volume(h)) - h) < 1.0e-10
    assert demo.elevation(-20.0) == 1.0
    results = {}
    for j, name in enumerate(choices):
        for fine in (False, True):
            key = name + ("_fine" if fine else "_coarse")
            rows = study(fine, j)
            results[key] = rows
            for day, r in rows.items():
                print(
                    key,
                    day,
                    r["eligible"],
                    {k: v["error"] for k, v in r["scores"].items()},
                )
    (HERE / "storage.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
