"""Paired station contrasts. Preserve the original clocks and sign conventions."""

import json
import sys
from pathlib import Path

import numpy as np
from components import pair, read, screen, storage
from water import CASES, SITES


def compare(folder):
    data = {}
    for date in CASES:
        x = np.load(folder / (date + ".npz"))
        raw, _ = read(folder, date)
        records, _ = screen(raw, x["clock"])
        controls = {}
        for name, k in (("z", 1), ("q", 20)):
            for station in SITES:
                if station == "TRN":
                    continue
                m = x["TRN" + name]
                n = x[station + name]
                u, v = records["TRN", k], records[station, k]
                ok = np.isfinite(m + n + u + v)
                t = pair(np.where(ok, m, np.nan), u)
                other = pair(np.where(ok, n, np.nan), v)
                difference = None
                if (
                    t.get("delay_minutes") is not None
                    and other.get("delay_minutes") is not None
                ):
                    difference = t["delay_minutes"] - other["delay_minutes"]
                controls[station + "_" + name] = {
                    "paired": int(ok.sum()),
                    "trn_minus_control_minutes": difference,
                }
                if name == "z" and difference is not None:
                    cross = controls[station + "_" + name]
                    cross["measured_trn_relative_minutes"] = pair(
                        np.where(ok, u, np.nan), v
                    )["delay_minutes"]
                    cross["modeled_trn_relative_minutes"] = pair(
                        np.where(ok, m, np.nan), n
                    )["delay_minutes"]
        extra = {}
        for label, stage in (
            ("modeled", x["TRNz"]),
            ("rough_ready", records["RRI", 1]),
        ):
            extra[label] = storage(x["TRNq"], records["TRN", 20], stage)
        data[date] = {
            "contrasts": controls,
            "alternative_stage": extra,
            "different_time_labels": sum(
                r["date"] != r["obsDate"]
                for r in raw
                if r["stationId"] == "TRN" and r["SENSOR_NUM"] in (1, 20, 21)
            ),
        }
    return data


if __name__ == "__main__":
    r = compare(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(r, indent=2, allow_nan=False) + "\n")
    for name in next(iter(r.values()))["contrasts"]:
        values = [x["contrasts"][name]["trn_minus_control_minutes"] for x in r.values()]
        if all(x is not None for x in values):
            print(
                name,
                np.round(values, 1),
                round(np.median(values[:5]), 2),
                round(np.median(values[5:]), 2),
            )
    for site in ("RRI_z", "MDM_z", "HOL_z"):
        print(
            site,
            "measured",
            [
                round(float(row["contrasts"][site]["measured_trn_relative_minutes"]), 2)
                for row in r.values()
            ],
        )
        print(
            site,
            "modeled",
            [
                round(float(row["contrasts"][site]["modeled_trn_relative_minutes"]), 2)
                for row in r.values()
            ],
        )
    for alt in ("modeled", "rough_ready"):
        print(
            alt,
            [
                round(x["alternative_stage"][alt]["extra_storage_angle_deg"], 1)
                for x in r.values()
            ],
        )
    print("timestamp conflicts", sum(x["different_time_labels"] for x in r.values()))
