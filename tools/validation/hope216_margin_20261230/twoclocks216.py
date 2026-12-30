"""Compare the same clear pixels, retaining every eligible matched-stage pair."""

from itertools import combinations
import numpy as np
from scipy.ndimage import distance_transform_edt
from sources216 import HERE, report, read, digest
from banks216 import inputs, majority
from geometry216 import relief, geometry, masks


def contrast(data, times, groups, days):
    a, b = days
    left, right = data[a], data[b]
    d = [times[date]["change_m"] for date in days]
    assert abs(left["stage"] - right["stage"]) <= 0.12
    row = dict(
        days=days,
        level_m=[left["stage"], right["stage"]],
        change_m=d,
        opposite=min(d) <= -0.12 and max(d) >= 0.12,
        comparisons={},
    )
    for op in ("qa", "matched", "spectral", "agreement", "buffer"):
        x, y = left[op]
        v, w = right[op]
        common = x & v
        group = row["comparisons"][op] = {}
        for name, sub in groups.items():
            valid = common & sub
            n = int(valid.sum())
            if n == 0:
                continue
            pair = [int((valid & water).sum()) for water in [y, w]]
            order = (pair[0] - pair[1]) * (d[1] - d[0])
            group[name] = dict(
                n=n,
                water=pair,
                change_pixels=int((valid & (y != w)).sum()),
                more_after_decline=bool(order > 0) if order else None,
            )
    return row


def pairs(data, history):
    days = sorted(
        k for k in data if k in history and history[k]["support"]["available"]
    )
    return [
        (a, b)
        for a, b in combinations(days, 2)
        if abs(data[a]["stage"] - data[b]["stage"]) <= 0.12
    ]


def run():
    _, m = masks()
    z = relief()["median"]
    surface = geometry(z, m)[0]
    flat = majority((np.rint(z * 100) == 389) & np.isfinite(surface))
    channel = majority(m["area"])
    around = majority(distance_transform_edt(~m["tule"]) <= 10.0)
    known = {
        "all": np.ones_like(flat),
        "mapped": channel,
        "plateau": flat & ~channel,
        "outside": ~flat & ~channel,
        "within_100m": around,
    }
    assert np.all(
        sum(known[k].astype(int) for k in ("mapped", "plateau", "outside")) == 1
    )
    data = inputs()
    history = read(HERE / "statememory.json")["methods"]
    example = ("2023-01-30", "2023-03-03")
    results = {
        "example": example,
        "input": digest(HERE / "statememory.json"),
        "clocks": {},
    }
    for label, times in history.items():
        records = [contrast(data, times, known, days) for days in pairs(data, times)]
        strong = [x for x in records if x["opposite"]]
        counts = {}
        for op in records[0]["comparisons"]:
            sign = lambda r: r["comparisons"][op]["all"]["more_after_decline"]
            counts[op] = dict(
                all_matches=sum(sign(v) is True for v in records),
                opposite_matches=sum(sign(v) is True for v in strong),
            )
        cases = [r for r in records if r["days"] == example]
        assert len(cases) == 1
        a = cases[0]
        results["clocks"][label] = dict(
            pairs=records, informative=len(strong), direction=counts
        )
        print(label, len(records), len(strong), counts)
        if label == "standard":
            print("example", a["level_m"], a["change_m"])
            print({k: v["all"] for k, v in a["comparisons"].items()})
            print(a["comparisons"]["agreement"])
            print([v["days"] for v in strong])
    return results


if __name__ == "__main__":
    assert __debug__
    report(run(), "temporal")
