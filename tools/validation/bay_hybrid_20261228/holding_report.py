"""Put each prediction experiment on the same supported stations and dates."""

import json
from pathlib import Path

root = Path(__file__).resolve().parent


def read(name):
    return json.loads((root / name).read_text())


def explain():
    lines = [
        "# When does holding the last reading win?",
        "",
        "The reference Sturgeon model had smaller conductivity error than a constant reading at **96 of 231** station-start pairs. This includes 23 of 48 pairs at eight stations kept out of the starting analysis. The average station-start RMSE was **436.12 µS/cm** for Sturgeon and **601.71 µS/cm** for holding. Large wins can lower the average even when most comparisons are losses. See the [daily results](days.md) for margins, times and eligibility.",
        "",
        "Consider the change from the issue reading. Call the modeled change x and the measured change y. The increase in mean squared error relative to holding is the mean of x² minus twice the mean of xy. If the product averages zero or less, even a smaller positive fraction of the forecast change cannot help. An overshoot means some smaller fraction would have helped in hindsight. This does not give a coefficient to use in advance.",
        "",
        "For each component, we compare the average change in 25-hour blocks and the remaining swings separately. The block means are weighted by their number of readings. Their contributions to the difference in squared error add exactly. Repeating with 24-hour blocks gives similar results. Residual swings include more than the astronomical tide.",
        "",
        "Scope | Window | Won | Overshoot | Wrong direction or zero | Level dominated losses | Both parts worse",
        "---|---|---:|---:|---:|---:|---:",
    ]
    for scope, group in read("hold-attribution.json")["prior"].items():
        for label, v in group.items():
            data = v["25"]
            a = data["all"]
            b = data["misses"]
            lines.append(
                f"{scope} | {label} | {a['win']}/{a['n']} | {a['overshoot']} | {a['opposed']} | {b['mean_dominant']} | {b['both']}"
            )
    lines.extend(
        [
            "",
            "## The tests that changed the prediction at a gauge",
            "",
            "These experiments leave channel water and tracer mass unchanged. Only inputs with earlier readings can receive a point adjustment. The paired QUAL stations are excluded from this adjustment. A correction can help local interpretation without fixing the water delivered to another station.",
            "",
            "A gain learned from earlier completed starts raised the number of wins substantially but damaged individual stations. Replacing the initial level with a time-limited correction helped more consistently. The surviving-water estimate only acts on the remaining share of the original water. It uses the model's first 25 hours available at issue and the previous 25 hours of measurements. It subtracts the larger of 5 µS/cm or 3% from the absolute discrepancy, then one standard deviation of earlier readings. These are assumptions about uncertainty, not field specifications.",
            "",
            "The change column averages percentage changes in paired RMSE. Negative values mean smaller errors. Worst is the largest percentage increase across any of seven lead windows. The last column shows the number of negative predictions in the raw point method before flooring for the diagnostic. Any such result disqualifies the method.",
            "",
            "Method | Change | Beats hold / 231 | Days 1–2 | Week 2 | Worst | Where and when | Negative values",
            "---|---:|---:|---:|---:|---:|---|---:",
        ]
    )
    for family in ("components", "point", "renewal", "stack", "coupled"):
        if not (root / (family + "-effects.json")).exists():
            continue
        for label, data in read(family + "-effects.json").items():
            if family in ("stack", "coupled") and not label.startswith(
                ("joint", "combo")
            ):
                continue
            n = 0
            if family == "components":
                n = sum(
                    v["arms"][label]["negative"]
                    for v in read("components-fit.json").values()
                )
            if family == "point":
                n = sum(
                    v["negative"][label] for v in read("point-inputs.json").values()
                )
            b = data["bands"]
            a = b["whole-all"]
            change, case, site, band = max(
                (d["worst"][2], *d["worst"][:2], key)
                for key, d in b.items()
                if key.endswith("-all")
            )
            lines.append(
                f"{label} | {a['mean']:+.3%} | {a['new']} | {b['d1-2-all']['mean']:+.3%} | {b['week2-all']['mean']:+.3%} | {change:+.2%} | {site}, {case}, {band[:-4]} | {n:,}"
            )
    lines.extend(
        [
            "",
            "## Single-input checks",
            "",
            "Each comparison varies one of 34 channels. We separately remove the estimate, increase or decrease the earlier measurements 3%, and repeat without the most recent observation. Holding and the observed targets remain unchanged. The restart has a separate set of checks. Its position and history tests concern the water supplied to other sites.",
            "",
            "Point method | Passed | Worst increase | Prior comparison",
            "---|---:|---:|---",
        ]
    )
    for key, options in read("point-stress-summary.json").items():
        a = [r for d in options.values() for r in d.values()]
        best = max(v["worst"][-1] for v in a)
        lines.append(
            f"{key}outside | {sum(v['verified'] for v in a)}/{len(a)} | {best:+.2%} | Same transport calculation"
        )
    lines.extend(
        [
            "",
            "See [individual effects](point-stress-summary.json), [decomposition](hold-attribution.json), [initial water](renewal-fit.json), [frozen sensor tests](robust-high-low-summary.json) and the [study decisions](README.md).",
            "",
        ]
    )
    (root / "holding.md").write_text("\n".join(lines), encoding="utf8")


if __name__ == "__main__":
    explain()
