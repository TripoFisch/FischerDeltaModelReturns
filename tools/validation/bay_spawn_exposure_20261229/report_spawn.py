"""Rebuild the water exposure comparison from the saved forecast arrays."""

import numpy as np

from evaluate_spawn import ALL, COMMON, SIX
from hour_spawn import hours
from predict_spawn import CONTROLS, MIX, POLICY, RIFFLE, WEATHER
from prepare_spawn import GROUPS, SITES
from score_spawn import SCREENS, expose, point
from spawn_inputs import CACHE, ROOT, read, save

YEARS = (2024, 2026)


def arrays(a, name):
    return np.concatenate([d[name] for d in a], axis=0)


def row(name, items):
    return "| " + " | ".join([str(name)] + [str(v) for v in items]) + " |"


def fmt(value):
    return f"{value:.3f}" if value is not None else "—"


def event(z):
    return f"{z['hits']} / {z['miss']} / {z['false']}"


def pooled(a):
    truth = arrays(a, "temp")
    groups = {"pooled": ALL, "six riverside": SIX, **GROUPS}
    choices = read("choice")["selected"]
    result = {}
    lines = [
        "# Two-year daily forecast comparisons",
        "",
        "Figures use daily water temperatures at matched issues in 2024 and 2026. Smaller root mean squared errors are better. The warm screen is a daily mean above 17.5°C. An alert for a run requires at least three consecutive days in a complete 14-day window. Triples count hits, misses and false alarms in that order. Zero hits with zero misses means there were no measured events of that kind.",
        "",
    ]
    for label, sites in groups.items():
        records = result[label] = {}
        lines.extend(
            [
                "## " + label.capitalize(),
                "",
                "| Forecast | Pairs | All °C | Week 2 °C | Day 14 °C | Daily warm | Warm run | Degree-day MAE |",
                "|---|---:|---:|---:|---:|---|---|---:|",
            ]
        )
        focus = {"sacramento": POLICY, "feather": MIX, "riffle": RIFFLE}.get(label, ())
        extra = COMMON if label == "pooled" else ("process", choices["blend"])
        for k in (*CONTROLS, *focus, *extra):
            v = arrays(a, "t_" + k)
            q = point(v, truth, sites)
            e = expose(v[:, sites], truth[:, sites], full=True)
            records[k] = {"point": q, "events": e}
            vals = [q[p]["rmse"] for p in ("all", "week2", "day14")]
            lines.append(
                row(
                    k,
                    [
                        q["all"]["n"],
                        *map(fmt, vals),
                        event(e["day"]),
                        event(e["three"]),
                        fmt(e["degree"]["mae"]) if e["degree"] else "—",
                    ],
                )
            )
        lines.append("")
    lines.extend(
        [
            "## Every thermometer",
            "",
            "Each entry gives the full-period and day fourteen RMSE in degrees Celsius. The new station, FRA, is a separate transfer.",
            "",
            "| CDEC | Pairs | Hold | Last day | Seasonal | Prior | Processes | Blend |",
            "|---|---:|---|---|---|---|---|---|",
        ]
    )
    gauges = result["sites"] = {}
    for j, site in enumerate(SITES):
        data = gauges[site] = {}
        cells = []
        for k in (*CONTROLS, "process", choices["blend"]):
            q = data[k] = point(arrays(a, "t_" + k), truth, (j,))
            cells.append(" / ".join(fmt(q[p]["rmse"]) for p in ("all", "day14")))
        lines.append(row(site, [q["all"]["n"], *cells]))
    save("daily", result)
    return lines


def hourly(a):
    y = arrays(a, "hourly")
    methods = [k[5:] for k in a[0].files if k.startswith("hour_")]
    out = {}
    lines = [
        "",
        "## Hourly conditions",
        "",
        "Only complete days enter this table. Exposed hours are those above 17.5°C. A six-hour alert concerns the total for one day. Three hours refers to an uninterrupted spell. Columns list hits, misses and false alarms.",
        "",
        "| Model | Full days | Hourly RMSE °C | Final day °C | Hours MAE | Degree-hours MAE | Six hours | Three hours |",
        "|---|---:|---:|---:|---:|---:|---|---|",
    ]
    for k in methods:
        z = arrays(a, "hour_" + k)
        e = out[k] = {}
        for group, g in {"all": ALL, **GROUPS}.items():
            e[group] = {s: hours(z[:, g], y[:, g], *lim) for s, lim in SCREENS.items()}
        v = e["all"]["warm"]
        lines.append(
            row(
                k,
                [
                    v["n"],
                    fmt(v["error"]["rmse"]),
                    fmt(v["day14"]["rmse"]),
                    fmt(v["hour_count"]["mae"]),
                    fmt(v["degree_hours"]["mae"]),
                    event(v["six"]),
                    event(v["three"]),
                ],
            )
        )
    save("hourly", out)
    return lines


def bounds():
    reports = [read("interval-" + str(y)) for y in YEARS]
    lines = [
        "",
        "## Probability checks",
        "",
        "The central target is 80%. Width is in degrees Celsius. Lower interval scores and lower squared probability errors are better. Counts and averages weight gauge observations equally. Consecutive forecasts share verification days.",
        "",
        "| Forecast | Error series | Day 14 pairs | Coverage | Width | Interval score | Daily Brier | Run Brier | Warm runs |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    table = {}
    for k, groups in reports[0].items():
        data = table[k] = {}
        for mode in groups:
            paired = [report[k][mode]["scores"]["all"] for report in reports]
            result = data[mode] = {}
            for label in ("last", "interval", "daily", "run", "point", "point_run"):
                vals = [j[label] for j in paired]
                fields = result[label] = {}
                for key in vals[0]:
                    fields[key] = (
                        sum(v[key] for v in vals)
                        if key in ("hits", "miss", "false", "clear", "n")
                        else np.average(
                            [v[key] for v in vals], weights=[v["n"] for v in vals]
                        )
                    )
            d = result["last"]
            lines.append(
                row(
                    k,
                    [
                        mode,
                        d["n"],
                        f"{100 * d['coverage']:.1f}%",
                        fmt(d["width"]),
                        fmt(d["score"]),
                        fmt(result["daily"]["brier"]),
                        fmt(result["run"]["brier"]),
                        event(result["run"]),
                    ],
                )
            )
    save("probability", table)
    return lines


def overlaps():
    result = {}
    lines = [
        "",
        "## Heat and low flow together",
        "",
        "The temperature must exceed 17.5°C and the same site's daily flow must be below its historical lower quartile. The thresholds are local scenarios. The control names apply to both temperature and discharge. The final blend uses the prior discharge forecast.",
        "",
        "| Site | Flow m³/s | Year | Method | Pairs | Hits / missed / false |",
        "|---|---:|---:|---|---:|---|",
    ]
    for y in YEARS:
        d = read(f"joint-{y}")
        for site, v in d.items():
            z = v["q25"]
            for k in (*CONTROLS, "branch_blend"):
                q = z[k]["day"]
                lines.append(row(site, [fmt(z["threshold"]), y, k, q["n"], event(q)]))
        result[y] = d
    return lines


def local():
    lines = [
        "",
        "## Local weather in six separate fortnights",
        "",
        "The source air fields match the earlier regional proxy byte for byte. All stations use the same six start times. These numbers compare water forecasts with observations. NOAA provided the air fields only.",
        "",
        "| Forecast | 2024 all °C | 2024 day 14 | 2026 all °C | 2026 day 14 |",
        "|---|---:|---:|---:|---:|",
    ]
    scores = [read(f"weather-{y}")["all"] for y in YEARS]
    for k in [*CONTROLS, "process", *WEATHER, *("process_" + j for j in WEATHER)]:
        lines.append(
            row(
                k,
                [
                    fmt(d[k]["point"][w]["rmse"])
                    for d in scores
                    for w in ("all", "day14")
                ],
            )
        )
    return lines


def run():
    source = [np.load(CACHE / f"paths-{y}.npz", allow_pickle=False) for y in YEARS]
    lines = pooled(source) + hourly(source) + bounds() + overlaps() + local()
    extra = [
        "",
        "References in this table use labels from [the forecast code](predict_spawn.py), [thermal response code](memory_spawn.py) and [methods](methods.md). The [selection record](choice.json) fixes the development choices. Read the same metrics by year, site and phase before interpreting any gain. [2024](point-2024.json) · [2026](point-2026.json) · [2024 calendar](calendar-2024.json) · [2026 calendar](calendar-2026.json)",
    ]
    (ROOT / "comparison.md").write_text("\n".join(lines + extra) + "\n")


if __name__ == "__main__":
    run()
