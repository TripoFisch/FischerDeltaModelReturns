"""Generate all-candidate tables from the registered joint support masks."""

import sys

from archive_rain import DATES, IDS
from gauges_rain import read
from supply import HERE


def value(v, m="rmse"):
    return f"{v[m]:,.2f}" if v.get("n") else "—"


def compare(a, b):
    return f"{100 * (a['rmse'] / b['rmse'] - 1):+.1f}%" if a["n"] and b["n"] else "—"


def format_row(name, panel, baseline):
    a = panel["all"]
    return [
        name,
        a["n"],
        value(a, "mae"),
        value(a),
        compare(a, baseline["all"]),
        value(panel["w2"]),
        value(panel["d14"]),
        value(a, "p90"),
        a.get("hits", "—"),
        a.get("high", "—"),
        a.get("false_positive", "—"),
    ]


def block(title, header, lines):
    out = ["## " + title, "", header, " | ".join("---" for k in header.split("|"))]
    out.extend([" | ".join(str(v) for v in line) for line in lines])
    return "\n".join(out) + "\n"


def tables(group):
    header = "Case | Pairs | MAE | RMSE | vs NOAA mean | Week 2 RMSE | Day 14 RMSE | 90% miss | Hits | High days | False alarms"
    parts = [
        "# Development comparisons" if group == "dev" else "# Winter transfer",
        "All flow errors are in m³/s. Negative changes mean lower root mean squared error. The 90% miss is the 90th percentile absolute error. High days use each gauge's own 2018–22 95th percentile. The independent weather rows and the held readings use no NOAA river forecast. Shared-source trials reuse river inputs. Each table has a common support mask. Adjacent forecast dates may include the same storm.",
    ]
    details = read("support-" + group)
    times = []
    for day in DATES[group]:
        data = details[day]
        counts = data["hefs"].get("supported_days_by_point", [])
        times.append(
            [
                day,
                data["hefs"].get("native_members", "—"),
                round(data["hefs"].get("published_hours", 0), 2),
                round(data["det"].get("published_hours", 0), 2),
                round(data["rain"]["latest_source_offset_h"], 2)
                if data.get("rain", {}).get("status") == "ok"
                else "—",
                sum(counts),
                sum(data["estimated"]),
                data["unchanged_cases_future_removed"],
            ]
        )
    parts.append(
        block(
            "Hours from nominal issue to last source update",
            "12 UTC | Members | HEFS | Deterministic | Rain | HEFS pairs | Six-station flags | Invariance checks",
            times,
        )
    )
    for scope in ("full", "nine"):
        lead = "D1–14" if scope == "full" else "D1–9"
        for tag, label in [
            ("independent", "Rain-driven"),
            ("routed", "NOAA and adjustments"),
            ("shared", "Mixed NOAA and local"),
        ]:
            src = f"{tag}-{scope}-{group}"
            if not (HERE / (src + ".json")).exists():
                continue
            data = read(src)
            points = data["points"]
            lines = [
                format_row(k, p, points["NOAA-mean"])
                for k, p in points.items()
                if not k.startswith("bend-")
            ]
            parts.append(block(lead + " " + label, header, lines))
            if tag == "routed":
                lines = [
                    format_row(k, p, points["bend-NOAA-mean"])
                    for k, p in points.items()
                    if k.startswith("bend-") and not k.startswith("bend-adjust-")
                ]
                parts.append(
                    block(lead + " Bend only, NOAA tributary forcing", header, lines)
                )
            if tag == "independent" and scope == "full":
                rows = []
                for name, item in points.items():
                    rows.append(
                        [name]
                        + [value(item["sites"][k]) for k in IDS]
                        + [value(item[m]) for m in ("no_estimates", "low", "high")]
                    )
                parts.append(
                    block(
                        "RMSE by station and observation stress",
                        "Case | Cow | Cottonwood | Battle | Bend | Unflagged | −5% | +5%",
                        rows,
                    )
                )

    for prefix, desc in (
        ("intervals-", "All issues"),
        ("intervals-weather-", "Rain issues"),
    ):
        scores = read(prefix + group)
        lines = []
        for key, v in scores.items():
            a = v["all"]
            coverage = [
                f"{100 * v[window]['cover']:.1f}%" if v[window]["n"] else "—"
                for window in ("all", "d14", "high")
            ]
            lines.append(
                [key, a["n"]] + coverage + [value(a, "width"), value(a, "score")]
            )
        parts.append(
            block(
                desc + " and nominal 80% ranges",
                "Case | Pairs | Inside | Day 14 | High flow | Width | Interval score",
                lines,
            )
        )
    (HERE / ("results-" + group + ".md")).write_text(
        "\n\n".join(s.strip() for s in parts) + "\n"
    )


if __name__ == "__main__":
    tables(sys.argv[1])
