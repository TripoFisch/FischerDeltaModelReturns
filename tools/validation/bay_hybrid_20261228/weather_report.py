"""Report all candidate checks and magnitude on fixed weather calendars."""

import numpy as np
from air_exchange import read
from noaa_air import HERE


def summary():
    data = read("air-choice.json")
    out = [
        "# Weather and Delta temperature",
        "",
        "Can we improve a two-week water forecast with the air forecast that was available before it began? We looked at twelve stations. The reference already allows for sunlight, recent water temperatures and season. The experiment adds the first five days of weather and lets its effect fade as water turns over. River and interior Delta readings are scored separately.",
        "",
        "The weather source is the [NOAA GEFS archive](https://registry.opendata.aws/noaa-gefs/). We used the control member from 12 UTC on the preceding day, twenty hours before the water forecast. At 38.05° N, 121.60° W, three air temperatures per day were interpolated from a half-degree grid. The average is a proxy for a day, with no overnight minimum. Forecast hours 6, 12 and 18 give the starting proxy. We use those same phases on subsequent days. Our clock check requires the archived index and message to have been posted by issue. Actual receipt and later changes to the water records are unknown. The exercise reconstructs conditions by observation time.",
        "",
        "We paired 335 of 337 days in 2021 and 337 of 337 in 2022 with complete air inputs for fitting, subject to each thermometer's coverage. At ten stations we could fit water response. Two stations, FPT and BDL, retain the earlier prediction. A flagged or sparse reading also keeps the guarded estimate. The weather test adds no competitor forecast for water temperature. The simple hold keeps the last water reading unchanged.",
        "",
        "## Which changes held up?",
        "",
        "Each check covers one season and one group of stations. Success requires smaller root mean squared error (RMSE) and mean absolute error over all fourteen days and again in week two, no increase in day 14 RMSE or the whole-period 90th percentile miss, and no station losing more than 5% in overall RMSE. All figures compare daily water means in °C on the same paired hours, at least eighteen per day.",
        "",
        "First we scored eleven weather forecasts per season, every fourteen days starting July 1. The mean change gives equal weight to the six season and group combinations. Lower is better. We chose a method by the [fixed comparison](air-choice.json) before using the ten interleaved starts per season. These starts have different forecasts but many of the same verification days. September 26, 2024 was a separate diagnostic throughout.",
        "",
        "Method | Weather days | Checks passed | Mean RMSE change",
        "---|---:|---:|---:",
    ]
    names = [
        "Change from the first air day",
        "Change from the first air day",
        "Three-day reference",
        "Three-day reference",
        "Seven-day reference",
        "Seven-day reference",
        "Air forcing alone",
        "Air forcing alone",
        "Replace seasonal evolution",
        "Replace seasonal evolution",
        "Average the two forecasts",
        "Average the two forecasts",
    ]
    for i, (key, r) in enumerate(data["results"].items()):
        out.append(
            f"{names[i]} | {5 if i % 2 == 0 else 14} | {r['passes']}/6 | {r['mean']:+.2%}"
        )
    return out


def additions():
    out = [
        "",
        "## A second set of dates exposed two problems",
        "",
        "Only the five-day average of the original and weather-driven prediction passed the first six checks. On the other calendar the 2026 river day 14 RMSE rose from 1.218 to 1.233°C. At Old River at Highway 4, overall RMSE on those starts rose from 0.792 to 0.872°C. August 5 was the largest contributor there. Omitting that start still leaves a 0.009°C increase. [Every start is included](queue-audit.json). We have no evidence that the Old River readings were faulty.",
        "",
        "We tested a lagged air proxy for arriving water, a fit without the delay on identical training days, a pulse without changing the water background, and two ways of losing the initial weather effect. The lag is an assumed range of travel times. We did not measure the temperature or source of each arriving parcel.",
        "",
        "Alternative | Original checks | Other checks | Mean RMSE change across both",
        "---|---:|---:|---:",
    ]
    d = [read("queue-" + k + ".json") for k in ("starts", "other")]
    names = dict(
        half5="Original five-day blend",
        paired="Matched training days without delay",
        queue="Previous three days as a transport proxy",
        pulse="Half pulse only",
        decay="Fade with water memory from the start",
        fade="Start fading after day five",
    )
    for k, label in names.items():
        n = []
        rel = []
        for item in d:
            group = [v for k1, v in item.items() if not k1.startswith("event")]
            n.append(sum(v["checks"][k]["safe"] for v in group))
            for v in group:
                r = v["stats"]["whole"]
                rel.append(r[k]["rmse"] / r["seasonal"]["rmse"] - 1.0)
        out.append(f"{label} | {n[0]}/6 | {n[1]}/6 | {np.mean(rel):+.2%}")
        print(k, n, round(np.mean(rel), 6))
    out += [
        "",
        "We [fixed the method](weather-choice.json) after these checks. The weather adjustment is half the difference between a heat balance and the seasonal answer, multiplied by the historical daily heat retention raised to the forecast lead in days. The heat balance uses recent water temperature, the seasonal trend, hourly cycles and air departures from the seasonal air curve. Only the first five days supply new heat. The stored effect decays through day fourteen.",
        "",
    ]
    r = d[0]["event-interior"]["stats"]["whole"]
    out.append(
        f"On the September 26, 2024 warm episode the interior error was {r['seasonal']['rmse']:.3f}°C with the seasonal reference, {r['half5']['rmse']:.3f}°C with the original blend and {r['decay']['rmse']:.3f}°C with the modified one. This event was identified in advance from a previous miss. It was kept out of selection."
    )
    return out


def daily():
    scores = read("weather-daily.json")
    d = scores["results"]
    out = [
        "",
        "## All scheduled mornings",
        "",
        "We scored the additional forecast vintages separately before combining them with earlier dates. All 142 possible daily starts per season begin at 08 UTC, July 1 through November 19. Starts overlap. A single warm spell can affect several forecasts. The additional origins share observations with the development dates. No independent season is claimed. [Download the numerical checks](weather-daily.json).",
        "",
        "Calendar | Year and group | Available starts | Station-days | Hold | Solar | Seasonal | Weather | Week 2 change | Day 14 change | Largest site change | Pass",
        "---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---",
    ]
    for label in ("new", "all"):
        for k, v in d.items():
            if not k.endswith(label):
                continue
            group = k.removesuffix("-" + label)
            r = v["stats"]
            x = r["whole"]
            check = v["checks"]["decay"]
            errors = " | ".join(
                f"{x[q]['rmse']:.3f}" for q in ("hold", "solar", "seasonal", "decay")
            )

            def delta(p):
                return r[p]["decay"]["rmse"] - r[p]["seasonal"]["rmse"]

            loss, s = check["worst"]
            ok = "Yes" if check["safe"] else "No"
            out.append(
                f"{label.title()} | {group} | {v['complete']}/{v['scheduled']} | {x['decay']['n']:,} | {errors} | {delta('week2'):+.4f} | {delta('day14'):+.4f} | {s} {loss:+.2%} | {ok}"
            )
    for kind in ("rivers", "interior"):
        out += [
            "",
            f"### {kind.title()} · All three seasons",
            "",
            "Lead | Station-days | Hold RMSE | Solar RMSE | Seasonal RMSE | Weather RMSE | Weather mean absolute error | Weather bias | 90th percentile miss",
            "---|---:|---:|---:|---:|---:|---:|---:|---:",
        ]
        rows = []
        for y in (2023, 2024, 2026):
            raw = read(f"air-outcomes-{y}-{kind}.json")
            rows.extend(
                np.array([a or [np.nan] * 4 for a in z["errors"]])
                for v in raw
                for z in v["series"].values()
            )
        series = np.array(rows)
        for day in ["All", *range(1, 15)]:
            x = series.reshape(-1, 4) if day == "All" else series[:, day - 1]
            x = x[np.isfinite(x).all(1)]
            last = x[:, -1]
            rms = " | ".join(f"{e:.3f}" for e in np.mean(x * x, axis=0) ** 0.5)
            out.append(
                f"{day} | {len(x):,} | {rms} | {np.mean(abs(last)):.3f} | {np.mean(last):+.3f} | {np.quantile(abs(last), 0.9):.3f}"
            )
            if day in ("All", 14):
                print(kind, day, out[-1])
    return out


def biology():
    d = read("weather-daily.json")["results"]
    out = [
        "",
        "## Where the fish temperature tests changed",
        "",
        "Each entry shows the two counts for seasonal and weather forecasts. Misses are measured days inside the temperature range that we called outside. False inclusions are the reverse. The two ranges are project indicators only. This does not predict the presence, behavior or catch of a fish. The last two columns repeat the comparison with days within half a degree of either edge excluded. We keep those readings in overall scores.",
        "",
        "Season and group | Period | Indicator | Misses | False inclusions | Misses away from edge | False inclusions away from edge",
        "---|---|---|---:|---:|---:|---:",
    ]
    total = {}
    for k, v in d.items():
        if not k.endswith("-all"):
            continue
        for period, species in v["fish"].items():
            for name, q in species.items():
                cells = []
                for label in ("raw", "away"):
                    bucket = total.setdefault(label, [])
                    a = q[label]["rows"]
                    changes = []
                    for metric in ("missed", "false"):
                        u, z = [a[p][metric] for p in ("seasonal", "decay")]
                        changes.append(z - u)
                        cells.append(f"{u} → {z}")
                    bucket.append(changes)
                lo, hi = q["raw"]["interval"]
                out.append(
                    " | ".join(
                        [
                            k[:-4],
                            {
                                "first": "Week 1",
                                "second": "Week 2",
                                "14": "Day 14",
                                "all": "All",
                            }[period],
                            f"{name.title()} {lo}–{hi}°C",
                            *cells,
                        ]
                    )
                )
    for label, a in total.items():
        print(label, len(a), sum(max(t) <= 0 for t in a), sum(max(t) > 0 for t in a))
    out += [
        "",
        "[Seasonal baseline](thermal.md) · [Limits of the historical intervals](ranges.md) · [Reproduction](reproduce.md)",
    ]
    return out


if __name__ == "__main__":
    (HERE / "weather.md").write_text(
        "\n".join(summary() + additions() + daily() + biology()) + "\n"
    )
