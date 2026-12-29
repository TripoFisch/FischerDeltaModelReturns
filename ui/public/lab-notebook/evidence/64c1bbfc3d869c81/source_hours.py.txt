"""Validate the archive and preserve the exact hourly support in a compact file."""

import gzip
import hashlib
import json
import sys
from collections import Counter
from datetime import UTC, datetime

import numpy as np

from collect_source import CHALLENGE, DEV, FIT, HERE, RAW, REQUESTS, batches, save

H = 3600
DAY = 24 * H
TEMP = ("KWK", "CCR", "BSF", "BND", "RDB", "FTA", "FOW", "GRL")
FLOW = ("KWK", "BND", "RDB", "THA", "GRL")
GROUPS = {
    "sac-temp": TEMP[:5],
    "feather-temp": TEMP[5:],
    "sac-flow": FLOW[:3],
    "feather-flow": FLOW[3:],
}


def stamp(d):
    return int(datetime.fromisoformat(d).replace(tzinfo=UTC).timestamp()) + 8 * H


def clock(y):
    return np.arange(stamp(f"{y}-05-12") + H, stamp(f"{y}-12-03") + 1, H)


def measure(v, sensor):
    value = v["value"]
    if value is None or value in (-9999, -9998, -9997):
        return None
    if sensor == 25:
        unit = v["units"].strip()
        assert unit in ("DEG F", "DEG C"), unit
        temp = (value - 32) * 5 / 9 if unit == "DEG F" else value
        return temp if 0.5 <= temp <= 35 else None
    if sensor == 15:
        assert v["units"].strip() == "AF"
        amount = value * 1233.48183754752
        return amount if 0 <= amount <= 1e11 else None
    assert sensor in (20, 85) and v["units"].strip() == "CFS"
    q = value * 0.028316846592
    return q if 0 <= q <= 20000 else None


def unpack(y):
    hours = clock(y)
    t0, t1 = hours[[0, -1]]
    table = {s + str(n): {} for sites, n, _, _ in REQUESTS for s in sites}
    quality = {k: Counter() for k in table}
    receipt = {}
    for key, url, sites, sensor, duration in batches(y):
        content = gzip.decompress((RAW / (key + ".json.gz")).read_bytes())
        rows = json.loads(content)
        receipt[key] = {
            "url": url,
            "bytes": len(content),
            "sha256": hashlib.sha256(content).hexdigest(),
            "rows": len(rows),
        }
        for v in rows:
            site = v["stationId"]
            assert (
                site in sites
                and v["durCode"] == duration
                and int(v["SENSOR_NUM"]) == sensor
            )
            name = site + str(sensor)
            log = quality[name]
            t = (
                int(
                    datetime.strptime(v["date"], "%Y-%m-%d %H:%M")
                    .replace(tzinfo=UTC)
                    .timestamp()
                )
                + 8 * H
            )
            if t % H != 0 or not t0 <= t <= t1:
                continue
            log["rows"] += 1
            value = measure(v, sensor)
            if value is None:
                log["invalid"] += 1
                continue
            flag = (v["dataFlag"] or "").strip()
            log["flag-" + (flag or "empty")] += 1
            r = table[name]
            if t in r:
                if r[t][0] != value:
                    r[t] = (np.nan, "conflict")
                    log["conflicts"] += 1
                else:
                    log["duplicates"] += 1
            else:
                r[t] = (value, flag)

    package = {"hours": hours}
    for name, r in table.items():
        values, flags = zip(*(r.get(t, (np.nan, "")) for t in hours), strict=True)
        z = package[name] = np.array(values, float)
        package[name + "_flags"] = np.array(flags)
        q = quality[name]
        q["valid"] = np.isfinite(z).sum()
        q["days"] = np.sum(np.isfinite(z).reshape(-1, 24).sum(-1) >= 18)
    np.savez_compressed(HERE / f"water-{y}.npz", **package)
    save(f"source-{y}.json", {"receipts": receipt, "coverage": quality})
    print(y, [(k, int(q["days"])) for k, q in quality.items()])


if __name__ == "__main__":
    if sys.argv[1:] == ["development"]:
        for y in (*FIT, DEV):
            unpack(y)
    elif sys.argv[1:] == ["challenge"]:
        from freeze_source import verify

        verify()
        for y in CHALLENGE:
            unpack(y)
    else:
        raise ValueError("Specify development or challenge.")
