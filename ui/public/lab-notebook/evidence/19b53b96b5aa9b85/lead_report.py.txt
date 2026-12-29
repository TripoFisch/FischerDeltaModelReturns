"""Effects of forecast reach, geographical support and daily observations."""

import numpy as np
from air_exchange import read, HERE


def extended():
    r = read("weather-fortnight.json")
    data = r["groups"]
    print(
        "clocks",
        [(k, x["starts"]) for k, x in data.items() if k.endswith("-rivers-new")],
    )
    out = [
        "# Which hours, places and forecast days improved?",
        "",
        "## Does it help to keep using weather beyond day five?",
        "",
        "Every method estimates 14 days of water temperature. The short method uses archived air through day five and lets the stored heat decay afterward. Alternatives supply later daily weather directly, smooth it over three days, or discount it using the air persistence measured in 2021 and 2022. Two others use the previous issue as a second opinion for the same future day. One keeps their common signed part. The other averages them. Those methods have no new input on day fourteen because the earlier forecast only reaches the previous day. The first start of each season keeps the short result for both.",
        "",
        "The calendar contains the original 64 starts and 362 additional starts. All cases are historical reconstructions. Averages below give each year and water group equal weight. In the table, negative percentages mean less error than the five-day weather input. The check count includes the six full sets and the six corresponding sets with the development dates excluded. Those sets overlap.",
        "",
        "Later input | Full window | Second week | Day fourteen | Checks passed",
        "---|---:|---:|---:|---:",
    ]
    for k, label in zip(
        ("direct", "smooth", "discount", "common", "successive"),
        (
            "Direct",
            "Three-day mean",
            "Discounted",
            "Agreeing portion",
            "Two-issue average",
        ),
        strict=True,
    ):
        changes = []
        for p in ("whole", "week2", "day14"):
            vals = [z["scores"][p] for key, z in data.items() if key.endswith("-all")]
            changes.append(
                np.mean([v[k]["rmse"] / v["short"]["rmse"] - 1 for v in vals])
            )
        n = sum(all(x["safe"] for x in v["checks"][k].values()) for v in data.values())
        out.append(
            f"{label} | " + " | ".join(f"{v:+.3%}" for v in changes) + f" | {n}/12"
        )
    out += [
        "",
        "[Lead-by-lead checks, station outcomes and air persistence](weather-fortnight.json) · [Short weather calculations](weather.md)",
    ]
    return out


def spots():
    out = [
        "",
        "## Where did the air input come from?",
        "",
        "The original point is an interpolation of the four corners at 38° and 38.5° north by 122° and 121.5° west. Each corner includes the same forecast times. We tried fitting the relative exposure of each thermometer to those four air series, averaging north and south first, using their uniform average, and blending the four-corner fit with the original. The water memory and air gains were fitted only to earlier daily changes. These long and short weather inputs use the same weather archive.",
        "",
        "The strongest corner agreed across 2021 and 2022 in eight of ten cases. A common grid point can describe many stations without being the origin of the water. None of these alternatives passed all six checks, so the original interpolation remains in the optional model.",
        "",
        "[All geographic results](spatial-scores.json) · [Earlier fits](spatial-fits.json) · [Grid support](native-air.json)",
    ]
    return out


def extremes():
    d = read("weather-hourly.json")
    out = [
        "",
        "## Complete days and partial days",
        "",
        "Daily mean accuracy can conceal errors in the daily high or low. This comparison uses all 24 hourly readings on 57,246 station-days. Each pair goes from the seasonal forecast to the five-day weather method. These are RMSE in °C except for the last column, which shows median absolute timing error in hours. We use the mean time of tied highs.",
        "",
        "Year | Group | Window | Days | Hourly | High | Low | Timing",
        "---|---|---|---:|---:|---:|---:|---:",
    ]
    for y, r in d.items():
        for group, s in r["groups"].items():
            for label in ("whole", "week2", "last"):
                m = s[label]["models"]
                z = [
                    f"{m['seasonal'][k]:.3f} → {m['decay'][k]:.3f}"
                    for k in ("hourly", "high", "low", "timing")
                ]
                out.append(
                    f"{y} | {group} | {label} | {s[label]['n']:,} | " + " | ".join(z)
                )
    out += [
        "",
        "Every panel improved hourly temperature and the magnitude of both extremes. Median timing did not change. In the separate 9,426 station-days with 18 to 23 readings, using the full issued daily mean versus matching observed hours led to the same sign of change in all 36 station-years. Neither method can tell us what the missing instruments would have reported.",
        "",
        "For hours inside a temperature range we required no increase in false inclusions, misses or count error against seasonal, and no larger count error than applying the forecast daily mean to every hour. Only 6 of 18 white and 11 of 18 green indicator comparisons met all these checks.",
        "",
        "[Hourly support, stations and temperature indicators](weather-hourly.json) · [Weeks in range](weeks.md)",
    ]
    return out


if __name__ == "__main__":
    (HERE / "weather-leads.md").write_text(
        "\n".join(extended() + spots() + extremes()) + "\n"
    )
