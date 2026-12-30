"""Sensitivity to station datum confusion and unequal historical subsidence."""

import json
import numpy as np
from recession import HERE, bed, inventory, choices, check, states

days = ["1986-03-21", "1986-04-22", "1986-05-08", "1986-05-24"]
fraction = (bed - bed.min()) / np.ptp(bed)
cases = {
    "modern": bed,
    "lower_all": bed - 0.75 * 0.3048,
    "higher_all": bed + 0.75 * 0.3048,
}
for m in (0.2, 1.6):
    cases.update(
        {
            f"uniform_{m}": bed + m,
            f"lows_{m}": bed + (1 - fraction) * m,
            f"highs_{m}": bed + fraction * m,
        }
    )
out = dict(dates=days, sensitivity={}, range={})
for k, z in cases.items():
    out["sensitivity"][k] = {}
    for j, label in enumerate(choices):
        rows = inventory(z, days, j)
        assert all(r["eligible"] == len(z) for r in rows)
        for day, row in zip(days, rows, strict=True):
            folds = [check(z, states[day][j], t) for t in range(2)]
            row["equal_or_worse_folds"] = sum(not item["better"] for item in folds)
        out["sensitivity"][k][label] = rows
        if k.startswith(("uniform", "lower", "higher")):
            for a, b in zip(
                rows[1:], out["sensitivity"]["modern"][label][1:], strict=True
            ):
                assert abs(a["net_loss_m3_s"] - b["net_loss_m3_s"]) < 1.0e-7
for i, day in enumerate(days):
    all_rows = [
        pair[label][i] for pair in out["sensitivity"].values() for label in choices
    ]
    fields = ["h_m", "volume_m3", "below_modern_sill_m"]
    if i:
        fields.append("net_loss_m3_s")
    out["range"][day] = {
        k: [
            float(v) for v in (min(r[k] for r in all_rows), max(r[k] for r in all_rows))
        ]
        for k in fields
    }
    print(day, out["range"][day])
(HERE / "relief.json").write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")
