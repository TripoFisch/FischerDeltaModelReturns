"""Trace derived series, daily release reports and same-instrument gaps."""

import csv
import json
import re
from collections import Counter
from datetime import datetime

import numpy as np

from gl_extra import RAW, check, receipts
from gl_ledger import median
from gl_source import (
    CACHE,
    CFS,
    DAY,
    YEARS,
    H,
    blocks,
    iso,
    openings,
    report,
    save,
    stamp,
)


def lineage():
    result = {}
    for name in ("GRL", "THA"):
        doc = (CACHE["BIOCACHE"] / f"station-{name}.bin").read_text()
        rows = []
        for p in re.findall("<tr[^>]*>(.*?)</tr>", doc, flags=re.DOTALL):
            cells = [
                " ".join(re.sub("<.*?>", " ", u, flags=re.DOTALL).split())
                for u in re.findall("<td[^>]*>(.*?)</td>", p, flags=re.DOTALL)
            ]
            if len(cells) == 6 and cells[1] in ("1", "20", "41", "85", "14"):
                rows.append(cells)
        assert rows
        result[name] = rows
    return result


def agency():
    catalog = {}
    status = {}
    for path in sorted(RAW.glob("*.bin")):
        if path.name.startswith("release"):
            continue
        for v in json.loads(path.read_bytes()):
            site = v["stationId"]
            sensor = v["SENSOR_NUM"]
            code = v["durCode"]
            assert v["date"] == v["obsDate"]
            group = site + str(sensor) + code
            assert group in ("THA85D", "GRL41D", "GRL1H", "GRL20H", "GRL14E")
            assert v["units"].strip() == {1: "FEET", 14: "VOLTS"}.get(sensor, "CFS")
            t = stamp(datetime.strptime(v["date"], "%Y-%m-%d %H:%M").isoformat())
            assert t not in catalog.setdefault(group, {})
            value = v["value"]
            good = value is not None and value not in (-9997, -9998, -9999)
            catalog[group][t] = value if good else np.nan
            status.setdefault(group, Counter())[
                (v["dataFlag"] or "").strip() or "blank" if good else "missing"
            ] += 1
    return catalog, status


def calendar(y, r):
    t, a, *_ = openings(y)
    rows = {}
    metrics = {}
    start = stamp(f"{y}-05-12")
    end = stamp(f"{y}-07-31")
    for key, src in (("total", "THA85D"), ("branch", "THA85D"), ("flow", "GRL41D")):
        x = a[key] / CFS
        doc = {}
        for shift in (-24, -1, 0, 1, 24):
            index = np.arange(start, end, DAY)
            ref = np.array([r[src].get(h, np.nan) for h in index])
            series = np.full((len(index), 24), np.nan)
            ks = np.searchsorted(t, index + H) + shift
            for i, j in enumerate(ks):
                if j >= 0 and j + 24 <= len(t):
                    series[i] = x[j : j + 24]
            n = np.isfinite(series).sum(axis=1)
            departure = np.nansum(series, axis=1) / np.maximum(n, 1) - ref
            doc[str(shift)] = {
                "complete": report(departure[n == 24]),
                "mostly": report(departure[n >= 18]),
            }
            if shift != 0:
                continue
            reconciled = [
                [i, dt]
                for i, dt in enumerate(index)
                if stamp(f"{y}-06-01") <= dt < stamp(f"{y}-07-01")
            ]
            for i, dt in reconciled:
                name = iso(dt)[:10]
                rows.setdefault(name, {})[key] = {
                    "raw_daily": ref[i] if np.isfinite(ref[i]) else None,
                    "n": n[i],
                    "observed_mean": np.nansum(series[i]) / n[i] if n[i] else None,
                    "missing_as_zero_sensitivity": np.nansum(series[i]) / 24.0,
                }
            hold = (index >= stamp(f"{y}-06-15")) & (index <= stamp(f"{y}-06-21"))
            doc["June15_21"] = report(departure[hold & (n >= 18)])
        metrics[key] = doc
    return {"metrics": metrics, "June": rows}


def release():
    with (RAW / "release-2023.bin").open(encoding="utf-8-sig", newline="") as f:
        table = list(csv.DictReader(f))
    t, a, *_ = openings(2023)
    csvt = []
    csvq = []
    flags = Counter()
    for v in table:
        assert (
            v["STATION_ID"] == "THA"
            and v["DURATION"] == "H"
            and v["SENSOR_NUMBER"] == "85"
        )
        assert v["UNITS"].strip() == "CFS" and v["DATE TIME"] == v["OBS DATE"]
        at = stamp(datetime.strptime(v["DATE TIME"], "%Y%m%d %H%M").isoformat())
        csvt.append(at)
        try:
            q = float(v["VALUE"])
        except ValueError:
            q = np.nan
        csvq.append(q if q >= 0 else np.nan)
        flags[v["DATA_FLAG"].strip() or "blank"] += 1
    assert len(csvt) == len(set(csvt))
    idx = np.searchsorted(t, csvt)
    assert np.array_equal(t[idx], csvt)
    out = {
        "flags": flags,
        "start": table[0]["DATE TIME"],
        "end": table[-1]["DATE TIME"],
        "n": len(table),
    }
    for h in (-2, -1, 0, 1, 2):
        e = a["total"][idx + h] / CFS - np.array(csvq)
        out[str(h)] = {"cfs": report(e), "exact": (abs(e) < 1e-8).sum()}
    return out


def battery(r):
    t, a, _, ts, z, _, _ = openings(2026)
    b = np.array([r["GRL14E"].get(h, np.nan) for h in ts])
    span = (t >= stamp("2026-06-01")) & (t < stamp("2026-06-30"))
    out = {}
    for k, code, unit in (("flow", "GRL20H", CFS), ("stage", "GRL1H", 0.3048)):
        v = np.array([r[code].get(h, np.nan) for h in t])
        exact = z[k][3::4] / unit
        complete = z[k].reshape(-1, 4) / unit
        mean = complete.mean(axis=1)
        out[k] = {
            "exact": report((exact - v)[span]),
            "quarter_mean": report((mean - v)[span]),
            "hourly_not_event": (np.isfinite(v) & ~np.isfinite(exact) & span).sum(),
            "event_not_hourly": (~np.isfinite(v) & np.isfinite(exact) & span).sum(),
        }
    status = []
    for idx in blocks(t, span & ~np.isfinite(a["flow"])):
        if len(idx) < 3:
            continue
        first, last = idx[0], idx[-1]

        def snapshot(j):
            return {
                "time": iso(t[j]),
                "Q_cfs": a["flow"][j] / CFS if np.isfinite(a["flow"][j]) else None,
                "feet": a["stage"][j] / 0.3048 if np.isfinite(a["stage"][j]) else None,
                "supply_V": median(b[j * 4 : (j + 1) * 4]),
            }

        data = b[first * 4 : last * 4 + 4]
        status.append(
            {
                "start": iso(t[first]),
                "last": iso(t[last]),
                "hours": len(idx),
                "stage_count": np.isfinite(a["stage"][idx]).sum(),
                "battery_available": np.isfinite(data).sum(),
                "battery_median_V": median(data),
                "before": snapshot(first - 1),
                "after": snapshot(last + 1),
                "control_changes_cfs": {
                    k: (a[k][last + 1] - a[k][first - 1]) / CFS
                    if np.isfinite(a[k][last + 1] + a[k][first - 1])
                    else None
                    for k in ("below", "total", "branch")
                },
            }
        )
    out["gaps"] = status
    return out


if __name__ == "__main__":
    check()
    r, quality = agency()
    save(
        "accounting",
        {
            "lineage": lineage(),
            "flags": quality,
            "receipts": receipts(),
            "battery": battery(r),
            "CSV": release(),
            "daily": {y: calendar(y, r) for y in YEARS},
        },
    )
