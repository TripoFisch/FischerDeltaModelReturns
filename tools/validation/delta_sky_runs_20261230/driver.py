"""Build a research-only forecast stream. No observation-store access."""

from datetime import datetime, timezone
import json
import math

from availability import ISSUES, ROOT, HERE, cycle, stamp, eligible
from native import native
from single import NAMES, single

UNITS = dict(
    air_temperature="degC", dew_point="degC", wind_speed="m/s", cloud_cover="fraction"
)


def build():
    inputs = json.loads((HERE / "native.json").read_bytes())
    extracts = json.loads((HERE / "points.json").read_bytes())
    rows = {}
    summaries = {}
    for origin, ref, ext in zip(ISSUES, inputs, extracts, strict=True):
        run = cycle(origin)
        forecast, _, digest = single(origin)
        valid = forecast["hourly"]
        assert ext["sha256"] == digest and ref["issue"] == origin.isoformat()
        assert (
            len(ref["checks"]) == 2
            and max(abs(x["delta_c"]) for x in ref["checks"]) <= 0.3
        )
        _, _, atm, _ = eligible(origin)
        _, _, flux = native(origin)
        t0 = int(origin.timestamp())
        init = int(run.timestamp())
        clocks = sorted(h for h in set(atm) & set(flux) if h % 3 == 0)
        assert clocks == list(range(9, 343, 3))
        points = []
        publications = []
        for hour in clocks:
            t = init + 3600 * hour
            assert t0 < t <= t0 + 14 * 86400
            records = list(atm[hour].values()) + flux[hour]
            latest = max(x["at"] for x in records)
            assert datetime.fromisoformat(latest) < origin
            publications.append(latest)
            point = {"t": t}
            for key, label in NAMES.items():
                value = valid[key][hour]
                if value is None or not math.isfinite(value):
                    raise ValueError(f"No {label} for {run} step {hour}")
                point[label] = value / 100 if label == "cloud_cover" else value
            assert 0 <= point["cloud_cover"] <= 1 and point["wind_speed"] >= 0
            points.append(point)
        tag = origin.strftime("%m-%d")
        rows[tag] = dict(origin=t0, cycle=init, points=points)
        summaries[tag] = dict(
            origin=origin.isoformat(),
            cycle=run.isoformat(),
            point_digest=digest,
            last_noaa_receipt=max(publications),
            count=len(points),
            start_utc=datetime.fromtimestamp(points[0]["t"], timezone.utc).isoformat(),
            end_utc=datetime.fromtimestamp(points[-1]["t"], timezone.utc).isoformat(),
            first_lead_h=(points[0]["t"] - t0) // 3600,
            last_lead_h=(points[-1]["t"] - t0) // 3600,
            component_sha256=stamp(json.dumps(rows[tag], sort_keys=True).encode()),
        )
    return rows, summaries


if __name__ == "__main__":
    output, coverage = build()
    data = (json.dumps(output, indent=2, allow_nan=False) + "\n").encode()
    destination = ROOT / "driver.json"
    if destination.is_file():
        assert stamp(destination.read_bytes()) == stamp(data)
    else:
        with destination.open("xb") as file:
            file.write(data)
    receipt = dict(
        driver_sha256=stamp(data),
        grid="MTR/116,114",
        units=UNITS,
        interval_hours=3,
        coverage=coverage,
    )
    (HERE / "driver.json").write_text(
        json.dumps(receipt, indent=2, allow_nan=False) + "\n"
    )
    print(stamp(data), len(data))
    for date, row in coverage.items():
        print(
            date,
            row["count"],
            row["start_utc"],
            row["end_utc"],
            row["last_noaa_receipt"],
        )
