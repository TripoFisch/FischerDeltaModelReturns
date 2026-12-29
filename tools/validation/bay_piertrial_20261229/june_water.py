"""Four public NOAA CO-OPS records with explicit budgets and no retry loop."""

import json
import sys
import time
from collections import Counter
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.parse import urlencode

import numpy as np
import requests

from pier_sources_fixed import (
    COORDS,
    PIERS,
    ST,
    YEARS,
    check,
    digest,
    identity,
    raw,
    save,
    start,
    target,
)

ROOT = ST / "water"
LIMIT = 5_000_000


def entries():
    for year in YEARS:
        for site in PIERS:
            a = start(year).replace(hour=0)
            b = a + timedelta(days=29)
            query = {
                "product": "water_temperature",
                "application": "Sturgeon_2.1.3_research",
                "begin_date": a.strftime("%Y%m%d"),
                "end_date": (b - timedelta(days=1)).strftime("%Y%m%d"),
                "station": site,
                "time_zone": "gmt",
                "units": "metric",
                "format": "json",
            }
            url = (
                "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?"
                + urlencode(query)
            )
            yield {
                "url": url,
                "site": site,
                "year": year,
                "a": a.isoformat(),
                "b": b.isoformat(),
                "file": f"{site}-June-{year}.json",
            }


def fetch(q):
    t = datetime.now(UTC)
    assert t.strftime("%Y-%m-%d") == "2026-12-29" and (13, 0) <= (t.hour, t.minute) < (
        13,
        30,
    )
    assert len(list(ROOT.glob("*.reserve"))) < 4
    name = ROOT / q["file"]
    marker = name.with_suffix(".reserve")
    note = name.with_suffix(".receipt")
    assert not marker.exists() and not name.exists() and not note.exists()
    marker.write_text(t.isoformat())
    r = {**q, "requested": t.isoformat(), "complete": False}
    try:
        with requests.get(
            q["url"],
            timeout=(12, 45),
            stream=True,
            allow_redirects=False,
            headers={
                "Accept-Encoding": "identity",
                "User-Agent": "Sturgeon thermal research 2.1.3",
            },
        ) as response:
            r.update(
                status=response.status_code,
                date=response.headers.get("Date"),
                revision=response.headers.get("Last-Modified"),
            )
            assert (
                r["status"] == 200
                and int(response.headers.get("Content-Length", "0")) <= LIMIT
            )
            data = bytearray()
            for v in response.iter_content(32768):
                assert len(data) + len(v) <= LIMIT
                data += v
            assert data.lstrip().startswith(b"{") and data.rstrip().endswith(b"}")
            with name.open("xb") as f:
                f.write(data)
            r.update(bytes=len(data), sha256=digest(name), complete=True)
    except (AssertionError, requests.RequestException) as exc:
        r["error"] = type(exc).__name__
    with note.open("x") as f:
        f.write(json.dumps(r, indent=2) + "\n")
    return r


def archive(live):
    assert not Path("water.json").exists()
    if live:
        assert not list(ROOT.glob("*.reserve"))
    assert len(check("issued")["cases"]) == 4
    identity("water")
    rows = []
    for q in entries():
        if live:
            if rows:
                time.sleep(5.0)
            r = fetch(q)
        else:
            r = raw((ROOT / q["file"]).with_suffix(".receipt"))
        assert all(r[k] == v for k, v in q.items())
        print(r["site"], r["year"], r.get("status"), r.get("bytes"), flush=True)
        rows.append(r)
        if not r["complete"]:
            break
        assert digest(ROOT / r["file"]) == r["sha256"]
    save("water", {"records": rows})


def frame(row, reveal):
    f = ROOT / row["file"]
    assert row["complete"] and digest(f) == row["sha256"]
    msg = raw(f)
    info = msg["metadata"]
    site = row["site"]
    assert site == info["id"]
    assert info["name"] == {"9414290": "San Francisco", "9414750": "Alameda"}[site]
    coords = list(map(float, (info["lon"], info["lat"])))
    assert np.array_equal(coords, COORDS[site])
    end = target(row["year"]) + timedelta(days=14)
    first = start(row["year"])
    n = 28 * 240
    data = np.full((n, 2), np.nan)
    data[:, 1] = 0
    stamps = np.zeros(n, int)
    flags = Counter()
    blanks = 0
    for item in msg["data"]:
        dt = datetime.strptime(item["t"], "%Y-%m-%d %H:%M").replace(tzinfo=UTC)
        lo, hi = map(datetime.fromisoformat, (row["a"], row["b"]))
        assert lo <= dt < hi and dt.minute % 6 == 0
        if dt < first or dt >= end:
            continue
        j = int((dt - first).total_seconds() // 360)
        stamps[j] += 1
        flag = str(item.get("f", "unknown")).replace(" ", "")
        flags[flag] += 1
        if item.get("v") is None or str(item.get("v")).strip() == "":
            blanks += 1
            continue
        value = float(item["v"]) if reveal else 0.0
        assert np.isfinite(value) and -5.0 < value < 50.0
        data[j] = value, float(flag == "0,0,0")
    data[stamps > 1, 0] = np.nan
    stats = {
        "site": site,
        "name": info["name"],
        "coords": coords,
        "first": first.isoformat(),
        "until": end.isoformat(),
        "count": int(stamps.sum()),
        "duplicates": int((stamps > 1).sum()),
        "missing": int((stamps == 0).sum()),
        "flags": dict(flags),
        "blanks": blanks,
        "valid": int(((data[:, 1] == 1) & np.isfinite(data[:, 0])).sum()),
    }
    return data, stats


def inventory():
    payload = check("water")["records"]
    assert len(payload) == 4
    rows = {r["file"]: frame(r, False)[1] for r in payload}
    for k, v in rows.items():
        print(k, v["valid"], v["blanks"])
    save("inventory", {"records": rows})


def thermometers():
    meta = check("inventory")["records"]
    for r in check("water")["records"]:
        data, details = frame(r, True)
        assert details == meta[r["file"]]
        yield r["year"], r["site"], data


if __name__ == "__main__":
    if sys.argv[1:] == ["--inventory"]:
        inventory()
    else:
        assert sys.argv[1:] in (["--approved"], ["--replay"])
        archive(sys.argv[1] == "--approved")
