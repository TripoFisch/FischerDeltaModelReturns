"""Pulse timing and water volumes of the previously identified event only."""

import datetime as dt
import hashlib
import json
from zipfile import ZipFile

import numpy as np

from archive_rain import DATES, IDS, iso
from gauges_rain import CFS, series
from issued_rain import native
from supply import CACHE, HERE, digest, save


def utc(day):
    return dt.datetime(2024, 11, day, 8, tzinfo=dt.UTC)


def observed():
    source = HERE.parent / "bay_thermal_source_20261229"
    file = source / "usgs-november.zip"
    ledger = json.loads((source / "usgs-sources.json").read_bytes())
    assert (
        digest(file)
        == json.loads((source / "receipts.json").read_bytes())["separate"][file.name]
    )
    hourly = {}
    with ZipFile(file) as z:
        for name in IDS:
            raw = z.read(name + ".json")
            assert hashlib.sha256(raw).hexdigest() == ledger[name]["sha256"]
            data = {}
            for f in json.loads(raw)["features"]:
                p = f["properties"]
                t = dt.datetime.fromisoformat(p["time"])
                if t.minute or t.second or not p["value"]:
                    continue
                data[t] = float(p["value"]) * CFS
            hourly[name] = data
    return hourly


def main():
    from datetime import timedelta as step

    seen = observed()
    official = series("dev")[0]
    reference = {}
    start = utc(21)
    h = [start + step(hours=i) for i in range(168)]
    daily_days = [t.date() for t in h[::24]]
    for j, name in enumerate(IDS):
        raw = seen[name]
        hourly = np.array([raw[t] for t in h])
        mean = np.array([official[d][j + 2] for d in daily_days])
        k = int(np.argmax(mean))
        exact = hourly.reshape(7, 24).mean(1)
        end = np.array([raw[t + step(hours=1)] for t in h]).reshape(7, 24).mean(1)
        reference[name] = {
            "max_hour": h[int(hourly.argmax())].isoformat(),
            "peak_hourly": float(hourly.max()),
            "peak_day_pst": daily_days[k].isoformat(),
            "peak_daily": float(mean[k]),
            "peak_00_23": float(exact[k]),
            "peak_01_24": float(end[k]),
            "mean_abs_00": float(np.mean(abs(exact - mean))),
            "mean_abs_01": float(np.mean(abs(end - mean))),
            "volume_Mm3": float(mean.sum() * 0.0864),
        }
    output = {}
    with np.load(CACHE / "dev.npz") as z:
        for i, day in enumerate(DATES["dev"]):
            issue = iso(day)
            launch = issue + step(hours=20)
            if launch >= start + step(hours=168):
                continue
            f = {k: native(day, "dev", k) for k in ("hefs", "det")}
            available = [t for t in h if launch <= t < launch + step(days=14)]
            peak = {}
            for j, name in enumerate(IDS):
                detail = peak[name] = {}
                obs = np.array([seen[name][t] for t in available])
                for model, (native_values, meta) in f.items():
                    if native_values is None:
                        continue
                    indices = [
                        int((t - issue).total_seconds() / 3600) for t in available
                    ]
                    prediction = native_values[indices, j, :].mean(1)
                    if not np.isfinite(prediction).all():
                        detail[model] = {
                            "incomplete_hours": int(np.isnan(prediction).sum())
                        }
                        continue
                    point = int(prediction.argmax())
                    detail[model] = {
                        "peak_error_hours": point - int(obs.argmax()),
                        "peak": float(prediction.max()),
                        "available_hours": len(available),
                        "rmse": float(np.sqrt(np.mean((prediction - obs) ** 2))),
                        "lead_to_peak_at_source_h": indices[int(obs.argmax())]
                        - meta["published_hours"],
                        "lead_to_peak_at_launch_h": indices[int(obs.argmax())] - 20,
                    }

                d = [int((t - launch).total_seconds() / 86400) for t in available[::24]]
                truth = z["observed"][i, d, j]
                for key in z:
                    if key.startswith("bounds") or key in {
                        "estimated",
                        "issues",
                        "stations",
                    }:
                        continue
                    m = z[key][i, d, j]
                    if not np.isfinite(m).all():
                        continue
                    detail[key] = {
                        "peak_bias": float(m.max() - truth.max()),
                        "max_day_offset": int(np.argmax(m) - np.argmax(truth)),
                        "volume_bias_Mm3": float(np.sum(m - truth) * 0.0864),
                        "days": len(d),
                    }
            output[day] = peak
    save("november-peak.json", {"observed": reference, "issued": output})
    for name, v in reference.items():
        print(name, v)


if __name__ == "__main__":
    main()
