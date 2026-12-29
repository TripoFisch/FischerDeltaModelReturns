"""Publish each comparison with exclusions triggered by the location audit."""

import numpy as np
from margin_tables import read, HERE, SHORT, BANDS, EMM, comparison


def report():
    out = [
        "# Station support and the size of the remaining errors",
        "",
        "Lower error is better. Each entry is a station on one start. The same observed conductivity sample is paired to the two predictions and to holding the issue reading. The seven-station tally preserves the earlier fixed benchmark. Port Chicago has a location conflict. Prisoners Point has ambiguous channel support. The five-station sensitivity omits both. Emmaton stays separate throughout.",
        "",
        "These are reconstructions of historical conditions, using the shared October 3, October 18 and November 2 starts. They are useful for transport tests. They do not establish 14-day forecast skill or a competitor's operational horizon. Typical wins and losses are medians within each group, relative to DSM2 QUAL. Errors are in µS/cm.",
        "",
        "Period | Stations | Wins | Equal | Losses | Mean Sturgeon RMSE | Mean QUAL RMSE | Mean hold RMSE | Beats hold | Typical win | Typical loss",
        " --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- ",
    ]
    data = read(HERE / "control-paired.json")["pairs"]
    for k, title in BANDS.items():
        for number in (5, 6, 7):
            omit = ("Port Chicago", "Prisoners Point")[: 7 - number]
            r = [
                row
                for d in data.values()
                for n, row in d[k].items()
                if n != EMM and SHORT[n] not in omit
            ]
            assert len(r) == 3 * number
            prev, qual, hold = [
                np.array([x[m]["rmse"] for x in r]) for m in ("prior", "qual", "hold")
            ]
            ratio = (qual - prev) * 100 / qual
            out.append(
                f"{title} | {number} | {(ratio > 0).sum()} | {(ratio == 0).sum()} | {(ratio < 0).sum()} | {prev.mean():,.2f} | {qual.mean():,.2f} | {hold.mean():,.2f} | {(prev < hold).sum()}/{len(r)} | {np.median(ratio[ratio > 0]):.2f}% | {-np.median(ratio[ratio < 0]):.2f}%"
            )
    out.extend(
        [
            "",
            "## How each place did over 14 days",
            "",
            "Each row averages the three start-specific errors with equal weight. A positive mean margin is a win for Sturgeon. Readings count toward one place only. A model may still do poorly against the observations while beating another model.",
            "",
            "Station | Won out of 3 | Sturgeon RMSE | QUAL RMSE | Hold RMSE | Margin in µS/cm | Sturgeon bias | QUAL bias | Location check",
            "--- | --- | --- | --- | --- | --- | --- | --- | ---",
        ]
    )
    for n, name in SHORT.items():
        if n == EMM:
            continue
        r = [v["whole"][n] for v in data.values()]

        def avg(key, metric="rmse", r=r):
            return np.mean([x[key][metric] for x in r])

        note = {
            "Port Chicago": "Verify kilometre",
            "Prisoners Point": "Verify channel",
        }.get(name, "Nominal common site")
        out.append(
            f"{name} | {sum(v['prior']['gain'] > 0 for v in r)} | {avg('prior'):,.2f} | {avg('qual'):,.2f} | {avg('hold'):,.2f} | {avg('qual') - avg('prior'):+,.2f} | {avg('prior', 'bias'):+,.2f} | {avg('qual', 'bias'):+,.2f} | {note}"
        )
    out.extend(
        [
            "",
            "## The cost of resolving the Port Chicago location",
            "",
            "The [station register](west_field.md) distinguishes the measured kilometre 66 series and a calculated compliance series at kilometre 64. The existing model output is much closer to the latter position. Scores below compare only Sturgeon and the measurements from the original archive. Changing this output position does not change water or salt in the model.",
            "",
            "Start | Available readings | Legacy position RMSE | Projected km 66 RMSE | Hold RMSE | km 66 bias",
            "--- | --- | --- | --- | --- | ---",
        ]
    )
    for c in ("aug19", "sep03", "oct03", "oct18", "nov02", "nov19"):
        a = read(HERE / (c + "-survey.json"))["positions"]["PCT"]
        b = a["cases"]["DWR 2026 PCT66"]["score"]
        out.append(
            f"{c} | {a['readings']} | {a['reference']['rmse']:,.2f} | {b['rmse']:,.2f} | {a['hold']['rmse']:,.2f} | {b['bias']:+,.2f}"
        )
    out.extend(
        [
            "",
            "The [daily cross-check](port-daily.json) compares eleven dates for which both daily values are available in the October excerpts. No complete 96-reading days were available. We report every available day and also a sensitivity requiring at least 87 readings. A day can be incomplete in both models, and high or low tides may be missing. Recompute both systems at the verified intake before replacing a comparison.",
            "",
            "[See all station errors and uncertainty checks](magnitudes.md).",
            "",
        ]
    )
    return "\n".join(out)


if __name__ == "__main__":
    (HERE / "matched.md").write_text(report())
    (HERE / "magnitudes.md").write_text(comparison())
