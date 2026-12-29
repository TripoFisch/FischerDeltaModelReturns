"""One place to see both competitor margins and observed errors for every station."""

import numpy as np
from margin_tables import HERE, SHORT, EMM, BANDS, read


def describe(label, name):
    pairs = read(HERE / (label + "-paired.json"))["pairs"]
    scores = read(HERE / (label + "-scores.json"))
    a = [
        "# Delta conductivity · local restart test",
        "",
        "The candidate here is **"
        + name
        + "**. See the [study decision](README.md) for its stress tests and adoption status. The [starting benchmark](matched.md) retains the previous Sturgeon analysis. Conductivity is an indicator of dissolved salt. All errors are relative to measurements, in µS/cm. Smaller root mean squared error (RMSE) is better.",
        "",
        "## At the same sites as DSM2 QUAL",
        "",
        "These three replays have historical external inputs and different starting analyses. They measure reconstructing the same dates. No operational lead time is inferred. Each station-start counts once. The five-station comparison excludes Port Chicago and Prisoners Point, where map support is in doubt. Emmaton has different support and is scored separately.",
        "",
        "Lead | Sites | Sturgeon wins | Previous RMSE | Trial RMSE | QUAL RMSE | Hold RMSE | Typical win | Typical loss",
        "---|---:|---:|---:|---:|---:|---:|---:|---:",
    ]
    for band, title in BANDS.items():
        for count in (5, 7):
            r = [
                v
                for c in pairs.values()
                for n, v in c[band].items()
                if n != EMM
                and (count == 7 or SHORT[n] not in ("Port Chicago", "Prisoners Point"))
            ]
            assert len(r) == count * 3
            prev, trial, other, hold = [
                np.array([v[k]["rmse"] for v in r])
                for k in ("prior", name, "qual", "hold")
            ]
            gain = 100 * (other - trial) / other
            a.append(
                f"{title} | {count} | {sum(gain > 0)}/{len(gain)} | {prev.mean():,.2f} | {trial.mean():,.2f} | {other.mean():,.2f} | {hold.mean():,.2f} | {np.median(gain[gain > 0]):.2f}% | {-np.median(gain[gain < 0]):.2f}%"
            )
    a.extend(
        [
            "",
            "Typical margins are median percentage differences among the wins or losses. In the table below positive margins favor the trial. A positive bias means it predicted too much salt.",
            "",
            "Site | Lead | Start | Previous | Trial | Bias | QUAL | Hold | Margin vs QUAL | Margin vs hold",
            "---|---|---|---:|---:|---:|---:|---:|---:|---:",
        ]
    )
    for n, place in SHORT.items():
        if n == EMM:
            continue
        for band, title in BANDS.items():
            for c, value in pairs.items():
                v = value[band][n]
                x, q, h = [v[k]["rmse"] for k in (name, "qual", "hold")]
                a.append(
                    f"{place} | {title} | {c} | {v['prior']['rmse']:,.2f} | {x:,.2f} | {v[name]['bias']:+,.2f} | {q:,.2f} | {h:,.2f} | {q - x:+,.2f} | {h - x:+,.2f}"
                )
    a.extend(
        [
            "",
            "## How far off was the trial across the Delta?",
            "",
            "These six historical starts cover August 19, September 3, October 3 and 18 and November 2 and 19. The last has 332 hours, the rest 336. Each station needs 24 readings within the window. Means here give each eligible date equal weight. The hold repeats the last observation. Two eligible records lack a hold. Only common records enter the win count. Eight stations were kept out of the starting analysis. A positive change in error is worse.",
            "",
            "Station | Use in analysis | Starts | Previous | Trial | Bias | Change | Hold wins by trial | Week two | Last day",
            "---|---|---:|---:|---:|---:|---:|---:|---:|---:",
        ]
    )
    keys = list(next(iter(scores.values()))["whole"])
    for site in keys:

        def series(k, site=site):
            return [v[k][site] for v in scores.values() if v[k][site]["eligible"]]

        rows = series("whole")
        if not rows:
            a.append(site + " | No support | 0 | — | — | — | — | — | — | —")
            continue
        old, x, bias = [
            np.mean([r[m][s] for r in rows])
            for m, s in (("prior", "rmse"), (name, "rmse"), (name, "bias"))
        ]
        h = [r[name]["rmse"] < r["hold"]["rmse"] for r in rows if r["hold"]]
        group = "Excluded" if rows[0]["withheld"] else "Input allowed"
        other = []
        for key in ("week2", "d14"):
            vals = [r[name]["rmse"] for r in series(key)]
            other.append(f"{np.mean(vals):,.2f}" if vals else "—")
        a.append(
            f"{site} | {group} | {len(rows)} | {old:,.2f} | {x:,.2f} | {bias:+,.2f} | {100 * (x / old - 1):+.2f}% | {sum(h)}/{len(h)} | "
            + " | ".join(other)
        )
    a.extend(
        [
            "",
            "See [every supported interval]("
            + label
            + "-effects.json), [each paired station score]("
            + label
            + "-scores.json) and the [competitor comparisons]("
            + label
            + "-paired.json).",
            "",
        ]
    )
    return "\n".join(a)


if __name__ == "__main__":
    (HERE / "salt.md").write_text(
        describe("localization", read(HERE / "location-choice.json")["selected"]),
        encoding="utf8",
    )
