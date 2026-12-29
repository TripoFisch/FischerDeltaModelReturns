"""Write compact comparison tables from the fixed result files."""

from archive_hw import HERE, get
from score_hw import expanded

BATCH = (
    "recovery",
    "equilibrium",
    "reservoir",
    "bias-trials",
    "consensus",
    "momentum",
    "climate",
    "supply",
    "reconcile",
    "front",
)
EVENT = ("2024-summer-interior-event", "2026-summer-interior-event")


def docs(name, rows):
    (HERE / name).write_text("\n".join(rows) + "\n")


def contrasts():
    rows = [
        "# Which changes survived the full thermal test?",
        "",
        "Every candidate used the same 76,826 supported station-days. Negative percentages mean less paired daily root mean squared error (RMSE) than the previous smoothed air forecast. Each calendar has six comparisons, one per year and area. A pass requires the entire rule in the [study overview](README.md). The 362 additional summer starts are a subset of the full summer starts. The two short event columns show absolute RMSE in °C, lower is better, among all paired hours in each interior block.",
        "",
        "Method | Summer change | Summer pass | Additional change | Additional pass | Spring change | Spring pass | Hot 2024 | Cold 2026",
        "---|---:|---:|---:|---:|---:|---:|---:|---:",
    ]
    p = get("controls-scores.json")
    for k in ("hold", "seasonal", "short", "smooth"):
        rows.append(
            " | ".join(
                [k] + ["—"] * 6 + [f"{p[e][k]['whole']['rmse']:.3f}" for e in EVENT]
            )
        )
    for f in BATCH:
        for name, z in get(f + ".json").items():
            m = expanded(name + "-scores.json")
            cells = [f"[{name}]({name}-scores.json)"]
            for season in ("summer", "new", "spring"):
                c = z[season]
                cells.extend((f"{c['pct']:+.2f}%", f"{c['all_safe']}/6"))
            cells.extend(f"{m[e][name]['whole']['rmse']:.3f}" for e in EVENT)
            rows.append(" | ".join(cells))
    rows += [
        "",
        "The individual files hold errors and failed checks for every panel and every station. The [four common controls](controls-scores.json) are stored once. Each station's error uses that station's own matched observations. The initial daily temperature, three-vintage median, residual correlation and mean drift estimates are addressed separately in [uncertainty](limits.md).",
    ]
    docs("contrasts.md", rows)


def truth():
    rows = [
        "# Temperature on the fourteenth day",
        "",
        "Each listed July to November group had at least 20 earlier local errors and 60 in its area before it received a range. These comparisons use the daily mean from all predicted hours compared to the mean of at least 18 observed hours. Errors, width and score are in °C. The nominal range is 80%. Width is the full distance from the lower limit to the upper limit.",
        "",
        "Year and area | Matched station-days | Hold RMSE | Extended RMSE | Three-cycle RMSE | Hold coverage | Extended coverage | Three-cycle coverage | Three-cycle width | Three-cycle score",
        "---|---:|---:|---:|---:|---:|---:|---:|---:|---:",
    ]
    data = get("bounds-full.json")["summer"]
    s = get("bounds.json")
    for group, q in [(k, v["day14"]) for k, v in data.items()] + [
        ("Total", {k: v["day14"] for k, v in s.items()})
    ]:
        c = q["middle"]
        m = [q[k] for k in ("hold", "smooth", "middle")]
        rows.append(
            " | ".join(
                [group, str(c["n"])]
                + [f"{a['rmse']:.3f}" for a in m]
                + [f"{a['coverage']:.2%}" for a in m]
                + [f"{c[k]:.3f}" for k in ("width", "score")]
            )
        )
    rows += [
        "",
        "These years came after fitting. They have already informed the choice of candidates. Spring provided no supported day-14 interval. For the common day-14 comparison, only 2 of the 6 three-cycle panels met both the calibration and improvement criteria. Short spells matter even when an entire season is well covered.",
        "",
        "Method | Day 14 coverage | Width | Interval score | Coverage checks passed (all / week 2 / day 14) | Worst eligible block | Blocks below 70%",
        "---|---:|---:|---:|---:|---:|---:",
    ]
    for name, q in s.items():
        c = q["day14"]
        rows.append(
            " | ".join(
                [
                    name,
                    f"{c['coverage']:.2%}",
                    f"{c['width']:.3f}",
                    f"{c['score']:.3f}",
                    " / ".join(str(q[h]["passed"]) for h in ("all", "week2", "day14")),
                    f"{q['weakest'][0]:.2%}",
                    f"{q['exposed']}/{q['blocks']}",
                ]
            )
        )
    rows += [
        "",
        "Each set of comparison checks has six panels. The score penalizes a miss by adding ten times the distance outside to the width. Date blocks cover all leads for 14 consecutive starts from July 1, including the final shorter block if at least 100 station-days had bounds. [Full results](bounds-full.json) include the number below and above each range, probability errors and individual gauge coverage. The supporting forecasts use [the same temperature controls](controls-scores.json).",
        "",
        "## Daily and weekly excursions",
        "",
        "An excursion is a daily mean outside the project indicator window. A weekly count uses seven complete days. The green window is 11.9 to 21.9°C and the white window is 9 to 24°C, both inclusive. No fish observations are being tested. These indicators cannot establish where fish were present or what anglers caught.",
        "",
        "Calendar | Indicator | Method | Missed days | False alarms | Days off per week | Probability score | Daily pass | Weekly pass",
        "---|---|---|---:|---:|---:|---:|---:|---:",
    ]

    d = get("dose.json")
    for season in ("spring", "summer"):
        for species in ("green", "white"):
            prefix = f"{season}-{species}-"
            for m in (
                "hold",
                "seasonal",
                "short",
                "smooth",
                "middle",
                "autocorrelation",
                "contrastmean",
                "transition",
            ):
                e = d[prefix + "days"][m]
                w = d[prefix + "weeks"][m]
                t = [
                    season,
                    species,
                    m,
                    str(e["missed"]),
                    str(e["false"]),
                    f"{w['mae']:.4f}",
                    f"{w['brier']:.4f}",
                ]
                rows.append(
                    " | ".join(
                        t
                        + [
                            (
                                f"{v['passes']}/12"
                                if m not in ("hold", "seasonal", "short", "smooth")
                                else "—"
                            )
                            for v in (e, w)
                        ]
                    )
                )
    rows += [
        "",
        "The weekly probability score is the mean squared error for whether there was any excursion, using the deterministic forecast as 0 or 1. Lower is better. The three controls each candidate must improve on are seasonal, five-day and extended. Neither global gains nor daily cases with no events establish reliable detection. [Per-panel results](dose-full.json) include near-threshold sensitivity and the two directions of error separately.",
    ]
    docs("limits.md", rows)


if __name__ == "__main__":
    contrasts()
    truth()
