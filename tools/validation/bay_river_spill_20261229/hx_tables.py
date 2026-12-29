"""Generate comparison tables from the locked archive, with missing columns explicit."""

from hx_lock import complete
from hx_sources import HERE, read


def fmt(vals):
    return " | ".join("—" if v is None else f"{v:.2f}" for v in vals)


def tables():
    complete()
    lines = [
        "# Sacramento flow comparisons",
        "",
        "Every flow error is in m³/s. Lower is better for errors and probability scores. Coverage target is 80%. Errors are calculated on shared observations at Colusa and Wilkins. Repeated forecasts can cover the same event.",
        "",
    ]
    for g, title in (
        ("early", "Winter 2024"),
        ("late", "Fall 2024"),
        ("reverse", "Earlier winter 2023"),
    ):
        lines.extend(["## " + title, ""])
        for mode, txt in (
            ("det", "Nine-day deterministic"),
            ("hefs", "Fourteen-day ensemble"),
        ):
            meta = read("audit-" + g)[mode]
            s = read("scores-" + g + "-" + mode)
            count = s["direct"]["point"]["level"]["n_hours_per_gauge"]
            lines.extend(
                [
                    "### " + txt,
                    "",
                    f"{count:,} hourly matches per gauge.",
                    "",
                    "Rule | RMSE | Absolute error | Bias | Colusa RMSE | Wilkins RMSE | Final day RMSE | First nine days RMSE",
                    "---|---:|---:|---:|---:|---:|---:|---:",
                ]
            )
            for k, d in s.items():
                p = d["point"]
                a = p["level"]
                cells = a["all"] + [
                    a["COL"][0],
                    a["WLK"][0],
                    p["leads"][-1]["all"][0],
                    d.get("first9", p)["level"]["all"][0],
                ]
                lines.append(k + " | " + fmt(cells))
            if mode == "hefs":
                lines.extend(
                    [
                        "",
                        "#### Full ensemble scores",
                        "",
                        "The first four columns summarize the whole period. The other four cover day 14 only.",
                        "",
                        "Rule | CRPS | Brier | Coverage % | Width | CRPS | Brier | Coverage % | Width",
                        "---|---:|---:|---:|---:|---:|---:|---:|---:",
                    ]
                )
                for k, d in s.items():
                    if "spread" not in d:
                        continue
                    z = d["spread"]
                    v = []
                    for r in (z["all"], z["leads"][-1]):
                        a, b, c, w = r["pooled"][:4]
                        v.extend([f"{a:.2f}", f"{b:.4f}", f"{100 * c:.1f}", f"{w:.2f}"])
                    lines.append(k + " | " + " | ".join(v))
            controls = ["hold", "direct", "prior", "member", "explicit"]
            lines += [
                "",
                "#### Timing and missed warnings",
                "",
                "A blank timing result means no complete qualifying peak. A high hour counts once for that gauge and forecast issue.",
                "",
                "Rule | Location | High hours | Misses | False hours | Missed episodes | False episodes | Eligible crests | Detected | Time MAE h | Duration MAE h",
                "---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:",
            ]
            for k in controls:
                for i, ev in enumerate(s[k]["event"]):
                    place = ("Colusa", "Wilkins")[i]
                    n = [
                        str(ev[x])
                        for x in (
                            "high_hours",
                            "miss_hours",
                            "false_hours",
                            "missed",
                            "false",
                            "eligible",
                            "hit",
                        )
                    ]
                    lines.append(
                        " | ".join(
                            [k, place, *n, fmt([ev["crest_mae"], ev["duration_mae"]])]
                        )
                    )
            lines.extend(
                [
                    "",
                    "#### Pooled hourly RMSE by issue and lead day",
                    "",
                    "Window | Hold | Direct | Prior | Member | Explicit",
                    "---|---:|---:|---:|---:|---:",
                ]
            )
            for label, keys in (
                ("issues", meta["ordered_issues"]),
                (
                    "leads",
                    [
                        "Day " + str(i + 1)
                        for i in range(len(s["direct"]["point"]["leads"]))
                    ],
                ),
            ):
                for i, d in enumerate(keys):
                    lines.append(
                        d
                        + " | "
                        + fmt([s[k]["point"][label][i]["all"][0] for k in controls])
                    )
            lines += [""]
    return "\n".join(lines)


if __name__ == "__main__":
    (HERE / "comparison.md").write_text(tables())
