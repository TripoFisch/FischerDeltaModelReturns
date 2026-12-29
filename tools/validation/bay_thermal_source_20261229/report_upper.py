"""Make the tables from the frozen output. Never chooses a new forecast."""

from collect_source import CHALLENGE, DEV, HERE, read, save
from evaluate_source import OTHER, PRIMARY
from score_source import CONTROLS, FLOW, THERMAL

YEARS = (DEV, *CHALLENGE)
SUBJECTS = ("temp", "flow")
TITLE = {"temp": "Temperature in °C", "flow": "Flow in m³/s"}
ABBREVIATE = {
    "hold": "Last reading",
    "mean": "Last day",
    "seasonal": "Seasonal",
    "fortnight": "Variable release",
    "local_average": "Shared balance",
}


def write(name, rows):
    (HERE / name).write_text("\n".join(rows) + "\n")


def trials():
    q = {y: read(f"summary-{y}.json") for y in YEARS}
    rows = [
        "# The full upstream comparison",
        "",
        "Smaller daily root mean squared error (RMSE) is better. Each day is weighted equally at each gauge. July–November and the shorter spring period are combined. The 2023 comparisons guided selection. The 2024 and 2026 measurements were retrieved after [the choices were locked](source-lock.json). Only the two named primary methods count as independent forecast tests.",
        "",
        "The checks column counts river and season panels meeting every point requirement against the three controls on nominal inputs. Each year has four panels. A gain in the average alone does not qualify a change. The station and clock checks are on the [next page](reaches.md).",
    ]
    for key, methods in (("temp", THERMAL), ("flow", FLOW)):
        rows += [
            "",
            "## " + TITLE[key],
            "",
            "Model | 2023 | Checks | 2024 | Checks | 2026 | Checks | Day 14 in 2024 | Day 14 in 2026",
            "---|---:|---:|---:|---:|---:|---:|---:|---:",
        ]
        for m in (*CONTROLS, *methods):
            if m in CONTROLS:
                tag = "control"
            elif m == PRIMARY[key]:
                tag = "primary"
            elif m in OTHER[key]:
                tag = "secondary"
            else:
                tag = "trial"
            cells = [f"{m} ({tag})"]
            for year in YEARS:
                v = q[year]["main"][key][m]
                cells += [
                    f"{v['all']['rmse']:.3f}",
                    str(v["passed"]) + "/4" if m in methods else "—",
                ]
            cells.extend(
                f"{q[y]['main'][key][m]['day14']['rmse']:.3f}" for y in CHALLENGE
            )
            rows.append(" | ".join(cells))
    rows += [
        "",
        "All years share regional weather information with prior tests. Model names map to the [method guide](methods.md). [2023 summary](summary-2023.json) · [2024 summary](summary-2024.json) · [2026 summary](summary-2026.json)",
    ]
    write("trials.md", rows)


def reaches():
    rows = [
        "# Where did the forecast improve?",
        "",
        "The units are °C and m³/s, respectively. RMSE is the square root of mean squared error. The bias is the average prediction minus the measurement. The point checks include mean absolute error, the second week, day fourteen, the 90th percentile absolute error and individual gauges. Dates overlap. The sensitivity checks repeat the point tests after withholding the final launch hour, interpreting daylight time differently, and perturbing the starting observations.",
        "",
        "Year | Calendar and reach | Days | Held RMSE | Daily mean RMSE | Seasonal RMSE | Trial RMSE | Trial bias | Point checks | Stress checks | Offsets better than hold",
        "---|---|---:|---:|---:|---:|---:|---:|---|---:|---:",
    ]
    gauges = []
    for y in CHALLENGE:
        q = read(f"scores-{y}.json")
        robust = read(f"stability-{y}.json")
        for name, z in q["main"].items():
            kind = name.split("-")[-1]
            method = PRIMARY[kind]
            p = z["models"]
            row = [str(y), name, str(z["supported"])]
            row.extend(f"{p[m]['all']['rmse']:.3f}" for m in (*CONTROLS, method))
            passed = sum(
                data[name]["models"][method]["passed"]
                for k, data in q.items()
                if k != "main"
            )
            row.extend(
                [
                    f"{p[method]['all']['bias']:+.3f}",
                    "pass" if p[method]["passed"] else "miss",
                    f"{passed}/4",
                    f"{robust[name]['improved']['hold']}/14",
                ]
            )
            rows.append(" | ".join(row))
            for site in z["gauges"]:
                eligible = p["hold"]["last"][site]
                if eligible:
                    gauges.append(
                        " | ".join(
                            [str(y), name, site, str(eligible["n"])]
                            + [
                                f"{p[k]['last'][site]['rmse']:.3f}"
                                for k in (*CONTROLS, method)
                            ]
                        )
                    )
                else:
                    gauges.append(f"{y} | {name} | {site} | 0 | — | — | — | —")
    rows += [
        "",
        "Each offset uses every fourteenth start beginning on a different day. It avoids repeated target days within that sequence. The offset tests share many targets with one another. The spring sequence is very short.",
        "",
        "## How close were we on day 14?",
        "",
        "Year | Calendar and reach | Gauge | Pairs | Hold | Last day | Seasonal | Locked method",
        "---|---|---|---:|---:|---:|---:|---:",
    ] + gauges
    rows += [
        "",
        "[2024 paired errors](scores-2024.json) · [2026 paired errors](scores-2026.json) · [2024 offsets and complete observations](stability-2024.json) · [2026 offsets and complete observations](stability-2026.json)",
    ]
    write("reaches.md", rows)


def interval():
    rows = [
        "# How dependable were the uncertainty estimates?",
        "",
        "A nominal 80% band uses comparable errors whose target dates ended strictly before issue. Live delivery of the water readings is unknown. Wider bands can cover more temperatures by construction. The interval score therefore adds ten times the distance outside the limits to the full width. Lower scores are better. Observations below or above a band are counted separately in the detailed files.",
        "",
        "Year | Reach | Horizon | Eligible pairs | Point pairs | Coverage holding | Coverage using trial | Trial width | Trial score | Passed",
        "---|---|---|---:|---:|---:|---:|---:|---:|---",
    ]
    exposure_rows = []
    for y in CHALLENGE:
        risk = read(f"range-{y}.json")
        for name, r in risk.items():
            if "spring" in name:
                continue
            method = PRIMARY[name.split("-")[-1]]
            for horizon in ("all", "week2", "day14"):
                item = r[horizon]
                prefix = (
                    f"{y} | {name} | {horizon} | {item['paired']} | {item['available']}"
                )
                if not item["paired"]:
                    rows.append(prefix + " | — | — | — | — | no support")
                    continue
                q = item["methods"][method]
                rows.append(
                    prefix
                    + f" | {item['methods']['hold']['coverage']:.2%} | {q['coverage']:.2%} | {q['width']:.3f} | {q['score']:.3f} | "
                    + ("pass" if item["safe"] else "miss")
                )
        exposures = read(f"exposure-{y}.json")
        for name, r in exposures.items():
            for species, z in r.items():
                trial = PRIMARY["temp"]
                items = z["days"]
                count = z["weeks"]
                hm, cm = items["methods"]["hold"], items["methods"][trial]
                m = count.get("methods", {})
                a = f"{m['hold']['mae']:.3f} / {m[trial]['mae']:.3f}" if m else "—"
                exposure_rows.append(
                    f"{y} | {name} | {species} | {items['events']} / {items['n']} | {hm['miss']} / {cm['miss']} | {hm['false']} / {cm['false']} | {a}"
                )
    rows += [
        "",
        "Spring did not provide the prior errors needed for a day-14 band. Unsupported cases are absent from the coverage numerator and denominator. [2024 details](range-2024.json) · [2026 details](range-2026.json)",
        "",
        "## Days outside a project temperature range",
        "",
        "Each cell after the observed days shows the hold and then the locked thermal prediction. The final column shows the mean absolute error in the number of days outside the window per complete week. The white window is 9 to 24°C and the green window 11.9 to 21.9°C. Both include their endpoints. The suffix 1 or 2 identifies the forecast week. Neither range identifies where fish were present.",
        "",
        "Year | Reach | Window and week | Observed outside / days | Missed days | False alarms | Weekly count error",
        "---|---|---|---:|---:|---:|---:",
    ] + exposure_rows
    rows += [
        "",
        "The full files separate directions of error, all three controls and sensitivity beyond 0.5°C from either threshold. [2024 temperatures](exposure-2024.json) · [2026 temperatures](exposure-2026.json)",
    ]
    write("intervals.md", rows)


def aggregate():
    total = {}
    yrs = CHALLENGE
    stats = {y: read(f"scores-{y}.json") for y in yrs}
    limits = {y: read(f"range-{y}.json") for y in yrs}
    for kind, method in PRIMARY.items():
        result = total[kind] = {}
        for year in (*yrs, "combined"):
            period = yrs if year == "combined" else (year,)
            data = result[str(year)] = {}
            cases = [
                (y, k, v)
                for y in period
                for k, v in stats[y]["main"].items()
                if k.endswith(kind)
            ]
            nominal = data["points"] = {
                "panels": len(cases),
                "passed": sum(v["models"][method]["passed"] for y, k, v in cases),
                "possible": sum(v["possible"] for y, k, v in cases),
                "supported": sum(v["supported"] for y, k, v in cases),
                "offsets": {
                    condition: sum(
                        stats[y][condition][k]["models"][method]["passed"]
                        for y, k, _ in cases
                    )
                    for condition in ("embargo", "civil", "cold", "warm")
                },
            }
            for m in (*CONTROLS, method, *OTHER[kind]):
                z = nominal[m] = {}
                for horizon in ("all", "week2", "day14"):
                    vals = [
                        v["models"][m][horizon]
                        for _, _, v in cases
                        if v["models"][m][horizon]
                    ]
                    n = sum(v["n"] for v in vals)
                    z[horizon] = {
                        "n": n,
                        "mae": sum(v["n"] * v["mae"] for v in vals) / n,
                        "rmse": (sum(v["n"] * v["rmse"] ** 2 for v in vals) / n) ** 0.5,
                    }
            controls = nominal["against"] = {}
            for m in CONTROLS:
                comparisons = [
                    (v["models"][method]["last"][j], a)
                    for y, k, v in cases
                    for j, a in v["models"][m]["last"].items()
                    if a
                ]
                controls[m] = {
                    "mean_gains": sum(
                        v["models"][method]["all"]["rmse"]
                        < v["models"][m]["all"]["rmse"]
                        for y, k, v in cases
                    ),
                    "last_supported": len(comparisons),
                    "last_gains": sum(a["rmse"] < b["rmse"] for a, b in comparisons),
                }
            eligible = data["intervals"] = {}
            all_ranges = [limits[y][k] for y, k, v in cases if k.startswith("summer-")]
            blocks = [
                q["methods"][method]
                for z in all_ranges
                for label, q in z.items()
                if label.startswith("block-") and q["paired"] >= 100
            ]
            eligible["blocks"] = {
                "eligible": len(blocks),
                "bad": sum(v["coverage"] < 0.7 for v in blocks),
                "worst": min((v["coverage"] for v in blocks), default=None),
            }
            for h in ("all", "week2", "day14"):
                rows = [q[h] for q in all_ranges if q[h]["paired"]]
                n = sum(v["paired"] for v in rows)
                report = eligible[h] = {
                    "n": n,
                    "possible": sum(q[h]["available"] for q in all_ranges),
                    "passed": sum(v["safe"] for v in rows),
                    "groups": len(rows),
                }
                for m in (*CONTROLS, method):
                    v = [q["methods"][m] for q in rows]
                    report[m] = (
                        {
                            k: sum(a["n"] * a[k] for a in v) / n
                            for k in ("coverage", "score", "width")
                        }
                        if n
                        else None
                    )
    data = total["thermal_indicators"] = {}
    for species in ("green", "white"):
        rows = [
            v
            for y in yrs
            for q in read(f"exposure-{y}.json").values()
            for k, v in q.items()
            if k.startswith(species)
        ]
        out = data[species] = {"panels": len(rows)}
        for group in ("days", "weeks", "far"):
            cases = [v[group] for v in rows if v[group]["n"]]
            n = sum(r["n"] for r in cases)
            z = out[group] = {
                "n": n,
                "passed": sum(v["safe"] for v in cases),
                "supported": len(cases),
            }
            if group != "weeks":
                z["events"] = sum(v["events"] for v in cases)
            for m in (*CONTROLS, PRIMARY["temp"]):
                if group == "weeks":
                    z[m] = {
                        k: sum(v["n"] * v["methods"][m][k] for v in cases) / n
                        for k in ("mae", "brier")
                    }
                else:
                    z[m] = {
                        k: sum(v["methods"][m][k] for v in cases)
                        for k in ("miss", "false")
                    }
    save("challenge-comparison.json", total)


if __name__ == "__main__":
    trials()
    reaches()
    interval()
    aggregate()
