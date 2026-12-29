"""Weekly exposure summaries and pass conditions with matched targets."""

import numpy as np

from qh_measure import THRESHOLD, above


def weeks(z, p):
    out = {}
    for label, w in (("first", slice(0, 7)), ("second", slice(7, 14))):
        actual = z["hours"][:, w]
        mask = np.isfinite(actual).all((1, 2)) & np.isfinite(
            np.stack([v[:, w] for v in p.values()])
        ).all((0, 2, 3))

        def totals(v, mask=mask):
            a = v[mask]
            return {
                "hours": above(a).sum((1, 2)),
                "degrees": np.maximum(a - THRESHOLD, 0.0).sum((1, 2)),
            }

        target = totals(actual)
        methods = {}
        for k, v in p.items():
            simulated = totals(v[:, w])
            row = {}
            for field, seen in target.items():
                delta = simulated[field] - seen
                row[field] = {
                    "mae": abs(delta).mean(),
                    "bias": delta.mean(),
                    "rmse": np.sqrt((delta**2).mean()),
                }
            methods[k] = row
        out[label] = {
            "n": mask.sum(),
            "positive": (target["hours"] > 0).sum(),
            "total_dates": np.unique(z["dates"][mask, w]).size,
            "scores": methods,
        }
    return out


def tests(main, stress, band):
    result = {}
    for base in ("cycle", "mean"):
        record = {}
        for lead in ("all", "day14"):
            a = main[lead]["scores"]
            for metric in ("sixth", "hourly"):
                record[lead + "_" + metric] = (
                    a["parcel"][metric]["rmse"] < a[base][metric]["rmse"]
                )
                for k in ("civil", "embargo", "spaced"):
                    b = stress[k][lead]["scores"]
                    record[lead + "_" + k + "_" + metric] = (
                        b["parcel"][metric]["rmse"] <= b[base][metric]["rmse"] + 0.05
                    )
            for quantity in ("miss", "false"):
                record[lead + "_" + quantity] = (
                    a["parcel"]["event"][quantity] <= a[base]["event"][quantity]
                )
            for metric in ("interval_score", "brier"):
                record[lead + "_" + metric] = (
                    band["parcel"][lead][metric] < band[base][lead][metric]
                )
            record[lead + "_coverage"] = (
                0.75 <= band["parcel"][lead]["coverage"] <= 0.85
            )
        result[base] = {"checks": record, "all": all(record.values())}
    return result
