"""Summary of the fixed controls. Never pool raw optical units across stations."""

import json
from pathlib import Path
from statistics import median

sources = ("frozen", "historical")
halves = ("all", "early", "late")


def summarize(rows):
    summary = {}
    for v in sources:
        sites = {}
        for site in next(iter(rows.values())):
            records = [x[site][v] for x in rows.values()]
            clock = [x["optical"] for x in records if x["optical"]["eligible"]]
            flow = [x["flow"] for x in records]
            sed = [x["sediment"] for x in records if "all" in x.get("sediment", {})]

            def med(values):
                return median(values) if values else None

            count = len(clock)
            wins = {h: sum(x[h]["win"] for x in clock) for h in halves}
            stats = {
                "included": count,
                "wins": wins,
                "passes": all(w > count / 2 for w in wins.values()),
                "paired": sum(x["common"] for x in clock),
                "measured": sum(x["optical"]["observed"] for x in records),
                "observed_turns": sum(f["observed"] for f in flow),
                "eligible_turns": sum(f["eligible"] for f in flow),
                "matched_turns": sum(f["matched"] for f in flow),
                "turn_lag": med(
                    [f["absolute_lag_minutes"] for f in flow if f["matched"]]
                ),
                "signed": med([f["signed_lag_minutes"] for f in flow if f["matched"]]),
                "blocked": len(sed),
                "blocks": sum(s["supported"] for s in sed),
                "block_readings": sum(s["all"]["n"] for s in sed),
            }
            for h in halves:
                stats[h] = {
                    model: {
                        metric: med([x[h][model][metric] for x in clock])
                        for metric in ("mae", "rmse")
                    }
                    for model in ("clock", "last", "mean")
                }
                stats[h].update(
                    {
                        metric: med(
                            [
                                s[h][metric]
                                for s in sed
                                if h in s and s[h][metric] is not None
                            ]
                        )
                        for metric in (
                            "average_fraction",
                            "gain_over_flat",
                            "rmse",
                            "near_rmse",
                            "other_rmse",
                        )
                    }
                )
            sites[site] = stats
        summary[v] = sites
    return summary


if __name__ == "__main__":
    results = json.loads(Path(__file__).with_name("report.json").read_bytes())[
        "results"
    ]
    data = summarize(results)
    for name, sites in data.items():
        print(name)
        for site, s in sites.items():
            print(
                site,
                *(
                    s[k]
                    for k in (
                        "included",
                        "wins",
                        "measured",
                        "paired",
                        "matched_turns",
                        "eligible_turns",
                        "turn_lag",
                        "signed",
                        "blocks",
                        "block_readings",
                    )
                ),
            )
            for h in halves:
                v = s[h]
                print(
                    " ",
                    h,
                    *(
                        f"{x:.3f}" if x is not None else "-"
                        for x in [
                            *(v[x]["rmse"] for x in ("clock", "last", "mean")),
                            v["average_fraction"],
                            v["gain_over_flat"],
                            v["rmse"],
                            v["near_rmse"],
                            v["other_rmse"],
                        ]
                    ),
                )
