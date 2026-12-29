"""Where does the loss against a held reading occur? Use equal matched times."""

import json
import sys

import numpy as np

from audit import series
from history_scores import DATES
from ledger import HERE
from score import BANDS, save

FOCUS = {"Dutch Slough at Jersey Island": "whole", "Sacramento R at Emmaton": "week2"}
PERIODS = ("whole", "week2", "d14")
ORDER = sorted(
    DATES, key=lambda s: ("aug", "sep", "oct", "nov").index(s[:3]) * 100 + int(s[3:])
)


def components(err, hours):
    values = np.asarray(err, float)
    size = 4 * hours
    sums = np.array([0.0, 0.0])
    for start in range(0, len(values), int(size)):
        x = values[start : start + int(size)]
        x = x[np.isfinite(x)]
        if len(x):
            sums += [len(x) * x.mean() ** 2, np.sum((x - x.mean()) ** 2)]
    np.testing.assert_allclose(sums.sum(), np.nansum(values**2), rtol=1e-9)
    return sums


def breakdown(case):
    _base, trial = series(case, "prior")
    issue = series(case, "west")[0]["issue"]
    with np.load(HERE / (case + "-observed.npz")) as f:
        names = f["names"].tolist()
        t = f["t"]
        actual = f["actual"]
        hold = f["hold"]
    np.testing.assert_array_equal(t, trial["t"])
    result = {}
    for site, band in FOCUS.items():
        j = names.index(site)
        start, end = BANDS[band]
        use = (t > issue + start * 3600) & (t <= issue + end * 3600)
        y = actual[use, j]
        n = int(np.isfinite(y).sum())
        if n < 24 or not np.isfinite(hold[j]):
            continue
        a, b = trial["y"][use, j] - y, hold[j] - y
        rows = result[site] = {"n": n, "possible": len(y), "bias": float(np.nanmean(a))}
        for width in (25, 12.5, 50):
            first, second = components(a, width) / n, components(b, width) / n
            excess = first - second
            np.testing.assert_allclose(excess.sum(), np.nanmean(a**2 - b**2), rtol=1e-9)
            rows[str(width)] = {
                "model": first.tolist(),
                "hold": second.tolist(),
                "excess": excess.tolist(),
                "background": first[0] / first.sum(),
            }
    return result


def rank(data, band, site):
    by = {k: data[k][band][site] for k in ORDER}
    usable = {k: r for k, r in by.items() if r["eligible"] and r["hold"]}
    vals = {k: r["prior"]["rmse"] - r["hold"]["rmse"] for k, r in usable.items()}
    return {
        "eligible": len(vals),
        "wins": sum(v < -1e-6 for v in vals.values()),
        "ties": sum(abs(v) <= 1e-6 for v in vals.values()),
        "difference": vals,
        "median": {
            key: float(np.median([v[key]["rmse"] for v in usable.values()]))
            if usable
            else None
            for key in ("hold", "native", "prior")
        },
    }


def report(ranks, parts):
    rows = [
        "# Where a held reading wins",
        "",
        "The errors below are medians of each start's matched root mean square error in µS/cm. Smaller is closer. A win means the model with the prior-tide correction came closer than holding the last reading. These six simulations use historical inputs. Times and locations overlap in their sources of error. The eight marked gauges were excluded from the initial corrections.",
        "",
    ]
    held = json.loads((HERE / "aug19-inputs.json").read_bytes())["held_out"]
    for band, title in zip(
        PERIODS, ("Entire replay", "Week two", "Day 14"), strict=True
    ):
        rows.extend(
            [
                "## " + title,
                "",
                "| Gauge | Wins / comparisons | Ties | Hold | Western start | With prior tide |",
                "| --- | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        for site, d in ranks[band].items():
            tag = site + (" ★" if site in held else "")
            scores = " | ".join(
                "–" if v is None else f"{v:,.1f}" for v in d["median"].values()
            )
            rows.append(
                f"| {tag} | {d['wins']} / {d['eligible']} | {d['ties']} | {scores} |"
            )
        rows.append("")
    for site, band in FOCUS.items():
        rows.extend(
            [
                "## "
                + site
                + ", "
                + ("whole replay" if band == "whole" else "week two"),
                "",
                "Share is the fraction of model squared error in the means of consecutive 25-hour blocks. The last two columns split the difference in mean squared error against holding into block means and within-block variation in (µS/cm)². A negative value helps Sturgeon.",
                "",
                "| Start | Matches | Bias | Share | Loss from means | Loss within blocks |",
                "| --- | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        for c in ORDER:
            if site not in parts[c]:
                continue
            r = parts[c][site]
            x = r["25"]
            left, right = x["excess"]
            rows.append(
                f"| {c} | {r['n']}/{r['possible']} | {r['bias']:+.1f} | {x['background']:.1%} | {left:+,.0f} | {right:+,.0f} |"
            )
        print("\n".join(rows[-6:]))
        print(
            site,
            "background, extra loss from means",
            sum(
                all(parts[c][site][s]["background"] > 0.5 for s in ("25", "50", "12.5"))
                for c in ORDER
            ),
            sum(
                all(
                    parts[c][site][s]["excess"][0] > parts[c][site][s]["excess"][1]
                    for s in ("25", "50", "12.5")
                )
                for c in ORDER
            ),
        )
        rows.append("")
    return "\n".join(rows)


if __name__ == "__main__":
    check = "--check" in sys.argv
    score = json.loads((HERE / "native-scores.json").read_bytes())
    gaps = {
        band: {n: rank(score, band, n) for n in score[ORDER[0]][band]}
        for band in PERIODS
    }
    detail = {c: breakdown(c) for c in ORDER}
    save("gaps.json", gaps, check)
    save("components.json", detail, check)
    path = HERE / "gaps.md"
    text = report(gaps, detail)
    if check:
        assert path.read_text() == text
    else:
        path.write_text(text)
