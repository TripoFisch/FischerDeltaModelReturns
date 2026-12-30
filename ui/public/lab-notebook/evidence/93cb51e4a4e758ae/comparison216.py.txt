"""Cross-check state and federal stage scales, preserving ambiguous clocks."""

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import numpy as np

from state216 import get_day, file, src, dates
from sources216 import HERE, read, report, digest
from water216 import get
from hydro216 import bracket

ZONES = {
    "standard": timezone(timedelta(hours=-8)),
    "seasonal": ZoneInfo("America/Los_Angeles"),
}


def clock(raw, zone, t):
    rows = []
    for r in raw:
        assert r["stationId"] == "YBY" and r["SENSOR_NUM"] == 1 and r["durCode"] == "E"
        assert r["units"] == "FEET" and r["sensorType"] == "RIV STG"
        if r["value"] == None or r["value"] < -100 or r["dataFlag"].strip():
            continue
        at = datetime.strptime(r["obsDate"], "%Y-%m-%d %H:%M").replace(tzinfo=zone)
        if abs((t - at).total_seconds()) <= 2700:
            rows.append(((at - t).total_seconds(), float(r["value"])))
    # Only state observations with a blank quality flag are admitted.
    offsets = dict(rows)
    assert len(offsets) == len(rows)
    before = [k for k in offsets if -1800 <= k <= 0]
    after = [k for k in offsets if 0 <= k <= 1800]
    if not before or not after:
        return dict(
            supported=False, missing="bracket", available=len(rows), excluded=[]
        )
    a, b = max(before), min(after)
    assert b > a
    value = (offsets[a] * b - offsets[b] * a) / (b - a)
    return dict(
        supported=True,
        prior_s=a,
        later_s=b,
        prior=offsets[a],
        later=offsets[b],
        value=value,
        excluded=[],
    )


def run():
    root = read(HERE / "reference.json")
    result = dict(ref=digest(HERE / "reference.json"), series={}, summary={})
    for day, t in sorted(dates().items()):
        stage = bracket(t, get(t), "00065")
        assert stage["supported"]
        values = get_day(day, "E")
        assert len(values) == 97
        case = result["series"][day] = dict(
            utc=t.isoformat(),
            source=src(day, "E"),
            sha256=digest(file(day, "E")),
            federal_ft=stage["value"],
        )
        for key, zone in ZONES.items():
            measured = clock(values, zone, t)
            if measured["supported"]:
                measured["signed_ft"] = measured["value"] - stage["value"]
                measured["alternate_ngvd_ft"] = (
                    measured["signed_ft"] - root["reference_ft"]
                )
            case[key] = measured
    for year in ("2017", "2019", "2023", "all"):
        summary = result["summary"][year] = {}
        for key in ZONES:
            vals = np.array(
                [
                    row[key]["signed_ft"]
                    for d, row in result["series"].items()
                    if (d.startswith(year) or year == "all") and row[key]["supported"]
                ]
            )
            if len(vals):
                summary[key] = dict(
                    n=len(vals),
                    median_ft=float(np.median(vals)),
                    mae_ft=float(np.mean(abs(vals))),
                    worst_ft=float(max(abs(vals))),
                    alternate_median_ft=float(np.median(vals - root["reference_ft"])),
                    supported=bool(abs(np.median(vals)) < 0.1 and max(abs(vals)) < 0.5),
                )
    return result


if __name__ == "__main__":
    assert __debug__
    data = run()
    print(data["summary"])
    report(data, "gauge")
