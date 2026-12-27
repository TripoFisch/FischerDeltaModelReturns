"""Score the archived branch experiments against paired gauge readings in water-trials.zip."""

from pathlib import Path
from zipfile import ZipFile
from collections import defaultdict
import io
import numpy as np
import csv

root = Path(__file__).resolve().parent
with (
    ZipFile(root / "water-trials.zip") as archive,
    (root / "water-scores.csv").open("w", encoding="utf8", newline="") as dst,
):
    w = csv.writer(dst, lineterminator="\n")
    w.writerow(
        [
            "dates_december_2026",
            "field",
            "station",
            "channel",
            "unit",
            "model",
            "pairs",
            "rmse",
            "bias",
            "measured_negative",
            "model_negative",
            "wrong_direction",
        ]
    )
    for name in archive.namelist():
        dates = "5 to 10" if name.startswith("dec02") else "15 to 25"
        groups = defaultdict(list)
        rows = csv.DictReader(io.StringIO(archive.read(name).decode()))
        models = rows.fieldnames[5:]
        for row in rows:
            groups[row["field"], row["site"], row["channel"]].append(
                [float(row[k]) for k in rows.fieldnames[4:]]
            )
        print(dates, models)
        for field in ("level", "flow"):
            stats = []
            for (f, site, channel), values in groups.items():
                if f != field:
                    continue
                a = np.array(values)
                if field == "level":
                    a = 100 * (a - a.mean(0))
                err = a[:, 1:] - a[:, :1]
                rms = np.mean(err * err, 0) ** 0.5
                stats.append(rms)
                wrong = (a[:, 1:] * a[:, :1] < 0).sum(0)
                if site == "SUT":
                    print(
                        "SUT negative observed",
                        sum(a[:, 0] < 0),
                        "models",
                        np.sum(a[:, 1:] < 0, 0),
                    )
                if site in (
                    "SUT",
                    "SSS",
                    "SDC",
                    "GES",
                    "GSS",
                    "DLC",
                    "MDM",
                    "VCU",
                    "OLD",
                ):
                    print(site, len(a), rms.round(3))
                for k, key in enumerate(models):
                    flow = (
                        [
                            err[:, k].mean(),
                            sum(a[:, 0] < 0),
                            sum(a[:, k + 1] < 0),
                            wrong[k],
                        ]
                        if field == "flow"
                        else [""] * 4
                    )
                    w.writerow(
                        [
                            dates,
                            field,
                            site,
                            channel,
                            "m3/s" if field == "flow" else "cm",
                            key,
                            len(a),
                            rms[k],
                            *flow,
                        ]
                    )
            s = np.array(stats)
            print(
                field,
                len(s),
                "wins",
                np.sum(s[:, 1:] < s[:, :1], axis=0),
                "median",
                np.median(s[:, 1:] / s[:, :1], axis=0).round(5),
                "worst change %",
                ((np.max(s[:, 2:] / s[:, 1:2], 0) - 1) * 100).round(3),
            )
