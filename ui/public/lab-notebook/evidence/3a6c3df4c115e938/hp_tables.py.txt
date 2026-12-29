"""Tables retain separate years and show measured days beside forecast pairs."""

from hp_lock import complete
from hp_sources import HERE, SITES, read


def line(vals):
    return " | ".join(
        "—" if x is None else f"{x:.3f}" if isinstance(x, float) else str(x)
        for x in vals
    )


def tables():
    complete()
    days = read("distinct")
    rows = [
        "# Temperature and flow comparison tables",
        "",
        "Values in °C are temperature RMSE unless marked otherwise. Smaller values are better for errors. All tabulated interval scores use the same 80% target, so the best range also needs good coverage.",
        "",
    ]
    for year in ("2024", "2026"):
        s, h, b, i = [
            read(k + "-" + year) for k in ("temperature", "hourly", "bounds", "issued")
        ]
        rows += [
            "## " + year,
            "",
            "### Which days were caught?",
            "",
            "Place | Forecast pairs on qualifying days | Correct forecasts | Distinct crossing days | Detected dates | Clean and clear | Such dates missed",
            "---|---:|---:|---:|---:|---:|---:",
        ]
        for k, x in days[year].items():
            rows.append(
                line(
                    [
                        k,
                        *[
                            x[v]
                            for v in (
                                "pairs",
                                "pair_hits",
                                "target_days",
                                "dates_ever_hit",
                                "clean_far",
                                "clean_far_missed",
                            )
                        ],
                    ]
                )
            )
        rows += [
            "",
            "### Paired gauges and wider watershed",
            "",
            "Rule | Bend | Gridley | Paired overall | Paired hourly | Paired day 14 | Nine sites | Nine sites day 14",
            "---|---:|---:|---:|---:|---:|---:|---:",
        ]
        for k in s["paired"]:
            rows.append(
                line(
                    [
                        k,
                        *[s[p][k]["all"]["rmse"] for p in ("BND25", "GRL25", "paired")],
                        h["paired"][k]["hourly"]["rmse"],
                        s["paired"][k]["day14"]["rmse"],
                        s["all"][k]["all"]["rmse"],
                        s["all"][k]["day14"]["rmse"],
                    ]
                )
            )
        rows += [
            "",
            "### Every thermometer",
            "",
            "Station | Daily cases | Held | Previous | Square root | Day 14 previous | Day 14 square root | Six hours warm | Missed | False",
            "---|---:|---:|---:|---:|---:|---:|---:|---:|---:",
        ]
        for k in SITES:
            z = s[k]
            w = h[k]["branch"]["warm"]["six"]
            rows.append(
                line(
                    [
                        k,
                        z["branch"]["all"]["n"],
                        *[z[a]["all"]["rmse"] for a in ("hold", "branch", "sqrt")],
                        *[z[a]["day14"]["rmse"] for a in ("branch", "sqrt")],
                        w["observed"],
                        w["miss"],
                        w["false"],
                    ]
                )
            )
        rows += [
            "",
            "### Gridley at matching agency dates",
            "",
            "Rule | Paired days | Flow RMSE m³/s | Temperature RMSE | Bias | Day 14",
            "---|---:|---:|---:|---:|---:",
        ]
        for k, z in i.items():
            rows.append(
                line(
                    [
                        k,
                        z["all"]["n"],
                        z["flow"]["rmse"],
                        z["all"]["rmse"],
                        z["all"]["bias"],
                        z["day14"]["rmse"] if z["day14"] else None,
                    ]
                )
            )
        rows += [
            "",
            "### Temperature uncertainty",
            "",
            "Scenario | Coverage % | Width | Score | CRPS | Day 14 coverage % | Day 14 width | Day 14 score | Day 14 CRPS",
            "---|---:|---:|---:|---:|---:|---:|---:|---:",
        ]
        for k, z in b.items():
            row = []
            for d in ("all", "day14"):
                q = z["level"]["all"][d]
                row.extend([100 * q["coverage"], q["width"], q["score"], q["crps"]])
            rows.append(line([k, *row]))
        rows += [""]
    return "\n".join(rows)


if __name__ == "__main__":
    (HERE / "comparison.md").write_text(tables())
