"""Report discharge, net delivery and station errors alongside each other."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text())


def write():
    a = [
        """# What happened to the water and the salt?

A lower discharge error at Threemile Slough can come with more salt error at Bacon Island. A solution has to supply both the right volume and the right concentration, in the correct direction. Here **net** counts dates when total signed discharge error was no larger than in the reference. The integration uses the exact supported 15-minute readings on the USGS series. A gauge is a sample of the waterway. It may disagree with a section average.

## A check valve changed the answer far away

An opening meant to admit flow in only one direction at Discovery Bay occasionally accepted a reverse flow. That made the result depend on how a physically identical outlet at Liberty Island was written in the equation system. The local research version uses a simultaneous one-way and pressure condition. It eliminated both forbidden-flow endpoints and all 33 large residuals in 36,288 steps. The split and closed layouts then agreed across every start. The [solver build checks](solver-builds.json) show reproducibility. A small upward change in average conductivity error kept this experiment out of the default model.

## Threemile Slough

Measured at the same four locations in each run, the table shows the Threemile result. Discharge is the median of six root mean squared errors (RMSE) in m³/s. Reversal error is in minutes. Station change is the mean of relative conductivity RMSE changes over the supported station starts. The worst column includes all seven time windows. QUAL wins use the original seven nominal sites on three historical dates. Flow counts and the weights used for the averages differ. Each scenario identifier matches its machine-readable evidence.

| Experiment | Flow RMSE | Reversal | Net out of 6 | Station change | Worst case | QUAL wins / 21 | Beats hold / 231 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"""
    ]
    groups = [
        ("cycle", "loops"),
        ("steady", "steady"),
        ("impedance", "impedance"),
        ("lengths", "lengths"),
        ("mesh", "mesh"),
        ("pressure", "pressure"),
    ]
    seen = set()
    for stem, volume in groups:
        data = read(f"water{stem}-effects.json")
        net = read(volume + "-signed.json")
        for arm, item in data.items():
            if arm in seen:
                continue
            seen.add(arm)
            ch = item["flow"]["310"]
            b = item["bands"]["whole-all"]
            worst = max(r["worst"][2] for r in item["bands"].values())
            total = sum(
                abs(s["310"][arm]["error_m3"]) <= abs(s["310"]["loopzero"]["error_m3"])
                for s in net.values()
            )
            a.append(
                f"| {arm} | {ch['rmse'][1]:.2f} | {ch['timing_min'][1]:.2f} | {total} | {100 * b['mean']:+.4f}% | {100 * worst:+.2f}% | {item['qual_wins']} | {b['new']} |"
            )
    a.extend(
        [
            "",
            "The loopzero row repeats the reference. Other loop runs adjust circulating discharge while preserving channel storage and junction balances. The length runs change acceleration or resistance inside the solver. The mesh runs allow existing middle sections to develop their own levels. The head and mean runs change how velocity or area enters the pressure balance. No variant passed all the water, salt, signed volume and competitor requirements.",
            "",
            "## Liberty Island and Cache Slough",
            "",
            "Early loss is the worst relative error increase across all stations in the first 48 hours. Local changes are medians over six dates at Liberty. Negative values are better. The 25-day slow store with seven days of prior history is labeled eve.",
            "",
            "Scenario | Local wins / 6 | Local RMSE change | Second week | Early loss | Station change | Beats hold",
            "---|---:|---:|---:|---:|---:|---:",
        ]
    )
    for f in ("island-results.json", "store-results.json"):
        for arm, item in read(f).items():
            d = item["prior"]
            b = d["bands"]["whole-all"]
            early = d["bands"]["d1-2-all"]["worst"][2]
            a.append(
                f"{arm} | {d['wins']} | {100 * d['median'][0]:+.2f}% | {100 * d['second']:+.2f}% | {100 * early:+.2f}% | {100 * b['mean']:+.4f}% | {b['new']}"
            )
    a.extend(
        [
            "",
            "The port conductance splits are hypotheses. No measured outlet widths were recovered here. The [geometry notes](reach_field.md), [control pairs](splitcheck-results.json) and [source hashes](receipts.json) describe the limits.",
            "",
        ]
    )
    (HERE / "water.md").write_text("\n".join(a), encoding="utf-8")


if __name__ == "__main__":
    write()
