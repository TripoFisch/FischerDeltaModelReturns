"""Short human-readable tables for every common station. No sites selected on outcome."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def build():
    tests = json.loads((HERE / "scores.json").read_bytes())
    extra = json.loads((HERE / "stagger.json").read_bytes())
    ledger = json.loads((HERE / "supply.json").read_bytes())
    text = [
        "# Measured error by station and start",
        "",
        "Each number is the root mean square error at the same times. Smaller is closer. The controls are historical simulations. Hold keeps the last available reading. Mean keeps the preceding 25-hour mean. A dash means there was no comparison. Results with fewer than 24 readings do not count towards paired totals.",
        "",
        "Old River stations report conductivity in µS/cm. FFFC1 and RYEC1 report practical salinity at First and Second Mallard. These runs share several stations and dates. Do not add them together as independent tests.",
        "",
        "November 19 ends at hour 332. Its sparse Old River times do not describe a complete 14-day forecast. The earlier starts include later measurements at the model boundaries. No matched DSM2 conductivity or marsh salinity forecast is available.",
        "",
        "The precision shows small numerical differences between alternatives. It does not indicate sensor accuracy. [All bands](scores.json) and [the two-junction test](stagger.json) include bias, mean absolute error and sample counts.",
    ]
    for area in ["river", "marsh"]:
        river = area == "river"
        text += [
            "",
            "## " + ("Holland Cut and Bacon Island" if river else "Mallard marshes"),
            "",
        ]
        if river:
            text += [
                "Divided and connected use +1.7 m. Low uses +1.0 m. Ordered gives priority to water already on each side of the long junction. Half uses half that transfer. Each experiment starts from the original control."
            ]
            keys = [
                "hold",
                "mean",
                "control",
                "divided",
                "connect",
                "divided_low",
                "connect_low",
                "exchange",
                "ordered",
            ]
            titles = "Hold | Mean | Original | Divided | Connected | Divided low | Connected low | Half | Ordered"
        else:
            text += [
                "Banks combines 1 m lidar with 2 m bathymetry. Higher and lower shift the bank elevations by 15 cm. DWR uses the state grid for both."
            ]
            keys = ["hold", "mean", "control", "fill", "higher", "lower", "two_m"]
            titles = "Hold | Mean | Original | Banks | Higher | Lower | DWR"
        for case in ["sep03", "oct03", "nov02", "nov19"]:
            tag = case + "-" + area
            if tag not in tests:
                continue
            r = tests[tag]
            names = r["stations"]
            band = "0-336"
            holds = r["comparison"]["control"]["hold"]
            means = r["comparison"]["control"]["mean"]
            heading = {
                "sep03": "September 3",
                "oct03": "October 3",
                "nov02": "November 2",
                "nov19": "November 19",
            }[case]
            text += [
                "",
                "### " + heading,
                "",
                f"Original beat hold at {holds[0]} of {holds[1]} eligible stations and the mean at {means[0]} of {means[1]}.",
                "",
                f"| Site | Readings | {titles} |",
                "| --- |" + " ---: |" * (1 + len(keys)),
            ]

            for name in names:
                row = r["bands"][name][band].copy()
                if river:
                    row.update(extra[case]["bands"][name][band])
                cells = [f"{row[k]['rms']:.5f}" if k in row else "-" for k in keys]
                text.append(f"| {name} | {row['n']} | " + " | ".join(cells) + " |")
            if river:
                z = ledger[case]["whole"]
                text += [
                    "",
                    "#### Where the water came from",
                    "",
                    "Shares apply to the receiving channel at that junction during inflow. Net water is positive toward the junction. A large negative value can accompany an incoming contribution during the other half of the tide. Unassigned input and rounding can keep the percentages from summing to 100.",
                    "",
                    "| Junction | Receiving | From | Gross water share | Gross tracer share | Donor µS/cm | Net million m³ |",
                    "| --- | --- | --- | ---: | ---: | ---: | ---: |",
                ]
                for k in ["99", "97", "94", "93", "92"]:
                    g = z[k]
                    for src, b in g["channels"].items():
                        if b["fraction"] <= 0:
                            continue
                        targets = " and ".join(map(str, g["targets"]))
                        text.append(
                            f"| {k} | {targets} | {src} | {b['fraction']:.2%} | {b['load_share']:.2%} | {b['donor_ec']:.1f} | {b['net_m3'] * 0.000001:+.2f} |"
                        )
            text += [
                "",
                "#### Error by time ahead",
                "",
                "| Site | Hours | Readings | Hold | Mean | Original | Trial |",
                "| --- | --- | ---: | ---: | ---: | ---: | ---: |",
            ]
            for name in [names[2]] if river else names[:2]:
                for band in ["0-48", "48-120", "120-240", "240-336", "312-336"]:
                    row = r["bands"][name][band]
                    cells = [
                        f"{row[k]['rms']:.5f}" if k in row else "-"
                        for k in [
                            "hold",
                            "mean",
                            "control",
                            "connect" if river else "fill",
                        ]
                    ]
                    text.append(
                        f"| {name} | {band} | {row['n']} | " + " | ".join(cells) + " |"
                    )
            trial = "connected" if river else "banks"
            text += [
                "",
                f"The trial is the {trial} column above. The last row is part of the preceding band.",
            ]
    return "\n".join(text) + "\n"


if __name__ == "__main__":
    (HERE / "matched.md").write_text(build())
