"""Sherman Lake 297. Distinguish widening margins from a narrower active ribbon."""

import numpy as np

from pathways import P, contrast, run
from source import CASES, ST, digest, earlier, finish, read, verify


def footprint(values):
    table = read("widths.json")
    profile = table["sections"]["297"]
    v, z, w = [np.array(profile[k]) for k in ("volume_m3", "level_m", "width_m")]
    assert (
        min(values) >= v[0]
        and z[0] == 0
        and np.all(np.diff(v) > 0)
        and np.all(np.diff(w) > 0)
    )
    excess = v - v[0] - profile["length_m"] * w[0] * z
    assert np.all(np.diff(excess) >= 0)
    shelf = np.interp(values, v, excess)
    capped = np.minimum(values, v[-1])
    width = np.interp(capped, v, w)
    medians = {
        mask: np.median(
            [record[mask]["width_m"] for record in table["transects"].values()]
        )
        for mask in ("strong", "positive", "water")
    }

    def equivalent(cut):
        return np.maximum(0, 1 - cut / width) * capped

    mid = equivalent(medians["positive"])
    audit = {
        "median_width_m": medians,
        "above_range_states": np.sum(values > v[-1]),
        "states": len(values),
        "maximum_excess_m3": max(0.0, max(values) - v[-1]),
    }
    scenarios = {
        "plain": (np.zeros_like(values), 0),
        "extreme": (values - min(values), P),
        "shelf": (shelf, P),
        "projected": (equivalent(w[0]), P),
    }
    scenarios.update({mask: (equivalent(cap), P) for mask, cap in medians.items()})
    scenarios.update(
        fast=(mid, P / 4), slow=(mid, 4 * P), passive=(mid, 0), ordered=(mid, 0)
    )
    return audit, scenarios


def one(c, inventory, previous):
    path = ST / (c + ".npz")
    assert digest(path) == inventory["dates"][c]["private_sha256"]
    with np.load(path) as z:
        v, x, ids, length = (z[k] for k in ("v", "x", "ids", "length"))
    j = inventory["channels"].index(297)
    audit, arms = footprint(v[:, j])
    audit["mean_slow_m3"] = {arm: storage.mean() for arm, (storage, _) in arms.items()}
    data = {}
    for k, (storage, tau) in arms.items():
        s = np.zeros_like(v)
        s[:, j] = storage
        data[k] = []
        for level, r in enumerate((1, 2, 4)):
            count = np.ceil(length / 200) * r
            y = run(k, count, ids, v, s, x, tau)
            prior = previous["dates"][c]["plain"][1]
            y["supply_difference_m3"] = float(
                abs(np.array(y["supply_m3"]) - prior["supply_m3"]).max()
            )
            if y["supply_difference_m3"] > 1e-4:
                y["passed"] = False
            if k in {"plain", "extreme"} and level < 2:
                ref = previous["dates"][c]["plain" if k == "plain" else "pool297"][
                    level + 1
                ]
                y["previous_exits_difference_m3"] = abs(
                    np.array(y["exits_m3"]) - ref["exits_m3"]
                ).max()
                if y["previous_exits_difference_m3"] > 1e-5:
                    y["passed"] = False
            data[k].append(y)
    return audit, data


def main():
    verify("shoal")
    geo = earlier("geometry")
    prev = earlier("residence")
    assert not prev["failed"]
    days = {}
    support = {}
    for c in CASES:
        support[c], days[c] = one(c, geo, prev)
        print(c, flush=True)
    failures = [
        (c, k, r)
        for c, arms in days.items()
        for k, group in arms.items()
        for r, y in enumerate(group)
        if not y["passed"]
    ]
    comparisons = {}
    keep = np.array([support[c]["above_range_states"] == 0 for c in CASES])
    if not failures:
        for k in days["aug19"]:
            if k == "plain":
                continue
            q = contrast(days, k, "plain")
            # Rename the old summary field. This time every level is distributed.
            for metric, y in q.items():
                y["first"] = y.pop("box")
                d = np.array(y["fine_by_date"])[keep]
                y["supported_fine_median"] = np.median(d) if len(d) else None
                coarse = np.array(
                    [
                        day[k][1]["metrics"][metric]
                        - day["plain"][1]["metrics"][metric]
                        for day in days.values()
                    ]
                )[keep]
                y["supported_same_sign"] = bool(
                    len(d)
                    and np.all(d * y["fine"] > 0)
                    and np.all(coarse * y["fine"] > 0)
                )
                y["passes"] = (
                    y["robust"] and y["above_base_change"] and y["supported_same_sign"]
                )
            comparisons[k] = q
    finish(
        "shoal",
        {
            "date_order": CASES,
            "support": support,
            "complete_dates": [c for c, i in zip(CASES, keep) if i],
            "dates": days,
            "failed": failures,
            "paired": comparisons,
        },
    )


if __name__ == "__main__":
    main()
