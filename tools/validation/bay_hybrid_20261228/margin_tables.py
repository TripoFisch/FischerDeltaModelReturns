"""Report the size of each error on the observed scale, and its margin."""

from breach import HERE
from paired_review import read, EMM

SHORT = {
    "Old R at Bacon Island": "Bacon Island",
    "Middle R at Middle River": "Middle River",
    "San Joaquin R at Prisoners Point": "Prisoners Point",
    "Sacramento R at Port Chicago": "Port Chicago",
    "Sacramento R at Collinsville": "Collinsville",
    "San Joaquin R at Antioch": "Antioch",
    "San Joaquin R at Jersey Point": "Jersey Point",
    EMM: "Emmaton",
}
BANDS = {"whole": "Full 14 days", "five": "First five days", "week2": "Second week"}


def comparison():
    arm, label = "prior", "control"
    q = read(HERE / (label + "-paired.json"))
    checks = read(HERE / "shared-error.json")
    text = [
        "# How far the two models missed the measured conductivity",
        "",
        "Every error uses the same observation times. Root mean square error (RMSE) gives extra weight to large misses. Mean absolute error (MAE) is the average size of a miss. Bias is the signed average model minus measurement. A positive bias means the model is too salty. All three use µS/cm.",
        "",
        "The margin is the difference in the two models' RMSE, expressed in µS/cm and as a percentage of QUAL's RMSE. The smaller error wins. A tie needs equal error. Observations are the reference for both. A hold uses the last known reading at issue.",
        "",
        "The dates are 2026 starts, 08 UTC. These historical runs share external forcing. Sturgeon had more recent information at other gauges and each model has its own water representation. No inference about operational forecast skill follows from this comparison.",
        "",
        "## Historical comparison at seven nominal stations",
        "",
        "Two sites have location concerns. [See the five-station comparison first](matched.md). The legacy outputs below retain all original observations and distances.",
        "",
        "Window | Wins | Losses | Mean Sturgeon RMSE | Mean QUAL RMSE | Mean hold RMSE | Typical win | Typical loss | Beats hold",
        "--- | --- | --- | --- | --- | --- | --- | --- | ---",
    ]
    for k, title in BANDS.items():
        d = q["stats"][k][arm]
        m = d["mean_rmse"]
        text.append(
            f"{title} | {d['wins']} | {d['losses']} | {m[arm]:,.2f} | {m['qual']:,.2f} | {m['hold']:,.2f} | {abs(d['median_win'] or 0):.2f}% | {abs(d['median_loss'] or 0):.2f}% | {d['hold']}/21"
        )
    text.extend(
        [
            "",
            "Each of seven stations contributes one comparison per start. The mean is the arithmetic mean of the 21 RMSE values, so high-conductivity sites have more influence. Typical margins are medians within wins and losses separately. The windows overlap.",
        ]
    )
    for k, title in BANDS.items():
        text.extend(
            [
                "",
                "## " + title,
                "",
                "Start | Station | N | Mean observed | Sturgeon RMSE | QUAL RMSE | Hold RMSE | Smaller RMSE | Gap | Gap % | Sturgeon MAE | QUAL MAE | Sturgeon bias | QUAL bias",
                " | ".join(["---"] * 14),
            ]
        )
        for c, byband in q["pairs"].items():
            for n, r in byband[k].items():
                if n == EMM:
                    continue
                a, b = r[arm], r["qual"]
                who = (
                    "Sturgeon" if a["gain"] > 0 else "QUAL" if a["gain"] < 0 else "Tie"
                )
                text.append(
                    f"{c} | {SHORT[n]} | {r['n']} | {r['observed_mean']:,.1f} | {a['rmse']:,.2f} | {b['rmse']:,.2f} | {r['hold']['rmse']:,.2f} | {who} | {abs(a['gain']):,.2f} | {abs(a['pct']):.3f}% | {a['mae']:,.2f} | {b['mae']:,.2f} | {a['bias']:+,.2f} | {b['bias']:+,.2f}"
                )
    text.extend(
        [
            "",
            "## Do small shifts flip the ordering?",
            "",
            "The uniform scale check shifts all readings together by ±3% and separately removes the most influential point. The wider bound allows every reading to move by up to 3% in its own worst direction. Neither is a confidence interval. Nominally aligned stations can still sample different parts of a channel.",
            "",
            "Start | Station | Stable to common shift and single point | Stable to independent perturbations | Percentage of squared error in the common component",
            "--- | --- | --- | --- | ---",
        ]
    )
    for c, byband in q["pairs"].items():
        for n, r in byband["whole"].items():
            if n == EMM:
                continue
            a = r[arm]
            p = checks[c][n]
            yn = lambda x: "Yes" if x else "No"
            text.append(
                f"{c} | {SHORT[n]} | {yn(a['stable'])} | {yn(p['robust'])} | {100 * p['joint']:.3f}%"
            )
    text.extend(
        [
            "",
            "The common component is the squared error of the average of the two predictions divided by the average of their squared errors, summed over matching timestamps. A large value says the errors move together. It cannot assign a cause.",
            "",
            "## Emmaton has different sampling locations",
            "",
            "These runs stay outside the seven-station comparison. The stream matches the upper probe on most of the six checked days.",
            "",
            "Start | Sturgeon RMSE | QUAL RMSE | Hold RMSE",
            "--- | --- | --- | ---",
        ]
    )
    for c, v in q["pairs"].items():
        s = v["whole"][EMM]
        text.append(
            f"{c} | {s[arm]['rmse']:,.2f} | {s['qual']['rmse']:,.2f} | {s['hold']['rmse']:,.2f}"
        )
    return "\n".join(text) + "\n"


if __name__ == "__main__":
    (HERE / "magnitudes.md").write_text(comparison())
