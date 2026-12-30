"""Check the archived fork observations against later public CDEC pages."""
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys

import numpy as np

from fdmr_adapters.cdec import MISSING, to_utc
from fdmr_adapters.units import CFS, FT
from fork_grade import observe
from fork_project import OLD, DATES as CASES, SITES as CODES
from get_meter import SITES, DATES, sha, requests

SENSORS = {1: ("FEET", FT), 20: ("CFS", CFS), 21: ("FT/SEC", FT)}
AXES = OLD.parent / "bay_channel_shapes_20261228" / "forks.json"
PIN = "46d539a67f7eaa6e5bc9bd1ac2d77056b24f94c1c06c42f07b2af6382ada08d0"


def times(key):
    a, b = [int(datetime.fromisoformat(d).replace(tzinfo=timezone.utc).timestamp()) + 28800
            for d in DATES[key]]
    t = np.arange(a + 900, b + 1, 900)
    assert len(t) == 1344
    return t


def parse(rows, t):
    info = Counter()
    series = {(s, k): np.full(len(t), np.nan) for s in SITES for k in SENSORS}
    keys = set()
    for row in rows:
        s, k = row["stationId"], row["SENSOR_NUM"]
        unit, factor = SENSORS[k]
        assert s in SITES and row["durCode"] == "E" and row["units"] == unit
        assert row["date"] == row["obsDate"]
        ts = to_utc(row["date"])
        if not t[0] <= ts <= t[-1]:
            info["outside"] += 1
            continue
        idx = int(np.searchsorted(t, ts))
        assert t[idx] == ts and (s, k, idx) not in keys
        keys.add((s, k, idx))
        raw = row["value"]
        if raw is None or raw in MISSING or (row.get("dataFlag") or "").strip():
            info["unavailable"] += 1
            continue
        assert np.isfinite(raw)
        series[s, k][idx] = raw * factor
        info["used"] += 1
    return series, dict(info)


def stats(values):
    y = values[np.isfinite(values)]
    deltas = np.diff(np.unique(y))
    return dict(n=len(y), negative=int((y < 0).sum()), zero=int((y == 0).sum()),
                mean=float(y.mean()), sd=float(y.std()), minimum=float(y.min()), maximum=float(y.max()),
                step=float(deltas.min()) if len(deltas) else None)


def difference(a, b):
    m = np.isfinite(a) & np.isfinite(b)
    err = a[m] - b[m]
    return dict(n=len(err), different=int((abs(err) > 1.e-6).sum()), signed=float(err.mean()),
                rms=float(np.sqrt(err @ err / len(err))), max=float(abs(err).max()),
                signs=int((a[m] * b[m] < 0).sum()))


def clocks(x, y):
    # Compare only the intersection. Do not wrap the ends or shift any grades.
    offsets = (-4, 0, 4)
    data = np.stack([x[4:-4]] + [y[4 + j:len(x) - 4 + j] for j in offsets])
    data = data[:, np.isfinite(data).all(axis=0)]
    return {str(j // 4): difference(data[0], v) for j, v in zip(offsets, data[1:])}


def metadata(p):
    doc = " ".join(re.sub(r"<[^>]+>", " ", p.read_text(errors="replace")).split())
    location = [float(re.search(k + r" (-?[.0-9]+)", doc).group(1)) for k in ("Latitude", "Longitude")]
    change = re.search(r"transitioned to USBR on ([0-9/]+)", doc)
    assert change and "Operator US Bureau of Reclamation" in doc
    assert "TIDALLY FILTERED DISCHARGE , CFS 327" in doc
    assert doc.count("DATA XCHG-FLOWWEST") >= 4
    return dict(location=location, usbr_since=change.group(1), unfiltered_sensor=20, filtered_sensor=327)


def audit(src, projections):
    sensors = OLD / "seasonbend-sensors.npz"
    assert sha(sensors) == PIN and set(CASES.values()) == set(DATES)
    out = dict(pages={name: dict(url=url, sha256=sha(src / name)) for name, url in requests()},
               archive=PIN, axes=sha(AXES), stations={}, cases={})
    axes = json.loads(AXES.read_bytes())
    for site in SITES:
        info = out["stations"][site] = metadata(src / (site + ".html"))
        info["historical_axis"] = {k: axes[site][k] for k in ("offset", "projected_m", "length")}
    with np.load(sensors, allow_pickle=False) as reference:
        for key in DATES:
            t = times(key)
            data, flags = parse(json.loads((src / (key + ".json")).read_bytes()), t)
            result = out["cases"][key] = {"counts": flags}
            with np.load(projections / (key + ".npz"), allow_pickle=False) as f:
                np.testing.assert_array_equal(t, f["t"])
                for site in SITES:
                    archived = observe(reference[key + "_" + site + "_discharge"], t)[0]
                    stage, q, v = [data[site, k] for k in (1, 20, 21)]
                    obs = np.isfinite(q + v)
                    strong = obs & (abs(q) > 5.) & (abs(v) > .05)
                    row = result[site] = dict(level=stats(stage), q=stats(q), v=stats(v), original=stats(archived),
                        update=difference(q, archived), clocks=clocks(archived, q),
                        additional=int((np.isfinite(q) & ~np.isfinite(archived)).sum()),
                        now_missing=int((~np.isfinite(q) & np.isfinite(archived)).sum()),
                        supported=int(strong.sum()), conflicts=int((strong & (q * v < 0)).sum()),
                        all_conflicts=int((obs & (q * v < 0)).sum()))
                    j = list(CODES).index(site)
                    row["model_clock"] = {m: clocks(f[m][:, j, 0], q) for m in ("base", "dsm")}
    return out


if __name__ == "__main__":
    print(json.dumps(audit(Path(sys.argv[1]), Path(sys.argv[2])), allow_nan=False, indent=1))
