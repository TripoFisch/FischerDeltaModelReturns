"""Readable scores. Report matched records, keep all variants in paired.json."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = ["sep03", "oct03", "nov02", "nov19"]
SITES = [
    "Bacon",
    "Highway 4",
    "Middle River",
    "Emmaton",
    "First Mallard",
    "Second Mallard",
    "Victoria",
]
ORDER = [
    ("river", 2),
    ("river", 0),
    ("river", 3),
    ("river", 7),
    ("marsh", 0),
    ("marsh", 1),
    ("river", 1),
]


def run():
    data = json.loads((HERE / "paired.json").read_bytes())
    names = {
        k: json.loads(
            (HERE.parent / "bay_tidal_flux_20261228" / (k + ".json")).read_bytes()
        )["runs"]["control"]["stations"]
        for k in data
    }
    text = [
        "# Errors at matching stations and times",
        "",
        "Root mean square error. Smaller is closer. The two Mallards use practical salinity. Other sites use conductivity in µS/cm. An empty comparison means fewer than 24 observations or no valid historical baseline. These historical starts cannot establish live skill. The first three runs use later boundary observations. November 19 ends after 332 hours.",
        "",
        "Depth means three strips with upper and lower layers. Instant and memory add circulation at bends. Connected mixes both canals at both internal nodes. Separate carries two distinct branches through them. Both read the southern branch. The average reads both branches in the separated calculation. The tables use the corrected limiter at the 1 m reference. The raw results include all controls and both vertical references.",
        "",
    ]
    for band, label in [
        ("0-336", "Entire available period"),
        ("48-120", "Days 3 to 5"),
        ("312-336", "Day 14"),
    ]:
        text.extend(["## " + label, ""])
        for canal in (False, True):
            arms = (
                ["group-join", "group-apart", "group-apart-whole"]
                if canal
                else ["group-depth", "group-instant", "group-memory"]
            )
            head = (
                "Connected | Separate | Average"
                if canal
                else "Depth | Instant | Memory"
            )
            text += [
                "| Site | Start | Pairs | Hold | Prior 25 h | Original | "
                + head
                + " |",
                "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
            ]
            for site, (area, j) in zip(SITES, ORDER):
                if (site == "Victoria") != canal:
                    continue
                for case in CASES:
                    tag = case + "-" + area
                    if tag not in data:
                        continue
                    row = data[tag]["stations"][names[tag][j]][band]
                    fields = [site, case, str(row["n"])]
                    for a in ["hold", "mean", "control"] + arms:
                        cells = (
                            f"{row[a]['rms']:.5f}"
                            if row["eligible"] and a in row
                            else "—"
                        )
                        fields.append(cells)
                    text.append("| " + " | ".join(fields) + " |")
            text.append("")

    text += [
        "## Error on longer and shorter time scales",
        "",
        "Average errors within consecutive 25-hour blocks from issue, weighted by matched readings. Mean share is the fraction of total squared error in those averages. This includes slowly changing bias and any unresolved imbalance in partial blocks. It does not identify a particular cause or measure phase directly.",
        "",
        "| Site | Start | Mean share | Block RMS | Within-block RMS |",
        "| --- | --- | ---: | ---: | ---: |",
    ]
    for site, (area, j) in zip(SITES, ORDER):
        for case in CASES:
            tag = case + "-" + area
            if tag in data:
                parts = data[tag]["stations"][names[tag][j]]["cycles"]["control"]
                if parts:
                    text.append(
                        f"| {site} | {case} | {100 * parts['mean_share']:.2f}% | {parts['rms_block_mean']:.4f} | {parts['rms_within']:.4f} |"
                    )
    text += [
        "",
        "## Numerical controls and complete results",
        "",
        "Largest absolute change at any time and station from dividing a reach without changing velocity. Rows use the native units of the largest difference. The canal trial shares both outer junctions.",
        "",
        "| Case | Ungrouped strips | Grouped strips | Grouped canals |",
        "| --- | ---: | ---: | ---: |",
    ]
    for k, r in data.items():
        d = r["max_abs_change"]
        twin = f"{d['group-neutral']:.3g}" if "group-neutral" in d else "N/A"
        text.append(
            f"| {k} | {d['partition']:.3g} | {d['group-partition']:.3g} | {twin} |"
        )
    text += [
        "",
        "All stations, arms, response bands, biases and absolute errors are in [paired.json](paired.json). The reference uses the repaired solver. The canal and bend treatments are separate experiments, never combined.",
        "",
    ]
    (HERE / "matched.md").write_text("\n".join(text))


if __name__ == "__main__":
    run()
