"""Recreate the month-level summaries without repeating the hydraulic fits."""

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / (name + ".json")).read_text())


def compare(groups, primary, control):
    available = [s["scores"] for s in groups if "scores" in s]
    x = np.array([s[primary]["rmse"] for s in available])
    y = np.array([s[control]["rmse"] for s in available])
    delta = y - x
    leave = (delta.sum() - delta) / (len(delta) - 1)
    passes = sum(s[primary]["pass"] for s in available)
    print(
        primary,
        control,
        len(x),
        f"{y.mean():.3f} -> {x.mean():.3f}",
        int((x < y).sum()),
        passes,
        f"leave-one-month gains {leave.min():.3f} to {leave.max():.3f}",
    )


def main():
    near = read("intake")
    complete = read("notice")
    reduced = read("bypass")
    wave = read("responses")
    for offset in ("+0", "-1", "+1"):
        for station in ("old", "middle"):
            groups = [v[station + "-" + offset] for v in wave.values()]
            print(offset, station)
            compare(groups, "delayed", "linear")
            compare(groups, "split", "linear")
    compare([v["main"] for v in near.values()], "surge", "lag")
    for lead in ("15min-15min", "60min-15min"):
        print(lead)
        for records, key in ((complete, "near"), (reduced, "three")):
            groups = [v[lead] for v in records.values()]
            compare(groups, key, "hold")
            compare(groups, key, "local")
    d = read("patterns")
    for year in ("2026", "2024", "2023", "2022"):
        first = d[year + "-07"]["all"]
        last = d[year + ("-11" if year == "2026" else "-02")]["all"]
        for measure, field in (("raw", "negative_share"), ("anomaly", "skew")):
            change = {
                k: first[k][measure][field] - last[k][measure][field]
                for k in ("grant", "old", "middle")
            }
            print(
                year,
                field,
                "July minus comparison, Grant alone then net of each reference",
                *(
                    round(x, 5)
                    for x in (
                        change["grant"],
                        change["grant"] - change["old"],
                        change["grant"] - change["middle"],
                    )
                ),
            )


if __name__ == "__main__":
    main()
