"""Render readable tables, including failures, from immutable comparison files."""

from route_inputs import DATES, HERE, read

LABELS = {
    "dev": "November 2024 development",
    "check": "January and February 2023 development",
    "test": "December 2023 to February 2024 transfer",
}


def value(m, key="rmse"):
    return f"{m[key]:.2f}" if m["n"] else "—"


def table(title, header, rows):
    return "\n".join(
        ["## " + title, "", header, " | ".join(["---"] * len(header.split("|")))]
        + [" | ".join(map(str, row)) for row in rows]
    )


def report(group):
    parts = [
        "# " + LABELS[group],
        "Errors use m³/s. Smaller is better. Each group shares the same days and gauges. Days 1–9 are the complete days supported by the shorter NOAA product. Mean and median refer to the unadjusted HEFS forecast. Local and motion runs start with NOAA precipitation. Other candidates reuse NOAA flow or measured holds. A score depends on overlapping issues and is not a count of independent weather events.",
    ]
    support = read("support-" + group)
    schedule = []
    for day in DATES[group]:
        a = support[day]
        schedule.append(
            [
                day,
                a["hefs"].get("native_members", "—"),
                a["hefs"].get("status"),
                a["det"].get("status"),
                a.get("weather", {}).get("status", "—"),
                sum(a["observed_days"][:3]),
                a.get("matched_after_deleting_later_readings", a.get("skip")),
            ]
        )
    parts.append(
        table(
            "Issue checks",
            "12 UTC | Members | HEFS | Short forecast | Rain | Daily observations | Future-data tests",
            schedule,
        )
    )
    for subset, days in [("full", 14), ("rain", 14), ("rain", 9), ("full", 9)]:
        points = read(f"score-{group}-{subset}-{days}")["points"]
        rows = []
        for name, v in points.items():
            a = v["all"]
            rows.append(
                [
                    name,
                    a["n"],
                    value(a, "mae"),
                    value(a),
                    value(v["w2"]),
                    value(v["d14"]),
                    *[value(v["sites"][s]) for s in ("BND", "COL", "WLK")],
                    value(a, "p90"),
                    a.get("hits"),
                    a.get("high"),
                    a.get("false_positive"),
                ]
            )
        title = (
            "All issues" if subset == "full" else "Weather issues"
        ) + f", days 1–{days}"
        parts.append(
            table(
                title,
                "Case | Pairs | MAE | RMSE | After day 7 | Day 14 | Bend | Colusa | Wilkins | 90% miss | Hits | High | False",
                rows,
            )
        )

    ranges = read("coverage-" + group)
    rows = []
    for name, v in ranges.items():
        row = [name, v["all"]["n"]]
        for k in ("all", "w2", "d14", "high"):
            row.append(f"{100 * v[k]['cover']:.1f}%" if v[k]["n"] else "—")
        rows.append(
            row
            + [
                value(v["all"], "width"),
                value(v["all"], "score"),
                value(v["d14"], "score"),
            ]
        )
    parts.append(
        table(
            "Nominal 80% coverage on the same weather issues",
            "Band | Pairs | All | Week 2 | Day 14 | High flows | Width | Score | Day 14 score",
            rows,
        )
    )
    (HERE / ("results-" + group + ".md")).write_text("\n\n".join(parts) + "\n")


if __name__ == "__main__":
    for group in DATES:
        report(group)
