"""Audit CDEC measurement clocks and compare existing USGS discharge observations."""

import hashlib
import json
import os
from collections import Counter
from datetime import UTC, date, datetime
from pathlib import Path
from zipfile import ZipFile
from zoneinfo import ZoneInfo

import numpy as np
from forcing_source import NAMES
from source_hours import H, clock, measure, stamp

from spawn_inputs import ROOT, THERMAL, read, save

EXPECTED = tuple(NAMES) + ("SHA15", "ORO15")
CFS = 0.028316846592
USGS = {"KWK": "11370500", "BND": "11377100"}


def summary(values):
    v = np.array(values)
    if not v.size:
        return {"n": 0}
    return {
        "n": len(v),
        "mean": v.mean(),
        "mae": abs(v).mean(),
        "max": abs(v).max(),
        "p90": np.quantile(abs(v), 0.9),
    }


def audit(y):
    hours = clock(y)
    end = stamp(f"{y}-07-31")
    hours = hours[hours <= end]
    lower = hours[0]
    later = hours[0] + len(hours) * H
    outputs = {}
    counts = {k: Counter() for k in EXPECTED}
    table = {k: {} for k in EXPECTED}
    meta = read(f"source-{y}", THERMAL)
    with ZipFile(THERMAL / f"raw-{y}.zip") as z:
        for stem, rec in meta["receipts"].items():
            if stem[:10] > f"{y}-07-31":
                continue
            body = z.read(stem + ".json")
            assert hashlib.sha256(body).hexdigest() == rec["sha256"]
            for r in json.loads(body):
                sensor = int(r["SENSOR_NUM"])
                site = r["stationId"] + str(sensor)
                if site not in counts:
                    continue
                t = stamp(datetime.strptime(r["date"], "%Y-%m-%d %H:%M").isoformat())
                if not lower <= t < later:
                    continue
                c = counts[site]
                c[r["durCode"] + " " + r["units"].strip()] += 1
                c["date mismatch"] += int(r["date"] != r["obsDate"])
                if t % H:
                    c["off the hour"] += 1
                    continue
                v = measure(r, sensor)
                if v is None:
                    c["invalid"] += 1
                    continue
                flag = (r["dataFlag"] or "").strip()
                c["flag " + (flag or "empty")] += 1
                data = table[site]
                if t in data:
                    if v == data[t][0]:
                        c["repeated"] += 1
                    else:
                        c["conflict"] += 1
                        data[t] = (np.nan, "conflict")
                else:
                    data[t] = (v, flag)
    with np.load(THERMAL / f"water-{y}.npz", allow_pickle=False) as d:
        np.testing.assert_array_equal(d["hours"][: len(hours)], hours)
        for site, raw in table.items():
            vals, flags = zip(*(raw.get(t, (np.nan, "")) for t in hours), strict=True)
            v = np.array(vals)
            np.testing.assert_array_equal(d[site][: len(hours)], v)
            np.testing.assert_array_equal(d[site + "_flags"][: len(hours)], flags)
            n = np.isfinite(v).reshape(-1, 24).sum(-1)
            outputs[site] = {
                "counts": dict(counts[site]),
                "hours": len(v),
                "usable": np.isfinite(v).sum(),
                "days": len(n),
                "complete_days": (n == 24).sum(),
                "enough": (n >= 18).sum(),
                "flagged_hours": np.sum((np.asarray(flags) != "") & np.isfinite(v)),
            }
    return outputs


def check(p, site):
    assert (
        p["parameter_code"] == "00060"
        and p["monitoring_location_id"] == "USGS-" + USGS[site]
    )
    assert p["unit_of_measure"] == "ft^3/s"
    return p["approval_status"] + " " + str(p["qualifier"])


def daily():
    # CDEC PST day starts are one hour behind Pacific summer midnights.
    ledger = read("observations-fit", ROOT.parent / "bay_tributary_rain_20261229")
    cache = Path(os.environ["RAINCACHE"])
    local = {
        json.loads(r.read_bytes())["url"]: r.with_suffix("")
        for r in cache.glob("*.receipt")
    }
    out = {}
    for y in (2021, 2022):
        data = np.load(THERMAL / f"water-{y}.npz", allow_pickle=False)
        for site in USGS:
            rec = ledger[site]
            body = local[rec["url"]].read_bytes()
            assert hashlib.sha256(body).hexdigest() == rec["sha256"]
            diff = {i: [] for i in (0, 1, 2)}
            approved = {i: [] for i in diff}
            quality = Counter()
            for r in json.loads(body)["features"]:
                p = r["properties"]
                d = date.fromisoformat(p["time"])
                if d.year != y or not (5, 26) <= (d.month, d.day) <= (7, 30):
                    continue
                flag = check(p, site)
                assert p["statistic_id"] == "00003"
                quality[flag] += 1
                if not p["value"]:
                    continue
                value = float(p["value"]) * CFS
                t0 = datetime(
                    d.year, d.month, d.day, tzinfo=ZoneInfo("America/Los_Angeles")
                ).timestamp()
                assert stamp(d.isoformat()) == t0 + H
                i = np.searchsorted(data["hours"], t0)
                assert data["hours"][i] == t0
                for s, errors in diff.items():
                    z = data[site + "20"][i + s : i + s + 24]
                    if np.isfinite(z).all():
                        e = z.mean() - value
                        errors.append(e)
                        if flag == "Approved None":
                            approved[s].append(e)
            out[str(y) + site] = {
                "source": rec["sha256"],
                "flags": dict(quality),
                "all": {k: summary(v) for k, v in diff.items()},
                "approved": {k: summary(v) for k, v in approved.items()},
            }
    return out


def exact():
    z = np.load(THERMAL / "water-2024.npz", allow_pickle=False)
    out = {}
    metadata = read("usgs-sources", THERMAL)
    with ZipFile(THERMAL / "usgs-november.zip") as a:
        for site in USGS:
            d = a.read(site + ".json")
            assert hashlib.sha256(d).hexdigest() == metadata[site]["sha256"]
            diffs = {s: [] for s in (-1, 0, 1)}
            approved = {s: [] for s in diffs}
            flags = Counter()
            for f in json.loads(d)["features"]:
                p = f["properties"]
                status = check(p, site)
                t = datetime.fromisoformat(p["time"]).astimezone(UTC).timestamp()
                if not p["value"] or t % H:
                    continue
                flags[status] += 1
                i = np.searchsorted(z["hours"], t)
                assert z["hours"][i] == t
                for s, errors in diffs.items():
                    v = z[site + "20"][i + s]
                    if np.isfinite(v):
                        e = v - float(p["value"]) * CFS
                        errors.append(e)
                        if status == "Approved None":
                            approved[s].append(e)
            out[site] = {
                "flags": dict(flags),
                "all": {k: summary(v) for k, v in diffs.items()},
                "approved": {k: summary(v) for k, v in approved.items()},
            }
    return out


if __name__ == "__main__":
    save("gauge-audit", {y: audit(y) for y in (2021, 2022, 2023, 2024, 2026)})
    d = daily()
    q = exact()
    save("usgs-audit", {"training_summer": d, "november_2024": q})
    for k, v in {**d, **q}.items():
        print(
            k,
            v["flags"],
            {s: round(f["mae"], 3) for s, f in v["all"].items() if f["n"]},
        )
