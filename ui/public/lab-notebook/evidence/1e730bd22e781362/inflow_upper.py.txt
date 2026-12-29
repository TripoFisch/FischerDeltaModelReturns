"""Separate later stream observations. No forecast reads this file or its data."""

import hashlib
import json
from collections import Counter
from datetime import UTC, datetime
from zipfile import ZipFile

import numpy as np

from collect_source import HERE, read, save
from collect_upper import PACK, STATIONS
from freeze_source import verify
from source_hours import DAY, H, stamp


def streams():
    ledger = read("usgs-sources.json")
    sites = {}
    flags = {}
    with ZipFile(PACK) as src:
        for name in STATIONS:
            body = src.read(name + ".json")
            assert ledger[name]["sha256"] == hashlib.sha256(body).hexdigest()
            rows = json.loads(body)["features"]
            times = sites[name] = {}
            conditions = flags[name] = Counter()
            for row in rows:
                v = row["properties"]
                assert v["unit_of_measure"] == "ft^3/s"
                t = int(datetime.fromisoformat(v["time"]).timestamp())
                if t % H != 0:
                    continue
                if v["value"] is None:
                    continue
                q = float(v["value"]) * 0.028316846592
                if not 0 <= q <= 20000:
                    continue
                if t in times:
                    assert times[t] == q
                conditions[str(v["approval_status"]) + " " + str(v["qualifier"])] += 1
                times[t] = q
    return sites, flags


def day(t):
    return datetime.fromtimestamp(int(t), UTC).date().isoformat()


def fraction(t, observations):
    gauge = observations["BND"]
    supply = sum(observations[m] for m in observations if m != "BND")
    upstream = observations["KWK"]
    laterals = supply - upstream
    metrics = {}
    start = stamp("2024-11-22")
    for d in (0, 1):
        observed = np.arange(d, len(t))
        take = observed[(t[observed] >= start) & (t[observed] < start + 7 * DAY)]
        required = np.isfinite(gauge[take]) & np.isfinite(supply[take - d])
        dest = take[required]
        origin = dest - d
        upstream_volume = np.sum(upstream[origin]) * DAY
        downstream_volume = np.sum(gauge[dest]) * DAY
        local_volume = np.sum(laterals[origin]) * DAY
        metrics[str(d)] = {
            "n": len(dest),
            "keswick": upstream_volume,
            "bend": downstream_volume,
            "tributaries": local_volume,
            "unexplained": downstream_volume - upstream_volume - local_volume,
            "shares": {
                m: np.sum(v[origin]) * DAY
                for m, v in observations.items()
                if m not in ("BND", "KWK")
            },
        }
    return metrics


def main():
    verify()
    v, flags = streams()
    t = np.arange(stamp("2024-11-15"), stamp("2024-12-01"), DAY)
    daily = {}
    records = {}
    for m, data in v.items():
        h = np.array(
            [[data.get(int(end) - lag * H, np.nan) for lag in range(24)] for end in t]
        )
        supported = np.isfinite(h).sum(-1)
        avg = daily[m] = np.where(
            supported >= 18, np.nansum(h, axis=-1) / np.maximum(1, supported), np.nan
        )
        records[m] = {
            "peak": day(t[np.nanargmax(avg)]),
            "mean": np.nanmax(avg),
            "averages": {
                day(a): {"hours": n, "mean": q if np.isfinite(q) else None}
                for a, n, q in zip(t, supported, avg, strict=True)
            },
        }
    checks = {}
    with np.load(HERE / "water-2024.npz") as cdec:
        for m in ("KWK", "BND"):
            other = v[m]
            z = cdec[m + "20"]
            u = cdec["hours"]
            errors = np.array(
                [
                    a - other[b]
                    for b, a in zip(u, z, strict=True)
                    if b in other and np.isfinite(a)
                ]
            )
            checks[m] = {
                "n": len(errors),
                "rmse": np.mean(errors**2) ** 0.5,
                "mae": np.mean(abs(errors)),
                "within_one": np.sum(abs(errors) <= 1),
                "bias": errors.mean(),
                "largest": np.max(abs(errors)),
            }
    report = {
        "hours": flags,
        "records": records,
        "check": checks,
        "event": fraction(t, daily),
    }
    save("tributary-diagnostic.json", report)
    print(checks)
    for m, r in records.items():
        print(m, r["peak"], round(float(r["mean"]), 2))
    for k, z in report["event"].items():
        print(
            k,
            {
                m: round(float(v) / 1e6, 2)
                for m, v in z.items()
                if m not in ("n", "shares")
            },
            z["n"],
            {m: round(float(v) / 1e6, 2) for m, v in z["shares"].items()},
        )


if __name__ == "__main__":
    main()
