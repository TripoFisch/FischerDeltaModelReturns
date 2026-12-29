"""Retrieve only the public confirmation series for the final 332-hour case."""

import requests, time, hashlib, collections, csv, json, os, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from fdmr_adapters import cdec

SCR = Path(os.environ["SCR"])
HERE = Path(__file__).resolve().parent
ISSUE = int(datetime(2026, 11, 19, 12, tzinfo=timezone.utc).timestamp())
END = ISSUE + 332 * 3600


def stations():
    with open(HERE / "station-clocks.csv", newline="") as f:
        return [r["site"] for r in csv.DictReader(f) if r["case"] == "nov19"]


def acquire():
    sites = stations()
    assert (
        len(sites) == 43
        and len(set(sites)) == 43
        and all(len(s) == 3 and s.isalnum() for s in sites)
    )
    d = SCR / "observations"
    d.mkdir(exist_ok=True)
    for k in range(0, len(sites), 5):
        f = d / f"ec-{k}.json"
        if f.exists():
            continue
        params = dict(
            Stations=",".join(sites[k : k + 5]),
            SensorNums="100",
            dur_code="E",
            Start="2026-11-19",
            End="2026-12-03",
        )
        r = requests.get(cdec.BASE, params=params, timeout=70)
        r.raise_for_status()
        data = r.json()
        assert isinstance(data, list) and all(
            v["stationId"] in sites[k : k + 5] and v["SENSOR_NUM"] == 100 for v in data
        )
        f.write_bytes(r.content)
        f.with_suffix(".url").write_text(r.url)
        print(k, len(data), flush=True)
        time.sleep(1.5)


def public():
    refs = []
    obs = collections.defaultdict(dict)
    flags = collections.defaultdict(collections.Counter)
    reject = collections.Counter()
    d = SCR / "observations"
    for f in sorted(d.glob("ec-*.json")):
        rows = json.loads(f.read_bytes())
        refs.append(
            dict(
                url=f.with_suffix(".url").read_text(),
                sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
                size=len(rows),
            )
        )
        for row in rows:
            j = row["stationId"]
            t = cdec.to_utc(row["date"])
            if not ISSUE < t <= END:
                continue
            v = row["value"]
            if v is None or v in cdec.MISSING or not 1 <= float(v) <= 60000 or t % 900:
                reject[j] += 1
                continue
            assert row["units"].strip() in ("US/CM", "uS/cm")
            assert t not in obs[j] or obs[j][t].value == float(v)
            flag = (row.get("dataFlag") or "").strip()
            flags[j][flag or "none"] += 1
            obs[j][t] = cdec.Value(t, float(v), flag or None)
    assert len(refs) == 9
    return obs, dict(receipts=refs, discarded=reject, flags=flags)


if __name__ == "__main__":
    acquire()
    values, _ = public()
    print(len(values), "sites")
