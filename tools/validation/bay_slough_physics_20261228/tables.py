"""Plain-language evidence tables built from the retained exact series."""

import numpy as np
from replay_tide import EMM

from score_slough import CASES, read
from trial_water import HERE


def build():
    rows = []

    def table(title, heading):
        rows.extend(
            [
                "",
                "## " + title,
                "",
                " | ".join(heading.split("/")),
                " | ".join(["---"] * (heading.count("/") + 1)),
            ]
        )

    def add(*args):
        rows.append(" | ".join(map(str, args)))

    rows.extend(
        [
            "# What changed at each station",
            "",
            "Each test uses the same six development starts. Smaller errors are better. Percentage changes compare matched errors with the guarded Sturgeon control. Conductivity is in µS/cm and discharge in m³/s. The [study notes](README.md) explain the stations, time periods and limits.",
            "",
            "Negative changes mean less error. The overall mean gives every eligible station and start one vote. The local change is the median paired change. A large error at one site can coexist with a small median change.",
        ]
    )
    allruns = {}
    for name in ("threemile", "liberty", "residence"):
        allruns.update(read(HERE / (name + "-effects.json")))
    table(
        "Local conductivity and the whole Delta",
        "Test/Local wins/Local RMSE/Local MAE/Week two local RMSE/Overall mean RMSE change/Excluded stations mean/Hold wins/Worst increase",
    )
    pct = lambda x: f"{100 * x:+.4f}%"
    for k, d in allruns.items():
        b = d["bands"]["whole-all"]
        add(
            k,
            d["wins"],
            *map(pct, d["median_change"]),
            pct(d["week2"]),
            pct(b["mean"]),
            pct(d["bands"]["whole-held"]["mean"]),
            f"{b['new']} of {b['hold']}",
            pct(b["worst"][2]),
        )
    rows.extend(
        [
            "",
            "The first three tests target Threemile. The other six target Cache Slough at Liberty Island. Overall 233 station runs have 24 or more observations. Holding the latest reading is available on 231, with 96 wins for the control. All 48 excluded station runs have a hold comparison. The control wins 23.",
        ]
    )
    table(
        "Discharge and reversals",
        "Test/Channel/RMSE before/RMSE after/Wins out of six/Median absolute timing error before and after in minutes/Largest RMSE change",
    )
    for k, d in allruns.items():
        for ch, f in d.get("flow", {}).items():
            add(
                k,
                ch,
                *[f"{x:.2f}" for x in f["rmse"]],
                f["wins"],
                " → ".join(f"{x:.2f}" for x in f["timing_min"]),
                pct(f["worst"]),
            )
    rows.extend(
        [
            "",
            "106 is Bacon Island, 144 Middle River, 310 Threemile and 430 Rio Vista. The residence experiments use the control water unchanged. No series at the Liberty Island opening was available for a direct discharge comparison.",
        ]
    )

    table(
        "Sensor stress on whole runs",
        "Test/Consistent gains/Consistent losses/Sign flips/Primary losses above 5%/Still above 5% in every test",
    )
    for k, v in read(HERE / "uncertainty.json").items():
        add(
            k,
            *[
                v["summary"][j]
                for j in (
                    "robust_wins",
                    "robust_losses",
                    "ambiguous",
                    "losses",
                    "persistent",
                )
            ],
        )
    rows.extend(
        [
            "",
            "Shifts in conductivity are ±3% or omission of the single sample contributing most to the change in squared error. Very small changes can be unresolved. The primary data are untouched.",
        ]
    )
    q = read(HERE / "qual-pairs.json")
    table(
        "Raw historical DSM2 QUAL and holding the latest value",
        "Model/Days 1–5 vs QUAL/14 days vs QUAL/Week two vs QUAL/14 days vs hold",
    )
    for a in q["summary"]["whole"]["interior"]:
        add(
            a,
            *[
                " of ".join(map(str, q["summary"][b]["interior"][a][comp]))
                for b, comp in (
                    ("five", "qual"),
                    ("whole", "qual"),
                    ("week2", "qual"),
                    ("whole", "hold"),
                )
            ],
        )
    rows.extend(
        [
            "",
            "Prior means the local guarded control. Seven excluded stations have coincident nominal distances in this archive. A different output position excludes Emmaton from this count. October 3, October 18 and November 2 are the only shared starts. These are historical runs with different initialization.",
        ]
    )
    table(
        "Full replay by station with Emmaton shown separately",
        "UTC start/Station/Readings/Sturgeon control RMSE/QUAL RMSE/Hold RMSE",
    )
    for c, blocks in q["metrics"].items():
        for n, s in blocks["whole"].items():
            add(
                c,
                n + (" (position differs)" if n == EMM else ""),
                s["n"],
                *[
                    f"{s[k]:.2f}" if s.get(k) is not None else "N/A"
                    for k in ("prior", "qual", "hold")
                ],
            )
    table(
        "Emmaton sampling sensitivity",
        "Position/Test/Supported quarter hours/Median RMSE change/Median MAE change/Maximum change across bands/Median absolute timing error after in minutes",
    )
    for site, d in read(HERE / "depth-summary.json").items():
        for k, r in d.items():
            if r["supported"]:
                add(
                    site,
                    k,
                    r["supported"],
                    pct(r["rmse"]),
                    pct(r["mae"]),
                    pct(r["worst"]),
                    round(r["delay_min"][1], 2),
                )
            else:
                add(site, k, 0, "N/A", "N/A", "N/A", "N/A")

    rows.extend(
        [
            "",
            "The full comparison falls back to the original model when the alternative is unsupported. A partial interval does not establish a viable deployment. Wet-only, positive and negative flow scores accompany the full data in [the depth file](depth-by-start.json).",
        ]
    )
    table(
        "Horizontal coordinate checks",
        "Station/Alternate shift in m/Old bed in m/New bed in m/Original above water count/Alternative supported count/Median change in whole RMSE",
    )
    allpins = [read(HERE / (c + "-positions.json"))["pins"] for c in CASES]
    alt = [read(HERE / (c + "-along.json")) for c in CASES]
    for k, r in allpins[0].items():
        moves = [x[k]["whole"]["all"] for x in alt if x[k]["whole"]["n"] >= 24]
        add(
            k,
            round(r["delta_m"], 1),
            round(r["original"]["bed"], 2),
            round(r["agency"]["bed"], 2),
            sum(x[k]["dry_original"] for x in allpins),
            sum(x[k]["wet"] for x in allpins),
            pct(np.median([b["rmse"] / a["rmse"] - 1 for a, b in moves])),
        )
    rows.extend(
        [
            "",
            "The bed is one terrain pixel at a reported coordinate. An apparent dry point could indicate a bank reference, coordinate rounding, a datum issue, survey age, or stage estimation error. It does not prove a dry instrument. Shift refers to distance from the model sample along its channel.",
        ]
    )
    (HERE / "matched.md").write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    build()
