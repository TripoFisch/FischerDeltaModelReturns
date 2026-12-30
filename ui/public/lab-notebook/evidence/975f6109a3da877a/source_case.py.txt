"""Offline, timestamp-bound river measurement and geometry screen."""

from __future__ import annotations

import hashlib
import itertools
import json
import math
import sqlite3
import sys
import tomllib
from collections import Counter
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REGION = HERE.parents[2] / "regions" / "sf-bay-delta"
PULSES = HERE.parent / "delta_heat_pulses_20261230" / "pulses.json"
DATES = ("08-19", "09-03", "09-18", "10-03", "10-18", "11-02", "11-19")
HOUR = 3600
PREFIX = 168
HORIZON = 336
REACHES = (
    "san_joaquin",
    "tuolumne",
    "stanislaus",
    "merced",
    "river",
    "american",
    "feather",
    "yuba",
    "bear",
)


def digest(data):
    return hashlib.sha256(
        json.dumps(
            data, sort_keys=True, allow_nan=False, separators=(",", ":")
        ).encode()
    ).hexdigest()


def output(data, path):
    with Path(path).open("x") as f:
        f.write(
            json.dumps(data, indent=2, allow_nan=False, default=lambda obj: obj.item())
            + "\n"
        )


def issues():
    pulses = json.loads(PULSES.read_bytes())
    stamps = {}
    for d in DATES:
        h = 12 if d == "11-19" else 8
        t = int(datetime.fromisoformat(f"2026-{d}T{h:02d}:00:00+00:00").timestamp())
        if pulses[d]["meta"]["issue"] != t:
            raise ValueError("Changed development issue")
        stamps[d] = t
    return stamps


def epoch(t):
    return datetime.fromtimestamp(t, UTC).isoformat()


def source_keys():
    cfg = tomllib.loads((REGION / "region.toml").read_text())
    sources = {}
    for gauge in cfg["gauges"]:
        if gauge["reach"] not in REACHES:
            continue
        site = gauge["site"]
        fields = {
            "source": gauge.get("source", cfg["gauge_source"]),
            "parameter": gauge.get("parameter", "discharge"),
        }
        if fields["source"] not in ("cdec", "usgs") or fields["parameter"] not in (
            "discharge",
            "regulated_release",
        ):
            raise ValueError("Unknown flow target")
        row = sources.setdefault(site, {**fields, "labels": []})
        if any(row[k] != v for k, v in fields.items()):
            raise ValueError("Conflicting site ID")
        row["labels"].append([gauge["reach"], gauge["role"], gauge["name"]])
    return sources


def geometry():
    reach = {k: json.loads((REGION / (k + ".json")).read_bytes()) for k in REACHES}

    def at(k, site):
        return reach[k]["gauges_m"].get(site, 0.0)

    def tail(k, site):
        return reach[k]["length_m"] - at(k, site)

    def enter(k, site):
        return reach[k]["tributary_joins_m"][site]

    routes = {}

    def line(key, k, out, same, attached=None):
        target = at(k, out)
        lengths = {s: target - at(k, s) for s in same}
        for site, (join, leg) in (attached or {}).items():
            lengths[site] = target - enter(k, join) + (tail(leg, site) if leg else 0.0)
        if target <= 0 or not all(0 < x < 400000 for x in lengths.values()):
            raise ValueError("Nonphysical gauge order")
        routes[key] = {
            "reach": k,
            "target": out,
            "dist_m": {s: round(x, 1) for s, x in lengths.items()},
        }

    sj = "san_joaquin"
    end = {"11290000": ("11290000", "tuolumne"), "11303000": ("11303000", "stanislaus")}
    line("newman_usgs", sj, "11274000", ["11273400"], {"11272500": ("11272500", None)})
    line("newman_mst", sj, "11274000", ["11273400"], {"MST": ("11272500", "merced")})
    line("crows", sj, "11274550", ["11274000"])
    line("vernalis", sj, "11303500", ["11274550"], end)
    line(
        "whole_san_joaquin",
        sj,
        "11303500",
        ["11273400"],
        {**end, "MST": ("11272500", "merced")},
    )
    line("modesto", "tuolumne", "11290000", ["11289650"])
    line("ripon", "stanislaus", "11303000", ["OBB"])
    line("stevinson", "merced", "MST", ["MSN"])
    line("gridley", "feather", "GRL", ["THA"])
    line("marysville", "yuba", "11421000", ["YRE"])
    line("boyds", "feather", "FSB", ["GRL"], {"11421000": ("11421000", "yuba")})
    line(
        "bend",
        "river",
        "11377100",
        ["11370500"],
        {s: (s, None) for s in ("11372000", "11374000", "11376000", "11376550")},
    )
    line("colusa", "river", "11389500", ["11377100"], {"11383500": ("11383500", None)})
    line("wilkins", "river", "11390500", ["11389500"])
    line(
        "verona_head",
        "river",
        "11425500",
        ["11390500"],
        {"11407000": ("11407000", None), "11421000": ("11421000", None)},
    )
    line(
        "verona",
        "river",
        "11425500",
        ["11390500"],
        {"FSB": ("11407000", "feather"), "11424000": ("11407000", "bear")},
    )
    line(
        "freeport",
        "river",
        "11447650",
        ["11425500"],
        {"11446500": ("11446500", "american")},
    )
    return {
        "source_sha": {k: digest(v) for k, v in reach.items()},
        "routes": routes,
        "downstream_of_endpoint_m": {
            site: round(x - r["length_m"], 1)
            for r in reach.values()
            for site, x in r["gauges_m"].items()
            if x > r["length_m"]
        },
    }


def connect(path):
    return sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)


def records(db, site, spec, t):
    start = t - PREFIX * HOUR
    end = t + HORIZON * HOUR
    rows = list(
        db.execute(
            "SELECT o.t,o.value,o.qualifier,o.fetched_at,s.unit FROM series s JOIN obs o ON o.series_id=s.id WHERE s.site=? AND s.source=? AND s.parameter=? AND o.t BETWEEN ? AND ? ORDER BY o.t",
            (site, spec["source"], spec["parameter"], start, end),
        )
    )
    if len(rows) != len({r[0] for r in rows}):
        raise ValueError("Multiple readings at one time")
    if any(
        unit != "m3/s"
        or not start <= stamp <= end
        or (q is not None and not math.isfinite(q))
        for stamp, q, _, _, unit in rows
    ):
        raise ValueError("Unsupported flow record")
    return rows


def time_stats(rows, t):
    valid = [r for r in rows if r[1] is not None]
    stamps = {s for s, *_ in valid if s > t}
    past = [r for r in valid if r[0] <= t]
    return {
        "digest": digest(rows),
        "n": len(rows),
        "nulls": len(rows) - len(valid),
        "hourly_future": sum(s % HOUR == 0 for s in stamps),
        "quarters_future": sum(s % 900 == 0 for s in stamps),
        "warm_quarters": sum(r[0] % 900 == 0 for r in past),
        "warm_known_at_issue": sum(r[3] <= t for r in past),
        "receipts_before_observation": sum(r[3] < r[0] for r in valid),
        "off_quarter": sum(r[0] % 900 != 0 for r in valid),
        "interval_s": Counter(str(b[0] - a[0]) for a, b in itertools.pairwise(valid)),
        "flags": Counter(r[2] or "none" for r in valid),
    }


def common(hours, route):
    sets = [hours[s] for s in [route["target"], *route["dist_m"]]]
    return len(set.intersection(*sets))


def screen(path, keys, routes):
    support = {}
    metrics = {}
    with closing(connect(path)) as db:
        for d, t in issues().items():
            hourly = {}
            metrics[d] = {}
            for s, spec in keys.items():
                data = records(db, s, spec, t)
                metrics[d][s] = time_stats(data, t)
                hourly[s] = {
                    stamp
                    for stamp, q, *_ in data
                    if q is not None and stamp > t and not stamp % HOUR
                }
            support[d] = {k: common(hourly, route) for k, route in routes.items()}
    return {"metrics": metrics, "paired_hours": support}


def gate(counts):
    return sum(n >= HORIZON // 2 for n in counts) >= 2


def report(operating, verification):
    keys = source_keys()
    geo = geometry()
    a = screen(operating, keys, geo["routes"])
    b = screen(verification, keys, geo["routes"])
    agreed = {
        s: sum(
            a["metrics"][d][s]["digest"] == b["metrics"][d][s]["digest"] for d in DATES
        )
        for s in keys
    }
    return {
        "clocks": {d: epoch(t) for d, t in issues().items()},
        "station_keys": keys,
        "network": geo,
        "operating": a,
        "verification": b,
        "identical_windows": agreed,
        "eligible": {
            k: gate([b["paired_hours"][d][k] for d in DATES]) for k in geo["routes"]
        },
    }


def load_window(db, issue_key, branch="verification", receipt=None):
    if receipt is None:
        receipt = json.loads((HERE / "support.json").read_bytes())
    t = issues()[issue_key]
    panel = {}
    for site, spec in source_keys().items():
        data = records(db, site, spec, t)
        if digest(data) != receipt[branch]["metrics"][issue_key][site]["digest"]:
            raise ValueError("Archived series changed")
        panel[site] = {
            stamp: (q, flag, fetched)
            for stamp, q, flag, fetched, _ in data
            if q is not None
        }
    return panel


def frame(panel, stamp, step=HOUR):
    clock = np.arange(
        stamp - PREFIX * HOUR, stamp + HORIZON * HOUR + 1, step, dtype=np.int64
    )
    return {
        k: np.array([series.get(int(t), (np.nan,))[0] for t in clock])
        for k, series in panel.items()
    }


if __name__ == "__main__":
    result = report(Path(sys.argv[1]), Path(sys.argv[2]))
    output(result, sys.argv[3])
    print("identical", result["identical_windows"])
    for k in result["eligible"]:
        print(
            k,
            result["eligible"][k],
            [result["verification"]["paired_hours"][d][k] for d in DATES],
        )
    print(result["network"]["downstream_of_endpoint_m"])
    for s in ("11303500", "11290000", "THA", "GRL", "MST"):
        print(
            s,
            [
                result["operating"]["metrics"][d][s]["warm_known_at_issue"]
                for d in DATES
            ],
        )
