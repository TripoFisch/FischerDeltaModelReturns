"""Matched outlet and stage checks. Do not drive the solver with either target."""

import json
import zipfile
from unittest.mock import patch

import numpy as np
from fdmr_plugins import open_network as op
from sections import ARMS, FT, MORGAN, REGION, WAX, rows, zero
from support import stamp

DAY = 86400
IN, SEA = "07381490", "8764227"
LABEL = {WAX: "wax", MORGAN: "morgan"}


def read_usgs(folder, day, sid, stage=False):
    prefix = "level-" if stage else ""
    key = ("00065", "ft") if stage else ("00060", "ft^3/s")
    base = zero(folder, sid) if stage else 0
    values = {}
    for x in rows(folder / f"{prefix}{day}-{sid}.json", sid):
        if (x["parameter_code"], x["unit_of_measure"]) != key or x[
            "statistic_id"
        ] != "00011":
            raise ValueError((day, sid, key))
        if not x["value"] or x["approval_status"] not in ("Approved", "Provisional"):
            continue
        if x["qualifier"] and sid != IN:
            continue
        if not x["time"].endswith(("+00:00", "Z")):
            raise ValueError("expected UTC")
        t = stamp(x["time"])
        if t in values:
            raise ValueError("duplicate time")
        values[t] = float(x["value"]) * (FT if stage else FT**3) + base
    return values


def season(folder, day):
    data = json.loads((folder / f"{day}-{SEA}.json").read_bytes())
    if data["metadata"]["id"] != SEA:
        raise ValueError(day)
    # Same MSL to NAVD offset as the deployed station.
    tail = {
        stamp(x["t"]): float(x["v"]) + 0.15
        for x in data["data"]
        if x["v"] and x["q"] in ("v", "p")
    }
    q = {sid: read_usgs(folder, day, sid) for sid in (IN, WAX, MORGAN)}
    stage = {sid: read_usgs(folder, day, sid, True) for sid in ARMS}
    bounds = {
        ("noaa-tides", SEA, "water_level"): tail,
        ("usgs", IN, "discharge"): q[IN],
    }
    t0 = stamp(day)
    start = max(t0, min(tail), min(q[IN]))
    if start >= t0 + DAY or start % 900:
        raise ValueError("insufficient warm-up")
    return bounds, q, stage, start, t0 + 8 * DAY, t0 + 22 * DAY


def december(archive, day):
    with zipfile.ZipFile(archive) as z:
        data = json.loads(z.read(REGION.name + ".json"))
    bounds = {
        (s, i, k): {t: v for t, v, _ in r} for s, i, k, u, r in data if i not in ARMS
    }
    q = {
        i: {t: v for t, v, _ in r}
        for s, i, k, u, r in data
        if i in ARMS and k == "discharge" and u == "m3/s"
    }
    a = stamp(day)
    return bounds, q, {}, a - 2 * DAY, a, a + 7 * DAY


def isolate(cfg, built):
    # These two networks share no node, channel or gate. Use the seven
    # Atchafalaya reaches for seasons without Mississippi boundary records.
    built["channels"] = built["channels"][10:]
    nodes = {c[key] for c in built["channels"] for key in ("from", "to")}
    if len(nodes) != 7 or any(
        c[key] in nodes for c in cfg["channels"][:10] for key in ("from", "to")
    ):
        raise ValueError("disconnected topology changed")
    cfg["channels"] = cfg["channels"][10:]
    cfg["junctions"] = [j for j in cfg["junctions"] if j["id"] in nodes]
    built["junctions"] = {k: v for k, v in built["junctions"].items() if k in nodes}
    for obj in (cfg, built):
        obj["pools"] = [p for p in obj["pools"] if p["junction"] in nodes]
    cfg["gates"] = []
    cfg["stations"] = [s for s in cfg["stations"] if s["site"] in ARMS]


def outlets(d, built, out):
    ids = d.net.channel_ids
    flow = out["end_q"]
    if not np.all(np.isfinite(flow)) or not np.all(np.isfinite(out["node_z"])):
        raise ValueError("non-finite output")
    pred = {}
    for sid, (up, down) in ARMS.items():
        i, p = d.stations[sid]
        if ids[i] != up or p != len(built["channels"][i]["sections"]) - 1:
            raise ValueError("gauge moved")
        pred[sid] = flow[:, i, 1]
    # Junction balance uses the branch heads, not the gauges kilometres away.
    residual = flow[:, ids.index("atch-basin-cyp"), 1] - sum(
        flow[:, ids.index(up), 0] for up, _ in ARMS.values()
    )
    peak = float(np.abs(residual).max())
    if peak > 1e-4:
        raise ValueError(("junction residual", peak))
    return pred, peak


def share(wax, morgan):
    total = wax + morgan
    if np.any(total <= 0):
        raise ValueError("non-positive net outflow")
    return 100 * wax / total


def samples(obs, pred):
    a, b = np.array(obs), np.array(pred)
    if a.shape != b.shape or not a.size or not np.isfinite([a, b]).all():
        raise ValueError("invalid comparison")
    return np.stack([a, b])


def readout(values):
    return {
        k: dict(
            n=len(a),
            observed=float(a.mean()),
            model=float(b.mean()),
            bias=float((b - a).mean()),
            rmse=float(np.mean((b - a) ** 2) ** 0.5),
        )
        for k, (a, b) in values.items()
    }


def pool(windows):
    first = next(iter(windows.values()))
    return readout(
        {
            key: np.concatenate([v[key] for v in windows.values()], axis=1)
            for key in first
        }
    )


def paired(q, times, daily=False):
    w, m = q[WAX], q[MORGAN]

    def array(s):
        return np.array([s[t] for t in times])

    a, b = array(w), array(m)
    if daily:
        return a, b, a + b, share(a, b)
    day = times // DAY
    keep = [d for d in np.unique(day) if (day == d).sum() >= 72]

    def daily_sum(v):
        return np.array([v[day == d].sum() for d in keep])

    return a, b, a + b, share(daily_sum(a), daily_sum(b))


def run(inputs, built, steady=False):
    bounds, q, stage, start, a, b = inputs
    common = np.array(
        sorted(set(range(a, b, 900)) & q[WAX].keys() & q[MORGAN].keys()), dtype=int
    )
    if len(common) < 0.75 * ((b - a) // 900):
        return {}, dict(excluded="below 75% paired coverage", pairs=len(common))
    cfg, _ = op.load(REGION, "tidal")
    cfg["network"].pop("steady_from", None)
    if steady:
        cfg["network"]["steady_from"] = "simmesport"
    if stage:
        isolate(cfg, built)

    def forcing(src, sid, key, t0, t1):
        if sid in ARMS:
            raise ValueError("target used as boundary")
        return sorted((t, v) for t, v in bounds[src, sid, key].items() if t0 <= t <= t1)

    with patch.object(op, "load", return_value=(cfg, built)):
        d = op.drive(REGION, "tidal", forcing, start, (b - start) // 300)
    out = op.simulate(d)
    pred, peak = outlets(d, built, out)
    times = out["times"].astype(int)
    if not np.array_equal(times, np.arange(start + 300, b + 300, 300)):
        raise ValueError("unexpected clock")
    model = {sid: dict(zip(times, pred[sid], strict=True)) for sid in ARMS}
    result = {
        k: samples(o, p)
        for k, o, p in zip(
            ["wax", "morgan", "total", "share_pp"],
            paired(q, common),
            paired(model, common),
            strict=True,
        )
    }
    for sid, levels in stage.items():
        idx = [i for i, t in enumerate(times) if a <= t < b and t in levels]
        result[LABEL[sid] + "_m"] = samples(
            [levels[times[i]] for i in idx], out["stations"][sid][idx]
        )
    info = dict(max_residual=peak, steady=[n for n in d.notes if "initialized" in n])
    if not stage:
        for sid in ARMS:
            ts = sorted(t for t in q[sid] if a <= t < b)
            info[LABEL[sid] + "_all"] = readout(
                {
                    "flow": samples(
                        [q[sid][t] for t in ts], np.interp(ts, times, pred[sid])
                    )
                }
            )["flow"]
    return result, info
