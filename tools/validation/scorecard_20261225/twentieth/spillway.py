"""Replay the 2011 opening with independent river and lake observations."""

import json
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

import numpy as np
import tomllib
from fdmr_plugins import open_network
from support import DATA, ROOT, stamp, stats, utc

HERE = Path(__file__).resolve().parent
REGION = ROOT / "regions/mississippi-atchafalaya"
RIVERS = ("07374000", "07381490")
BELLE, LAKE = "07374525", "8761927"
CFS = 0.028316846592
DAY, CDT = 86400, 5 * 3600
COUNTS = (28, 72, 110, 212, 264, 300, 330)


def local(day):
    # All dates in this experiment are in Central Daylight Time.
    return stamp("2011-" + day) + CDT


START, END = local("04-20"), local("06-06")
PHASES = {
    "before": (local("04-29"), local("05-09")),
    "opening": (local("05-09"), local("05-16")),
    "sustained": (local("05-16"), END),
}


LEVELS = ("8761305", "8760922", "8761724", "8764227", "8761927")


def path(day, sid):
    return DATA / "nineteenth" / day / f"{sid}.json"


def requests():
    for day in ("2011-04-14", "2011-05-11"):
        for sid in LEVELS:
            yield day, sid, None


def load():
    files = [path(day, sid) for day, sid, _ in requests()]
    files.extend(DATA / "usgs" / (s + ".json") for s in (*RIVERS, BELLE))
    hashes = {
        p.relative_to(DATA).as_posix(): sha256(p.read_bytes()).hexdigest()
        for p in files
    }
    ref = HERE / "flood_inputs.json"
    if ref.exists() and json.loads(ref.read_bytes()) != hashes:
        raise ValueError("2011 inputs changed")
    series = {k: {} for k in (*RIVERS, BELLE, *LEVELS)}
    for sid in (*RIVERS, BELLE):
        for feature in json.loads((DATA / "usgs" / (sid + ".json")).read_bytes())[
            "features"
        ]:
            row = feature["properties"]
            if (
                row["monitoring_location_id"],
                row["unit_of_measure"],
                row["statistic_id"],
                row["parameter_code"],
            ) != ("USGS-" + sid, "ft^3/s", "00003", "00060"):
                raise ValueError(sid)
            if row["approval_status"] == "Approved" and row["value"] is not None:
                t = stamp(row["time"]) + CDT + DAY // 2
                if t in series[sid]:
                    raise ValueError("duplicate gauge day")
                series[sid][t] = float(row["value"]) * CFS
    cfg = tomllib.loads((REGION / "region.toml").read_text(encoding="utf-8"))
    offsets = {
        s["site"]: s["datum_offset_m"]
        for s in cfg["stations"]
        if s.get("api_datum") == "MSL" and s["datum"] == "NAVD"
    }
    for day, sid, _ in requests():
        data = json.loads(path(day, sid).read_bytes())
        if data["metadata"]["id"] != sid:
            raise ValueError(sid)
        for p in data["data"]:
            t = stamp(p["t"])
            if p["q"] != "v" or not p["v"] or t in series[sid]:
                raise ValueError("expected unique, verified stages")
            series[sid][t] = float(p["v"]) + offsets[sid]
    for sid, values in series.items():
        if not np.isfinite(list(values.values())).all():
            raise ValueError(sid)
        if sid != BELLE:
            times = sorted(values)
            step = DAY if sid in RIVERS else 360
            if (
                min(times) > START
                or max(times) < END
                or not np.all(np.diff(times) == step)
            ):
                raise ValueError("incomplete boundary or lake record: " + sid)
    return series, hashes


def fractions(count, order):
    if order == "proportional":
        return count / 350, count / 350
    if order not in ("low", "high"):
        raise ValueError(order)
    low = min(count, 174) if order == "low" else max(0, count - 176)
    return low / 174, (count - low) / 176


def gates(g, kind, offset=0.0, order="proportional", hour=12):
    if g["id"] != "bc-pontchartrain" or g["open_windows"] != []:
        raise ValueError("check the released Bonnet Carre configuration")
    if kind == "closed":
        return [g]

    def windows(k):
        rows = []
        for i, count in enumerate(COUNTS):
            t = local("05-09") + i * DAY + hour * 3600
            f = fractions(count, order)[k]
            if f:
                rows.append(
                    {
                        "start_s": t,
                        "end_s": t + DAY if i < len(COUNTS) - 1 else END + 300,
                        "fraction": f,
                    }
                )
        return rows

    if kind == "calendar":
        return [dict(g, open_windows=windows(0))]
    if kind != "crests":
        raise ValueError(kind)
    # The default opening height is sized for a submerged culvert. The
    # overfall has no roof, so put the cap above the highest section top.
    return [
        dict(
            g,
            id=f"bc-{feet}ft",
            width_m=n * 20 * 0.3048,
            sill=feet * 0.3048 + offset,
            height_m=14.0,
            open_windows=windows(i),
        )
        for i, (n, feet) in enumerate(((174, 15), (176, 17)))
    ]


def run(series, reshape=None, **params):
    def forcing(source, site, quantity, t0, t1):
        if (source, site, quantity) not in allowed:
            raise ValueError(f"unexpected input: {site} {quantity}")
        # Include a complete day beyond both ends for interpolation of daily means.
        return sorted(
            (t, q) for t, q in series[site].items() if t0 - DAY <= t <= t1 + DAY
        )

    allowed = {("usgs", site, "discharge") for site in RIVERS}
    allowed.update(
        ("noaa-tides", site, "water_level") for site in LEVELS if site != LAKE
    )
    cfg, network = open_network.load(REGION, "tidal")
    if reshape is not None:
        reshape(cfg, network)
    [gate] = cfg["gates"]
    cfg["gates"] = gates(gate, **params)
    if cfg["network"]["dt_s"] != 300:
        raise ValueError("expected 5-minute clock")
    # Preserve all site-specific channel settings read from the real directory.
    with patch.object(open_network, "load", return_value=(cfg, network)):
        d = open_network.drive(REGION, "tidal", forcing, START, (END - START) // 300)
    out = open_network.simulate(d)
    times = out["times"]
    if not np.array_equal(times, np.arange(START + 300, END + 300, 300)):
        raise ValueError("unexpected simulation clock")
    diverted = out["gate_q"].sum(axis=1)
    river = out["node_z"][:, d.gates[0].from_node]
    tail = out["node_z"][:, d.gates[0].to_node]
    lake = out["stations"][LAKE]
    flow = out["end_q"][:, d.net.channel_ids.index("ms-nola-bc"), 1]
    if not np.all(np.isfinite([diverted, river, lake, flow])):
        raise ValueError("invalid output")
    if np.max(abs(diverted[times < local("05-09")])) > 1.0e-7:
        raise ValueError("gate leaked before opening")
    nodes = [j["id"] for j in cfg["junctions"]]
    scores = {}
    for phase, (a, b) in PHASES.items():
        days = []
        for day in range(a, b, DAY):
            i = slice((day - START) // 300, (day + DAY - START) // 300)
            observed = series[BELLE].get(day + DAY // 2)
            # The model reports end-of-step values. Pair the daily lake
            # means at the common 30-minute end times with no interpolation.
            sample = times[i][5::6]
            days.append(
                {
                    "day": utc(day)[:10],
                    "belle_obs": observed,
                    "belle": flow[i].mean(),
                    "lake_obs": np.mean([series[LAKE][int(t)] for t in sample]),
                    "lake": lake[i][5::6].mean(),
                    "river_level_m": river[i].mean(),
                    "diversion_m3s": diverted[i].mean(),
                }
            )

        def compare(key, days=days):
            pairs = [
                (v[key + "_obs"], v[key]) for v in days if v[key + "_obs"] is not None
            ]
            return stats(*zip(*pairs))

        levels = {
            node: out["node_z"][(times > a) & (times <= b), i].mean()
            for i, node in enumerate(nodes)
        }
        scores[phase] = {
            "mean_levels_m": levels,
            "belle_m3s": compare("belle"),
            "lake_m": compare("lake"),
            "mean_gate_m3s": np.mean([v["diversion_m3s"] for v in days]),
            "mean_river_m": np.mean([v["river_level_m"] for v in days]),
            "daily": days,
        }
    return {
        "case": params,
        "peak_m3s": diverted.max(),
        "maximum_tailwater_m": tail.max(),
        "peak_time_utc": utc(int(times[diverted.argmax()]))
        if diverted.max() > 0
        else None,
        "peak_daily_m3s": max(
            day["diversion_m3s"] for s in scores.values() for day in s["daily"]
        ),
        "volume_m3": diverted.sum() * 300,
        "phases": scores,
    }
