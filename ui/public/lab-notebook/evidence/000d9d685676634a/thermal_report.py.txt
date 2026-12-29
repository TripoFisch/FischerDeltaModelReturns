"""Human-readable per-lead and per-site comparisons. No data fetching."""

import json
from pathlib import Path

HERE = Path(__file__).parent


def get(p):
    return json.loads((HERE / p).read_text())


def generate():
    meta = get("memory-verification.json")
    a = [
        """# How far off was the water temperature?

Sturgeon used the last clean temperature, its weekly cycle and predicted sunlight as the reference. The new calculation also asks how fast unusual warmth or cooling has faded in past seasons. It gives less weight to the historical curve where years differed more. Freeport and BDL fall back to the earlier calculation because they lack enough complete years.

A forecast here is a reconstruction based on **measurement time**. We cannot tell when those readings reached a forecast service. This is not a comparison with DSM2. A common temperature forecast from that system was unavailable. The hold assumes the last reading stays unchanged.

The site and lead tables use the error of a day's mean temperature in °C. Lower error is better. A positive bias means too warm. The 90th percentile shows how large the absolute miss was at the upper end of these historical examples. It does not give a guaranteed limit. Consecutive forecasts share weather and verification days.

The method was developed on 2024 and 2026 and [frozen](climate-lock.json) before testing 2023. All seasonal calibration data predate 2023. July 1 through November 19 gives 142 possible starts each year at 08 UTC. There must be at least 18 paired hours in a day. The **spaced** column uses one start every fourteen days, beginning July 1. The [numerical tables](memory-verification.json) include the complete error distributions and comparisons.
"""
    ]
    for y, d in meta.items():
        tag = "Independent test" if y == "2023" else "Development"
        a.extend(
            [
                f"## {y} · {tag}",
                "",
                "Station | Station-days | Hold RMSE | Reference RMSE | New RMSE | New bias | 90th percentile | Change in RMSE",
                "---|---:|---:|---:|---:|---:|---:|---:",
            ]
        )
        for s, row in d["stations"].items():
            r = row["error"]
            x, c = r["confidence"], r["guard"]
            if x is None:
                a.append(f"{s} | 0 | — | — | — | — | — | —")
                continue
            diff = 100 * (x["rmse"] / c["rmse"] - 1)
            change = f"{diff:+.2f}%" if row["calibration"] else "Reference kept"
            a.append(
                f"{s} | {x['n']:,} | {r['hold']['rmse']:.3f} | {c['rmse']:.3f} | {x['rmse']:.3f} | {x['bias']:+.3f} | {x['p90']:.3f} | {change}"
            )
        for g, data in d["groups"].items():
            group = "Rivers" if g == "rivers" else "Interior Delta"
            a.extend(
                [
                    "",
                    f"### {group} · {y}",
                    "",
                    "Day | Paired days | Hold | Reference | New | Bias | Median miss | 90th percentile | Spaced RMSE",
                    "---|---:|---:|---:|---:|---:|---:|---:|---:",
                ]
            )
            for k in [*(str(i) for i in range(1, 15)), "full"]:
                r = data["all"][k]["error"]
                x = r["confidence"]
                spaced = data["spaced"][k]["error"]["confidence"]
                a.append(
                    f"{k} | {x['n']:,} | {r['hold']['rmse']:.3f} | {r['guard']['rmse']:.3f} | {x['rmse']:.3f} | {x['bias']:+.3f} | {x['median']:.3f} | {x['p90']:.3f} | {spaced['rmse']:.3f}"
                )
        a.extend(
            [
                "",
                f"### Temperature-range checks · {y}",
                "",
                "Misses are observations inside the configured interval called outside. False alarms are observations outside called inside. Each state gets half of the weight in balanced error. These checks use temperature only, with no evidence about fish presence or catches.",
                "",
                "Group | Lead | Range | Inside / outside | Misses before → after | False alarms before → after | Balanced error before → after",
                "---|---|---|---:|---:|---:|---:",
            ]
        )
        flags = get(f"climate-verified-{y}.json")
        for group in ("rivers", "interior"):
            for k, block in flags[group].items():
                for species, v in block.items():
                    r = v["raw"]
                    c, z = [r["rows"][arm] for arm in ("guard", "confidence")]
                    a.append(
                        f"{group} | {k} | {species} | {r['inside']:,} / {r['outside']:,} | {c['missed']} → {z['missed']} | {c['false']} → {z['false']} | {100 * c['balanced']:.3f}% → {100 * z['balanced']:.3f}%"
                    )
        a.extend(
            [
                "",
                f"[Checks excluding days within 0.5°C of an edge](climate-verified-{y}.json) · [All horizons](memory-{y}-scores.json)",
                "",
            ]
        )
    return "\n".join(a)


if __name__ == "__main__":
    (HERE / "thermal.md").write_text(generate(), encoding="utf8")
