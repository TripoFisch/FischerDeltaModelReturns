"""Build readable tables from the exact gauge scores."""

import json
import sys

from history_scores import ARMS, DATES
from ledger import HERE
from score import PRIMARY, tally


def tables(data):
    text = [
        "# How the six Delta replays compared",
        "",
        "Each value is the root mean square error in µS/cm, a measure of how far the salt indicator was from the gauge. Smaller is better. Count only exact target times. The model had no post-issue access to the gauges for its initial corrections.",
        "",
        "The table starts with the last measured value. Original uses the paired Old River study start. West adds the regional False River and Dutch Slough readings at issue. Prior also carries their inferred effect into stored water over the previous tidal day. Each has a single mixed case and a split case. Only the station results at identical starts and leads are comparable.",
        "",
        "These are conditional historical simulations. Times in the tables are hours since issue. August 19 and October 18 were tested after fixing the initial split. November 19 stops at hour 332. Its sparse final samples do not cover a complete fourteenth day. A dash denotes missing support. Fewer than 24 readings do not count in the totals.",
        "",
    ]
    dates = sorted(
        DATES,
        key=lambda k: json.loads((HERE / (k + "-reference.json")).read_bytes())[
            "issue"
        ],
    )
    labels = {
        "aug19": "Aug 19",
        "sep03": "Sep 3",
        "oct03": "Oct 3",
        "oct18": "Oct 18",
        "nov02": "Nov 2",
        "nov19": "Nov 19",
    }
    full = data[dates[0]]["whole"]
    names = list(full)
    held = names[2:10]
    assert held == json.loads((HERE / "aug19-inputs.json").read_bytes())["held_out"]

    def table_header(what):
        text.extend(
            [
                "",
                f"| {what} | Readings | Hold | Original | Split | West | West split | Prior | Prior split |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
            ]
        )

    def row(tag, r):
        def val(x):
            return f"{x['rmse']:.2f}" if x else "–"

        text.append(
            f"| {tag} | {r['n']} | "
            + " | ".join(val(r[k]) for k in ("hold", *ARMS))
            + " |"
        )

    for section, title in (
        (held, "Eight gauges excluded from the starting corrections"),
        (names, "All 43 gauges, including initialization sites"),
    ):
        text.extend(
            [
                "## " + title,
                "",
                "Cells show how often a run beat holding the last reading within six hours of issue. Counts describe gauge and start pairs. They are correlated, and include only supported comparisons.",
                "",
                "| Start | Eligible | Original | Split | West | West split | Prior | Prior split |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        totals = [0] * 7
        for case in dates:
            subset = {n: data[case]["whole"][n] for n in section}
            count = [tally(subset, k, "hold") for k in ARMS]
            line = [count[0][2]] + [v[0] for v in count]
            totals = [a + b for a, b in zip(totals, line, strict=True)]
            text.append("| " + labels[case] + " | " + " | ".join(map(str, line)) + " |")
        text.extend(["| Total | " + " | ".join(map(str, totals)) + " |", ""])
        print(title, totals)
    for site in PRIMARY:
        text.extend(
            [
                "## " + site,
                "",
                "All leads include hours 0 to 336 where available. Week two covers hours 168 to 336.",
            ]
        )
        table_header("Start and lead")
        for case in dates:
            for band, lead in [
                ("whole", "all"),
                ("d1-2", "days 1-2"),
                ("week2", "week two"),
                ("d14", "day 14"),
            ]:
                row(labels[case] + ", " + lead, data[case][band][site])
        text.append("")
    for case in dates:
        text.extend(
            [
                "## " + labels[case] + " by station",
                "",
                "Stars identify the eight gauges held out from the starting corrections. Other rows include gauges used to estimate initial conditions. OH4 is Highway 4 and VCU is Victoria Canal.",
            ]
        )
        table_header("Gauge")
        for name in names:
            row(name + (" ★" if name in held else ""), data[case]["whole"][name])
        text.append("")
    return "\n".join(text)


if __name__ == "__main__":
    value = tables(json.loads((HERE / "history-scores.json").read_bytes()))
    path = HERE / "matched.md"
    if "--check" in sys.argv:
        assert path.read_text() == value
    else:
        path.write_text(value)
