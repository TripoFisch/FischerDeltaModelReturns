"""Evidence on paired section sweeps. Real adapter, no networking, disposable DB."""

import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from development import current, epoch, event, observed
from discharge import SITE, rows
from fdmr_adapters.usgs import UsgsAdapter
from fdmr_plugins.river_routing import channel
from fdmr_store import ChannelMeasurement, Store
from fetch import digest
from score import save
from sections import FT


class RecordPage:
    def __init__(self, items):
        self.items = items

    def get_json(self, url):
        assert "channel-measurements/items?" in url and SITE in url
        return {"features": [{"properties": v} for v in self.items], "links": []}


def database(items):
    db = Store()
    try:
        n = UsgsAdapter(db, client=RecordPage(items)).fetch_channel_measurements(
            "11453000"
        )
        saved = db.channel_measurements("usgs", "11453000")
    finally:
        db.close()
    assert n == len(items)
    return {r.t: r for r in saved}


def channels(cache):
    groups = defaultdict(list)
    for r in rows(cache, "sections"):
        groups[event(r)].append(r)
    return groups


def safe_pair(parts, flow):
    # The names here are explicit evidence for this study only. Never infer
    # parallel conveyance solely from timestamp or geographic proximity.
    if len(parts) != 2 or len({x.get("id") for x in parts}) != 2:
        return None
    required = ("field_visit_id", "time", "measurement_number", "channel_name", "id")
    for r in parts:
        if (
            not all(r.get(k) for k in required)
            or r.get("monitoring_location_id") != SITE
        ):
            return None
        for k, u in [
            ("flow", "ft^3/s"),
            ("area", "ft^2"),
            ("width", "ft"),
            ("velocity", "ft/s"),
        ]:
            if r.get("channel_" + k + "_unit") != u or not r.get("channel_" + k):
                return None
            val = float(r["channel_" + k])
            if not np.isfinite(val) or val <= 0:
                return None
        if r["measurement_number"] != parts[0]["measurement_number"] or event(
            r
        ) != event(parts[0]):
            return None
    if (
        not flow
        or event(parts[0]) != event(flow)
        or flow.get("monitoring_location_id") != SITE
    ):
        return None
    if (
        flow.get("parameter_code") != "00060"
        or flow.get("unit_of_measure") != "ft^3/s"
        or flow.get("approval_status") != "Approved"
        or not flow.get("value")
    ):
        return None
    total = float(flow["value"]) * FT**3
    if not np.isfinite(total) or total <= 0:
        return None
    main = [
        x for x in parts if x["channel_name"].lower() in ("main", "channel 2 bridge")
    ]
    overflow = [
        x
        for x in parts
        if x["channel_name"].lower()
        in ("road", "rd 22", "road 22 flow", "overflow", "bypass channel on road")
    ]
    if len(main) != 1 or len(overflow) != 1:
        return None
    segments = []
    for r in (main[0], overflow[0]):
        q, w, a, u = [
            float(r["channel_" + k]) * FT**n
            for k, n in zip(
                ("flow", "width", "area", "velocity"), [3, 1, 2, 1], strict=True
            )
        ]
        segments.append(
            {
                "name": r["channel_name"],
                "flow": q,
                "width": w,
                "area": a,
                "velocity": u,
                "position": [
                    r["channel_location_distance"],
                    r["channel_location_distance_unit"],
                    r["channel_location_direction"],
                ],
                "closure": 100 * (a * u / q - 1),
            }
        )
    q, w, a = [sum(s[k] for s in segments) for k in ("flow", "width", "area")]
    if abs(q - total) > 0.02 * total:
        return None
    return {
        "parts": segments,
        "flow": q,
        "width": w,
        "area": a,
        "velocity": q / a,
        "channel_discrepancy": q - total,
        "area_velocity_discrepancy_pct": max(abs(s["closure"]) for s in segments),
        "aligned": segments[0]["position"] == segments[1]["position"],
    }


def assembled(cache):
    records = observed(cache)
    totals = {event(x): x for x in rows(cache, "flow")}
    for key, parts in channels(cache).items():
        r = records[parts[0]["measurement_number"]]
        if len(parts) == 1:
            continue
        v = safe_pair(parts, totals.get(key))
        if v:
            r.update(**v, status="combined")
    return records


def replay(cache, out):
    lines = rows(cache, "sections")
    a = database(lines)
    b = database(lines[::-1])
    records = assembled(cache)
    assert len(a) == len(b) == len(records)
    reconstructed = []
    changed = {}
    for i, r in records.items():
        t = epoch(r["time"])
        if r["components"] == 1:
            assert a[t] == b[t]
            reconstructed.append(a[t])
            continue
        assert r["status"] == "combined"
        reconstructed.append(
            ChannelMeasurement(t, r["flow"], r["area"], r["width"], r["velocity"])
        )

        def output(m, station=r["station"]):
            return [m.flow, m.width, m.area, 100 * (m.flow / station - 1)]

        changed[i] = {
            "original": output(a[t]),
            "reverse": output(b[t]),
            "parallel": output(reconstructed[-1]),
            "channel": r,
        }
    models = {
        name: channel.fit(list(group))
        for name, group in [
            ("original", a.values()),
            ("reverse", b.values()),
            ("parallel", reconstructed),
        ]
    }
    probes = {
        str(q): {k: current(v, q) for k, v in models.items()}
        for q in (1.0, 30.0, 100.0, 300.0, 500.0, 1000.0, 1500.0)
    }
    save(
        out,
        "collision.json",
        {
            "code": {
                k: digest(Path(k))
                for k in (
                    "python/fdmr_adapters/usgs.py",
                    "python/fdmr_store/__init__.py",
                )
            },
            "input_count": len(lines),
            "written_count": len(a),
            "visits": len({v["field_visit_id"] for v in lines}),
            "changed": changed,
            "breakpoints": {k: v.q_break for k, v in models.items()},
            "probes": probes,
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    replay(Path(sys.argv[1]), Path(sys.argv[2]))
