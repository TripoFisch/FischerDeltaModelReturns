"""Compact records for each measured, transfer and forecast comparison."""

from ph_lock import complete
from ph_sources import read


def build():
    complete()
    choice = read("ranking")["contender"]
    compare = ["hold", "direct", "registered/lag", choice]
    lines = [
        "# Comparison ledger",
        "",
        "All flow numbers are m³/s. A positive gain means the reference's root mean square error exceeded the variant's. Hourly values are scored on the two shared gauge records. Each forecast issue is counted separately and may cover the same storm as another.",
        "",
    ]
    for group, title in (
        ("early", "January through early March"),
        ("late", "October through early December"),
    ):
        scores = read("measured-" + group)
        bounds = read("measured-risk-" + group)
        lines += [
            "## " + title,
            "",
            "### Measured upstream input",
            "",
            "This diagnostic uses the observed hydrograph throughout. The last two columns show a 95% seven-day block range for the gain over the registered fixed lag and over the same law without the station relocation.",
            "",
            "Law | Pooled RMSE | Colusa | Wilkins | Six-hour changes | Gain vs fixed lag | Gain vs same law",
            "---|---:|---:|---:|---:|---:|---:",
        ]
        for k, s in scores.items():
            twin = "registered/" + k.split("/")[1]

            def interval(trial, ref, risk=bounds):
                lo, _, hi = risk[trial][ref]["interval"]
                return f"{lo[0]:.2f} to {hi[0]:.2f}"

            cells = [f"{s['level'][j][0]:.2f}" for j in ("all", "COL", "WLK")]
            lines.append(
                " | ".join(
                    [
                        k,
                        *cells,
                        f"{s['change6h']['all'][0]:.2f}",
                        interval(k, "registered/lag"),
                        interval(k, twin),
                    ]
                )
            )
        for prod, name in (
            ("det", "Deterministic through day 9"),
            ("hefs", "Ensemble mean through day 14"),
        ):
            ledger = read("audit-" + group)[prod]
            days = [k for k, v in ledger.items() if v["used"]]
            stem = group + "-" + prod
            local = read("issues-" + stem + "-local")
            chain = read("issues-" + stem + "-chain")
            lines += [
                "",
                "### " + name,
                "",
                "The two-gauge forecast from Bend uses no downstream agency forecast. The separate local calculation restarts the second reach with the Colusa forecast.",
                "",
                "Method | Count per gauge | RMSE | Colusa | Wilkins | Absolute error | Bias | Local RMSE | Final day hourly RMSE",
                "---|---:|---:|---:|---:|---:|---:|---:|---:",
            ]
            for k, s in chain.items():
                a = s["level"]
                cells = [
                    a["all"][0],
                    a["COL"][0],
                    a["WLK"][0],
                    *a["all"][1:],
                    local[k]["level"]["all"][0],
                    s["leads"][-1]["all"][0],
                ]
                lines.append(
                    " | ".join(
                        [k, str(a["n_hours_per_gauge"]), *(f"{v:.2f}" for v in cells)]
                    )
                )
            lines += [
                "",
                "#### Error by issue and lead from Bend",
                "",
                "Every cell below shows hourly RMSE. Each forecast day starts at 08 UTC.",
                "",
                "Window | Held | Direct | Fixed lag | Selected",
                "---|---:|---:|---:|---:",
            ]
            for label, tags in (
                ("issues", days),
                (
                    "leads",
                    ["Day " + str(i + 1) for i in range(len(chain[choice]["leads"]))],
                ),
            ):
                for i, d in enumerate(tags):
                    lines.append(
                        " | ".join(
                            [
                                d,
                                *(
                                    f"{chain[k][label][i]['all'][0]:.2f}"
                                    for k in compare
                                ),
                            ]
                        )
                    )
            lines += [
                "",
                "#### High-flow warnings and timing",
                "",
                "Misses and false calls count gauge-hours. Timing is the absolute difference between the two largest peaks within each issue, averaged in hours for issues that observed high water.",
                "",
                "Method | Gauge | Observed high | Misses | False alarms | Mean peak timing error",
                "---|---|---:|---:|---:|---:",
            ]
            for k in compare:
                for station, v in chain[k]["high"].items():
                    lines.append(
                        f"{k} | {station} | {v['n_observed']} | {v['miss_hours']} | {v['false_hours']} | {v['mean_abs_peak_hours']:.2f}"
                    )
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    from ph_sources import HERE

    (HERE / "comparison.md").write_text(build())
