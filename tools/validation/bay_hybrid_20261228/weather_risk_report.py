"""Aggregate evidence without suppressing an adverse fortnight."""

from air_exchange import read, HERE


def report():
    x = read("weather-stress.json")
    z = read("weather-bands.json")
    out = [
        "# Weather uncertainty across seasons and events",
        "",
        "We added and subtracted 0.3°C from water temperatures available at issue and from the corresponding baseline forecasts. The comparison readings stayed fixed. Both shifts passed all six temperature comparisons against the similarly shifted seasonal prediction. This is a stress test of a possible offset. We do not know the offset at each thermometer.",
        "",
        "The nominal 80% ranges use only previously completed dates with that lead. The reference uses the seasonal forecast and the original interval method. The candidate applies the same rule around the weather prediction. The interval score adds the width to ten times the distance outside the range, averaged over forecasts. Smaller values are better. Probability scores compare the estimated probability of a daily temperature within one of the two indicator ranges against the measured outcome using mean squared probability error.",
        "",
        "Group | Period | Station-days | Coverage | Width °C | Score °C | White score | Green score",
        "---|---|---:|---:|---:|---:|---:|---:",
    ]
    for k, v in x.items():
        for when in ("all", "week2"):
            a, b = [v["intervals"][p][when] for p in ("seasonal", "decay")]
            assert a["n"] == b["n"]
            joined = " | ".join(
                f"{a[m]:.4f} → {b[m]:.4f}" for m in ("width", "score", "white", "green")
            )
            out.append(
                f"{k} | {when} | {a['n']:,} | {a['coverage']:.2%} → {b['coverage']:.2%} | {joined}"
            )
    out += [
        "",
        "## Shared shocks",
        "",
        "The four alternatives change how much evidence a day contributes or how two histories are combined. The first two adjust the finite sample correction using the number of distinct dates, with equal weight per day or per reading. The last two use a mixture of two error distributions or the quadratic mean of the two widths. The event columns are blocks of fourteen consecutive start dates. Lower and upper misses refer to the observed temperature. A block needs at least 100 paired station-days.",
        "",
        "Method | Aggregate checks | Probability gains | Coverage span | Worst block | Low misses | High misses | Sep 23 – Oct 6, 2024 interior",
        "---|---:|---:|---:|---|---:|---:|---:",
    ]

    for k, label in zip(
        ("weather", "date", "count", "mixture", "energy"),
        ("Weather", "Equal dates", "Date count", "Mixture", "Power"),
        strict=True,
    ):
        candidates = [v[k][w] for v in z.values() for w in ("all", "week2")]
        counts = [v["coverage"] for v in candidates]
        c, year, block = min(
            (v["coverage"], y, n)
            for y, r in z.items()
            for n, v in r[k].items()
            if n.isnumeric() and v["n"] >= 100
        )
        b = z[year][k][block]
        assert (year, block) == ("2026-interior", "2")
        out.append(
            f"{label} | {sum(v['pass'] for v in candidates)}/12 | {sum(v['wins'] for v in candidates)}/24 | {min(counts):.2%} – {max(counts):.2%} | {c:.2%} | {b['low']} | {b['high']} | {z['2024-interior'][k]['6']['coverage']:.2%}"
        )
    out += [
        "",
        "All five had their weakest eligible block inside the Delta for the July 29 to August 11, 2026 starts. The weather range missed below its lower edge 512 times and above its upper edge 59 times among 1,043 overlapping station-days. This suggests a common cooling miss. It cannot identify the cause.",
        "",
        "**Decision** — Retain the new weather point estimate for research. No new interval met all twelve tests. Do not reuse the earlier seasonal widths as if they had been calibrated for the new estimate. Keep the biological indicators unchanged.",
        "",
        "[Earlier intervals](ranges.md) · [Stress tests](weather-stress.json) · [Block results](weather-bands.json) · [Weather predictions](weather.md)",
    ]
    (HERE / "weather-risk.md").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    report()
