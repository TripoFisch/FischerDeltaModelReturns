"""Cross-winter tests. Coherence is a spatial regularizer rather than a flux."""

import numpy as np
from archives import BASE, digest, read, emit
from series import training
from spatial import survey, upper, place, judge
from banks216 import majority
from activation216 import upscale
from geometry216 import masks
from regularity import Surface, Network, checks


def fit_cut(ref, exclude):
    assert all(k[:4] != exclude and k[:4] < "2020" for k in ref)
    site = survey()
    core = site["core"]
    reference = float(np.round(np.median(site["z"][upscale(core)]), 2))
    levels = np.array([r["stage"] for r in ref.values()])
    ok, wet = (np.stack(x) for x in zip(*(r["qa"] for r in ref.values())))
    surface = Surface.fit(levels, ok[:, core], wet[:, core], reference)
    groups = site["groups"]
    network = {k: Network.build(core, groups[k]) for k in ("shelf", "sides")}
    _, m = masks()
    return dict(
        network=network,
        surface=surface,
        cut=upper(exclude)["bank"],
        supported=majority(m["marsh"] | m["area"] | m["surface"]),
    )


def cutmaps(fit, stage):
    site = survey()
    core = site["core"]
    fine = upscale(core)
    base = site["z"] < stage
    before = majority(base)
    result = {}
    fields = fit["surface"].costs(stage)
    for grouping, edges in fit["network"].items():
        for weight in [0, 0.25, 0.5, 1.0] if grouping == "shelf" else [0.25, 0.5, 1.0]:
            key = grouping + str(int(100 * weight))
            guess = edges.solve(*fields, weight)
            direct, routed = place(fine, base, upscale(guess))
            wetland = np.where(fit["supported"], direct, routed)
            for mode, mask in [
                ("direct", direct),
                ("contact", routed),
                ("wetland", wetland),
            ]:
                name = key + "_" + mode
                result[name] = mask
                result[name + "_bank"] = before if stage >= fit["cut"] else mask
                assert np.array_equal(mask[~core], before[~core])
    return result


def normalize(receipt):
    # Matched labels. Include previous controls without expanding each day to
    # a second copy of the whole earlier result file.
    data = read(BASE / "allocation.json")
    baseline = ("original", "static", "switch_block", "two_frequency_routed_parallel")
    arms = list(next(iter(receipt.values()))["errors"]["qa"])
    cases = {}
    for d, row in receipt.items():
        item = cases[d] = dict(flow=row["q"], scores={})
        for op, values in row["errors"].items():
            counts = {k: v[2:4] for k, v in values.items()}
            prev = data["dates"][d]["errors"][op]
            assert prev["support"] == values[arms[0]][:2]
            counts.update({k: prev["mistakes"][k] for k in baseline})
            item["scores"][op] = counts
    totals = {}
    for group in ("all", "high", "moderate", "low"):
        eligible = [
            k
            for k, r in cases.items()
            if group == "all"
            or (group == "high" and r["flow"] > 100.0)
            or (group == "moderate" and 50 <= r["flow"] <= 500)
            or (group == "low" and r["flow"] < 50.0)
        ]
        totals[group] = {
            op: {
                k: sum(
                    sum(cases[j]["scores"][op][k])
                    for j in eligible
                    if op in cases[j]["scores"]
                )
                for k in (*baseline, *arms)
            }
            for op in ("qa", "spectral")
        }
    passing = []
    for arm in arms:
        ok = True
        for op in ("qa", "spectral"):
            for base in baseline:
                diffs = [
                    sum(v["scores"][op][base]) - sum(v["scores"][op][arm])
                    for v in cases.values()
                    if op in v["scores"]
                ]
                ok &= sum(diffs) > 0 and (
                    sum(diffs) > max(diffs) if base != baseline[-1] else True
                )
            for group in ("high", "moderate"):
                ok &= totals[group][op][arm] <= totals[group][op]["original"]
        if ok:
            passing.append(arm)
    return dict(
        input=digest(BASE / "allocation.json"),
        columns=["false_wet", "false_dry"],
        cases=cases,
        totals=totals,
        passing=passing,
    )


def run():
    physical = checks()
    data = training()
    results = {}
    for year in sorted(set(k[:4] for k in data)):
        active = fit_cut({k: r for k, r in data.items() if k[:4] != year}, year)
        test = {k: v for k, v in data.items() if k[:4] == year}
        last = {}
        for day, r in sorted(test.items(), key=lambda x: x[1]["stage"]):
            masks = cutmaps(active, r["stage"])
            for name, estimate in masks.items():
                if name in last:
                    assert not np.any(last[name] & ~estimate)
            results.update(judge({day: r}, {day: masks}))
            last = masks
    return dict(physical=physical, **normalize(results))


if __name__ == "__main__":
    out = run()
    print("eligible", out["passing"])
    for group, summary in out["totals"].items():
        print(
            group,
            {
                k: [summary["qa"][k], summary["spectral"][k]]
                for k in (
                    "original",
                    "switch_block",
                    "shelf0_contact_bank",
                    "shelf50_contact_bank",
                    "sides50_contact_bank",
                    "shelf50_direct",
                )
            },
        )
    print("lowest", sorted(out["totals"]["all"]["qa"].items(), key=lambda v: v[1])[:4])
    emit(out, "continuity")
