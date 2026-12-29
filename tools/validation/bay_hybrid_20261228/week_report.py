"""Read the paired weekly summaries without pooling different denominators."""

from weather_reproduce import read, HERE
from weekly_exposure import BANDS, BASE, MODES


def run():
    d = read("weekly-exposure.json")
    dec = read("weekly-decisions.json")
    out = [
        "# How much of a week was in the temperature range?",
        "",
        "One case is one station and one seven-day period from a particular forecast. We require seven daily means with at least 18 thermometer readings per day. The prediction always uses the full 24 hours. A day outside the range is an excursion in this report. These are project temperature indicators. They say nothing directly about fish abundance, safe conditions or a likely catch.",
        "",
        "The 426 starts supply up to 10,224 station-weeks. Complete observations and predictions support 9,111. Of those, 6,873 also have enough prior weeks to estimate the forecast error distribution at the same lead. A new start can share up to six days with the previous start. Nearby stations see much of the same weather.",
        "",
        "## How far off was the number of days?",
        "",
        "The first table uses every complete week. Mean absolute count error is in days. The probability score is the average squared difference between the predicted chance of at least one excursion and whether it happened. Smaller is better. A deterministic answer gives a chance of either zero or one.",
        "",
        "Indicator | Period | Weeks | Measured days inside | Hold error | Solar error | Seasonal error | Weather error | Seasonal probability score | Weather probability score",
        "---|---|---:|---:|---:|---:|---:|---:|---:|---:",
    ]
    for fish, (low, high) in BANDS.items():
        for w in ("1", "2"):
            rows = [r["allweeks"][fish] for k, r in d.items() if k.endswith("-" + w)]
            n = sum(r["n"] for r in rows)

            def avg(fn):
                return sum(fn(r) * r["n"] for r in rows) / n

            measured = avg(lambda r: r["actual"])
            e = [avg(lambda r: r["results"][k]["mae"]) for k in BASE]
            p = [avg(lambda r: r["results"][k]["brier"]) for k in BASE[2:]]
            out.append(
                f"{fish.title()} · {low}–{high}°C | Week {w} | {n:,} | {measured:.3f} | "
                + " | ".join(f"{v:.4f}" for v in e + p)
            )
    out += [
        "",
        "## Does it help to keep whole spells together?",
        "",
        "We used the last 56 possible weeks with the same lead whose targets had finished strictly before each forecast. We required at least 20 local and 60 pooled weeks. For reflection, we use both the original errors and their negatives, changing the sign of the whole sequence together. The independent alternative uses the identical daily probabilities but assumes each day is unrelated to the others. An equal mixture gives half the weight to the local history and half to the full regional history.",
        "",
        "These comparisons use the same eligible station-weeks in each row. A smaller probability error can accompany a larger count error. The last column counts gains over a local baseline that uses the earlier frequency of at least one excursion. A forecast should also be compared with the deterministic weather prediction.",
        "",
        "Indicator | Estimate | Expected count error | Probability score | Gains vs local frequency",
        "---|---|---:|---:|---:",
    ]
    methods = dict(
        reference="Previous local frequency",
        weather="Weather alone",
        pooled="Regional whole weeks",
        independent="Independent days",
        local="Local whole weeks",
        mixed="Regional and local mixture",
        signed="Regional without reflection",
    )
    for species in BANDS:
        rows = [s for k, s in dec["comparisons"].items() if k.endswith(species)]
        for k, label in methods.items():
            n = sum(r["n"] for r in rows)
            b = sum(r["prob"][k]["brier"] * r["n"] for r in rows) / n
            wins = sum(
                r["prob"][k]["brier"] < r["prob"]["reference"]["brier"] for r in rows
            )
            c = "—"
            if k in MODES:
                v = [r["paired"][species] for r in d.values()]
                c = f"{sum(row['n'] * row['results'][k]['mae'] for row in v) / n:.4f}"
            out.append(f"{species.title()} | {label} | {c} | {b:.4f} | {wins}/12")
    out += [
        "",
        "Using whole regional weeks improved probability error over independence in 22 of 24 comparisons. The gain also appeared on every one of the fourteen possible offsets for nonoverlapping starts in both temperature ranges. Daily errors often persist. Treating the days independently can overstate the chance of at least one excursion.",
        "",
        "The median of the regional duration distribution matched or improved both count metrics in 15 of 24 comparisons. Neither it nor any other test passed across the board. We keep the weather method for water research and leave the fish indicators unchanged.",
        "",
        "[Coverage, bias and rates by group](weekly-exposure.json) · [Probability bins and offsets](weekly-decisions.json) · [Paired temperatures](weather.md)",
    ]
    print(
        *[
            s
            for s in out
            if s.startswith(
                ("White", "Green", "white | Regional whole", "green | Regional whole")
            )
        ],
        sep="\n",
    )
    (HERE / "weeks.md").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    run()
