"""Recover a final short interval from two overlapping native GFS means."""

from availability import ISSUES, HERE, cycle
from native import native, message
from single import single
from statistics import fmean
import json

result = []
for origin, h, step in [(ISSUES[0], 18, 1), (ISSUES[-1], 342, 3)]:
    run = cycle(origin)
    _, _, meta = native(origin, stride=1)
    source = single(origin)[0]["hourly"]["cloud_cover"]
    a, b = [
        message(run, k, meta[k], "TCDC", "entire atmosphere") for k in (h - step, h)
    ]
    assert a["unit"] == b["unit"] == "[%]"
    final = (6 * b["value"] - (6 - step) * a["value"]) / step
    point = source[h]
    reported = fmean(source[k] for k in range(h - 6 + step, h + 1, step))
    row = dict(
        run=run.isoformat(),
        hour=h,
        previous=a,
        whole=b,
        step_hours=step,
        last_interval_cloud=final,
        extracted_cloud=point,
        point_minus_interval=point - final,
        last_six_hours_mean=reported,
        mean_residual=reported - b["value"],
        passes=abs(point - final) <= 5,
    )
    print(h, final, point, reported, row["mean_residual"])
    result.append(row)
(HERE / "cloud.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
