"""Print pooled RMSE over measurements, not a mean of calendar scores."""

import numpy as np
from weather_reproduce import read, HERE


def report():
    earlier = read("weather-daily.json")["results"]
    data = read("weather-fortnight.json")["groups"]
    checks = read("full-thermal.json")
    text = [
        "# Does longer weather improve the 14-day water forecast?",
        "",
        "**Yes on average for the dates tested.** In summer and autumn it helped both the daily averages and the daily highs and lows. In an earlier spring test it improved average errors in both areas and slightly worsened river error on day fourteen. We have kept both methods available locally. There is no automatic operational change.",
        "",
        "## Against thermometers in July through November",
        "",
        "All numbers are daily water temperature RMSE in °C, weighted by the number of paired station-days. A forecast day needs at least eighteen paired hours. The 426 daily starts share observations. One large weather event can affect many forecasts. The Day 14 column in a weather series is still calculated from the original issue. No subsequent observed air temperatures are fed back.",
        "",
        "Hold keeps the latest temperature. The seasonal method blends recent water, sunlight, tidal cycles and a multiyear normal. Both weather methods use the archived GEFS control issued 20 hours earlier. They have identical forecasts for the first five days. **Short** stops adding air forcing then and retains some heat. **Extended** adds departures from normal through day fourteen, using the trailing three-day mean from day six. The effect of weather diminishes with forecast lead.",
        "",
        "Area | Window | Station-days | Hold | Seasonal | Short | Extended | Discounted alternative",
        "---|---|---:|---:|---:|---:|---:|---:",
    ]
    for area in ("rivers", "interior"):
        keys = [k for k in data if k.endswith(area + "-all")]
        for b, label in (
            ("whole", "All days"),
            ("week2", "Week 2"),
            ("day14", "Day 14"),
        ):
            cases = [
                dict(data[k]["scores"][b], hold=earlier[k]["stats"][b]["hold"])
                for k in keys
            ]
            weights = [v["short"]["n"] for v in cases]
            assert all(
                all(z["n"] == m for z in a.values())
                for a, m in zip(cases, weights, strict=True)
            )
            rms = [
                np.sqrt(
                    np.average([v[name]["rmse"] ** 2 for v in cases], weights=weights)
                )
                for name in ("hold", "seasonal", "short", "smooth", "discount")
            ]
            text.append(
                f"{area.title()} | {label} | {sum(weights):,} | "
                + " | ".join(f"{v:.4f}" for v in rms)
            )
    text += [
        "",
        "## An earlier season",
        "",
        "We chose the three-day mean before loading earlier weather. The 22 daily starts from May 26 through June 16 in 2026 have no targets in common with the July forecasts. They cover one short weather sequence. The discounted result below was examined after the spring result was known.",
        "",
        text[10],
        text[11],
    ]
    spring = read("spring-thermal.json")["groups"]
    other = read("spring-alternatives.json")
    for area, row in spring.items():
        for lead, label in (
            ("whole", "All days"),
            ("week2", "Week 2"),
            ("day14", "Day 14"),
        ):
            v = row["scores"][lead]
            trial = other[area]["discount"]["scores"][lead]["smooth"]
            n = trial["n"]
            assert all(u["n"] == n for u in v.values())
            text.append(
                f"{area.title()} | {label} | {n:,} | "
                + " | ".join(
                    f"{u['rmse']:.4f}"
                    for u in [v[x] for x in ("hold", "seasonal", "short", "smooth")]
                    + [trial]
                )
            )
    p = spring["rivers"]["scores"]["whole"]
    text += [
        "",
        f"The extended method also increased the 90th percentile of absolute river error from {p['short']['p90']:.4f} to {p['smooth']['p90']:.4f}°C. This fails the [spring test](delta-air-spring-plan.md). The [follow-up](spring-alternatives.json) tried the other four alternatives on those same dates. Only discounting cleared both areas. Leaving out one start at a time, discounting passed the river checks against Short in 21 of 22 cases and smoothing passed in 2. These checks share targets. They do not give 22 independent confirmations.",
        "",
        f"Discounting multiplies the daily departure of forecast air temperature from its seasonal norm by {read('weather-fortnight.json')['correlation']:.4f} once for each day beyond five. This is the lag-one correlation of earlier air departures, estimated in 2021 and 2022. It measures persistence of the air signal, not the skill of a weather forecast. The [follow-up spring tests](may.md) evaluated 2023 and 2024. The discounted method lost to seasonal on day 14 in 2023.",
        "",
        "## Safeguards and limits",
        "",
        f"The [optional implementation](../notebook_source_snapshots/7b54fa07731ad2cc/weather_memory.py.txt) matched the reconstruction over {sum(v['n'] for v in checks.values()) * 336:,} forecast hours within {max(v['maximum'] for v in checks.values()):.2g}°C. The first five days stayed identical. With the starting water readings raised by 0.3°C, 2026 river error on day fourteen rose slightly against Short. Shifting a reading is a sensitivity check. It does not establish the instrument's true accuracy.",
        "",
        "The [12 summer and autumn uncertainty checks](full-thermal.json) improved width and interval score. Coverage of the nominal 80% range was 75.23 to 84.49%. These results are pooled across sites. Only 29 of 48 thermal indicator comparisons protected both misses and false alarms, or 40 after excluding readings within half a degree of a threshold. The unfiltered result governs. Keep fish warnings unchanged.",
        "",
        "See the [weather source and lead times](weather-leads.md), [daily errors](weather-fortnight.json), [frozen spring choice](spring-choice.json) and [spring errors](spring-thermal.json). The [earlier report](weather.md), [uncertainty analysis](weather-risk.md) and [weekly exposure](weeks.md) concern the shorter method. Archive issue times are available for [NOAA GEFS](https://registry.opendata.aws/noaa-gefs/). Water gauge receipt times are missing. These are retrospective tests by measurement time, with no matched outside temperature forecast.",
    ]
    (HERE / "long-weather.md").write_text("\n".join(text) + "\n")


if __name__ == "__main__":
    report()
