"""Keep the schedule, reservoir and river clocks distinct."""

import json
import sys
from collections import Counter
from datetime import UTC, datetime
from functools import lru_cache

import numpy as np
import route_inputs as earlier

from issued_orders import GROUP, LINK, OPEN, issue
from orders_source import CACHE, CFS, DAY, PRIOR, H, digest, read, save

UNITS = {
    6: "FEET",
    15: "AF",
    76: "CFS",
    23: "CFS",
    94: "AF",
    200: "AF",
    7: "CFS",
    20: "CFS",
}
GAGES = ("KWK20", "BND20", "COL20", "WLK20")
HOURLY = (*GAGES, "SHA15", "SHA23", "SHA76", "KES15", "KES23", "KES76")
DAILY = (
    "SHA15",
    "SHA23",
    "SHA76",
    "SHA94",
    "SHA200",
    "KES15",
    "KES23",
    "KES76",
    "SHA6",
    "KES6",
)


def stamp(d):
    t = datetime.strptime(d, "%Y-%m-%d %H:%M").replace(tzinfo=UTC)
    assert t.year != 2025
    return int(t.timestamp()) + 8 * H


def parse(w):
    sensor = int(w["SENSOR_NUM"])
    assert w["units"].strip() == UNITS[sensor]
    k = w["stationId"] + str(sensor)
    t, u = stamp(w["date"]), stamp(w["obsDate"])
    v = w["value"]
    if v is None or v in (-9999, -9998, -9997) or (v < 0 and sensor != 200):
        v = np.nan
    elif w["units"].strip() == "CFS":
        v *= CFS
    return k, t, u, v


def group(group):
    files = read("water-" + group) if group in GROUP else read(group)
    for q in files.values():
        p = CACHE / q["file"]
        assert digest(p) == q["sha256"]
        yield from json.loads(p.read_bytes())
    if group in OPEN:
        earlier.CACHE = PRIOR
        for q in earlier.read("cdec-" + LINK[group]).values():
            for w in json.loads(earlier.loc(q).read_bytes()):
                if w["stationId"] + "20" in GAGES:
                    yield w


@lru_cache
def series(k):
    daily = {key: {} for key in DAILY}
    hourly = {key: {} for key in HOURLY}
    event = {}
    audit = {}
    for row in group(k):
        name, t, u, v = parse(row)
        duration = row["durCode"]
        label = duration + "-" + name
        n = audit.setdefault(label, Counter())
        n["samples"] += 1
        n["flag-" + (row["dataFlag"] or "").strip()] += 1
        n["observation_offset_h_" + str((u - t) // H)] += 1
        if not np.isfinite(v):
            n["invalid"] += 1
            continue
        if duration == "D":
            assert t % DAY == 8 * H
            key = daily[name]
            # Day completion or a later observation stamp, whichever is later.
            item = (float(v), max(u, t + DAY))
        elif duration == "E":
            assert name == "KES7"
            key = event
            item = float(v)
        else:
            assert duration == "H" and t == u and not t % H
            key = hourly[name]
            item = float(v)
        if t in key:
            n["duplicate"] += 1
            assert key[t] == item
        key[t] = item
    return hourly, daily, event, audit


def value(h, t):
    return h.get(t, np.nan)


def mean(h, d):
    v = np.array([value(h, d + i * H) for i in range(24)])
    n = np.isfinite(v).sum()
    return (np.nanmean(v) if n >= 18 else np.nan), n


def extract(code, date, case="main", cut=False):
    origin = int(issue(date).timestamp())
    assert date in GROUP[code]
    d = origin - 4 * H
    cutoff = origin - (3 if case == "embargo" else 2) * H
    delay = DAY * (2 if case == "lag" else 1)
    h, a, _, _ = series(code)
    if cut:
        h = {k: {t: v for t, v in q.items() if t <= cutoff} for k, q in h.items()}
        a = {
            k: {t: b for t, b in q.items() if b[1] + delay <= cutoff}
            for k, q in a.items()
        }
    now = {}
    labels = {}
    for k, v in h.items():
        t = next((cutoff - i * H for i in range(4) if cutoff - i * H in v), None)
        now[k] = v[t] if t else np.nan
        labels[k] = t
    hist = {}
    offsets = {}
    for k, p in a.items():
        # Use 14 completed daily inputs. A second delay is a sensitivity.
        dates = np.arange(-14, 0) * DAY + d - delay
        assert dates[-1] < d
        hist[k] = np.array(
            [p[t][0] if t in p and p[t][1] + delay <= cutoff else np.nan for t in dates]
        )
        stamp_used = [p[t][1] for t in dates if t in p and p[t][1] + delay <= cutoff]
        offsets[k] = int(max(stamp_used)) if stamp_used else None
    hours = {}
    for k, p in h.items():
        hours[k] = np.array([mean(p, d + i * DAY)[0] for i in range(-14, 0)])
    if case in ("plus", "minus"):
        factor = 1 + (0.05 if case == "plus" else -0.05)
        for q in (now, hist, hours):
            for k in q:
                if k.endswith(("20", "23", "76")):
                    q[k] *= factor
    x = {
        "issue": origin,
        "cutoff": cutoff,
        "delay": delay,
        "latest": now,
        "prior": hist,
        "recent": hours,
        "latest_time": labels,
        "availability": offsets,
    }
    target = d + DAY * np.arange(1, 15)
    m = {k: [mean(p, t) for t in target] for k, p in h.items()}
    count = {k: np.array([b[1] for b in vals]) for k, vals in m.items()}
    y = {k: np.array([b[0] for b in vals]) for k, vals in m.items()}
    y["SHA94"] = np.array(
        [a["SHA94"][t][0] if t in a["SHA94"] else np.nan for t in target]
    )
    return x, y, count


def audit(code):
    h, _d, e, q = series(code)
    rows = {}
    for date in GROUP.get(code, []):
        x, y, _n = extract(code, date)
        rows[date] = {
            "last_h": x["latest_time"],
            "last_d": x["availability"],
            "coverage": {k: int(np.isfinite(v).sum()) for k, v in y.items()},
            "start": {
                k: float(v) if np.isfinite(v) else None for k, v in x["latest"].items()
            },
            "past": {k: int(np.isfinite(v).sum()) for k, v in x["prior"].items()},
        }
    print(code, len(e), {k: len(v) for k, v in h.items()}, q.get("D-SHA94"))
    return {"audit": q, "issues": rows}


if __name__ == "__main__":
    if sys.argv[1:] == ["development"]:
        groups = (*("fit-" + str(y) for y in range(2018, 2023)), *OPEN)
    elif sys.argv[1:] == ["challenge"]:
        from seal_orders import check

        check()
        groups = ("new",)
    else:
        raise ValueError("Specify development or challenge")
    for k in groups:
        save("meters-" + k, audit(k))
