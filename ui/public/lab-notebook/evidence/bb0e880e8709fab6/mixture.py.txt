"""Earlier river observations and a linearized travel heat balance at Freeport."""

import json
import sys
from contextlib import closing
from pathlib import Path

import cross
import numpy as np
from freeport import heat
from imports import measure, volumes
from measure import connect
from memory import digest, oq, readings
from pulse import KEYS
from validate import load
from warming import surface

HERE = Path(__file__).resolve().parent
PULSE = HERE.parent / "delta_heat_pulses_20261230"
REGION = Path("regions/sf-bay-delta")
SITES_BY_REACH = {"river": "11390500", "feather": "GRL", "american": "11446500"}
SPEEDS = {"branch": 0.5, "slow": 0.35, "fast": 1.0, "join": 0.5}
DAY = 86400


def geometry():
    charts = {k: load(REGION / (k + ".json")) for k in SITES_BY_REACH}
    r = charts["river"]
    fpt = r["gauges_m"]["11447650"]
    confluence = r["tributary_joins_m"]["11446500"]
    pos = {
        "river": r["gauges_m"]["11390500"],
        "feather": r["tributary_joins_m"]["11407000"],
        "american": confluence,
    }
    out = {}
    for loc, end in (("fpt", fpt), ("join", confluence)):
        out[loc] = {
            k: end - pos[k] + (charts[k]["length_m"] - charts[k]["gauges_m"][site] if k != "river" else 0.0)
            for k, site in SITES_BY_REACH.items()
        }
    return out


def hours(times, values, issue):
    t = np.asarray(times, dtype=np.int64)
    assert np.all((t > issue - 7 * DAY) & (t <= issue))
    idx = (issue - t) // 3600
    n = np.bincount(idx, minlength=168)
    total = np.bincount(idx, weights=np.asarray(values, float), minlength=168)
    return np.divide(total, n, out=np.full(168, np.nan), where=n > 0)


def upstream(db, site, parameter, issue):
    source = "cdec" if site in ("GRL", "FTA", "FOW") else "usgs"
    temp = parameter == "water_temperature"
    unit = "degC" if temp else "m3/s"
    data = {}
    query = """SELECT o.t,o.value,o.qualifier,s.unit,o.fetched_at FROM series s JOIN obs o ON o.series_id=s.id
        WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t>? AND o.t<=? ORDER BY o.t"""
    dropped = 0
    for t, v, q, u, received in db.execute(query, (source, site, parameter, issue - 7 * DAY, issue)):
        assert u == unit
        valid = not q or (source == "usgs" and q in ("Approved", "Provisional"))
        if not valid or v is None or not np.isfinite(v) or t % 900 or (temp and not -2 <= v <= 45):
            dropped += 1
            continue
        assert t not in data
        data[t] = (v, q, received)
    vals = hours(list(data), [r[0] if temp else max(0.0, r[0]) for r in data.values()], issue)
    return vals, {
        "source": source,
        "site": site,
        "parameter": parameter,
        "unit": unit,
        "n": len(data),
        "last": max(data, default=None),
        "hours": int(np.isfinite(vals).sum()),
        "rejected": dropped,
        "by_issue": sum(r[2] is not None and r[2] <= issue for r in data.values()),
        "provisional": sum(r[1] == "Provisional" for r in data.values()),
    }


def day_mean(arr, end):
    row = arr[end : end + 24]
    return float(np.nanmean(row)) if np.isfinite(row).sum() >= 18 else None


def shift(arr, tau, steps):
    reference = day_mean(arr, tau)
    targets = [day_mean(arr, max(tau - 24 * j, 0)) for j in range(1, steps + 1)]
    delta = [v - reference if v is not None and reference is not None else None for v in targets]
    return delta


def heat_path(power, depth, exchange, tau, ends):
    """Integrate heat over the moving path, subtracting the path arriving at issue."""
    decay = exchange * 900 / (depth * heat.RHO_CP)
    stencil = np.exp(-(np.arange(4 * tau)[::-1] + 0.5) * decay)

    def arrival(stop):
        p = power[stop - 4 * tau : stop]
        assert len(p) == len(stencil)
        return float(p @ stencil * 900 / (depth * heat.RHO_CP))

    prev = arrival(672)
    return [arrival(672 + i) - prev for i in ends]


def supply(history, weights, anchor, constant, depth, exchange, power, steps):
    ends = [min(i * 96, len(power) - 672) for i in range(1, steps + 1)]
    dist = geometry()
    primary = {}
    path = {}
    result = {"anchor": np.full(steps, anchor - constant)}
    surface_update = np.zeros(steps)
    for mode, speed in SPEEDS.items():
        estimates = {}
        path[mode] = {}
        for k in SITES_BY_REACH:
            metres = dist["join" if mode == "join" else "fpt"][k]
            tau = round(metres / (speed * 3600))
            assert 1 <= tau <= 144
            response = float(np.exp(-exchange * 3600 * tau / (heat.RHO_CP * depth)))
            change = shift(history[k], tau, steps)
            estimates[k] = weights[k] * response * np.array([v or 0.0 for v in change])
            details = {"lag_h": tau, "distance_m": metres, "decay": response, "change": change}
            if mode == "branch":
                gain = heat_path(power, depth, exchange, tau, ends)
                surface_update += weights[k] * np.array(gain)
                details["weather"] = gain
            path[mode][k] = details
        result[mode] = result["anchor"] + sum(estimates.values())
        if mode == "branch":
            primary = estimates
    result["path"] = result["branch"] + surface_update
    result["atmos"] = result["anchor"] + surface_update
    for k in SITES_BY_REACH:
        result["omit_" + k] = result["branch"] - primary[k]
    return result, path


def issue_data(work, root, db, day, extension=None):
    case, packet, _, receipt = cross.prepare(day, work, root)
    _, water, cfg, data, g, w, _, clock = case
    issue = data["issue"]
    old = load(PULSE / "forecast.json")["issues"][day]["meta"]
    assert water == old["water"] and issue == old["issue"]
    old = old["source"]
    depth = old["depth_m"]
    t = issue + np.arange(1, int(receipt["supported_h"] * 4) + 1) * 900
    ix = (t - packet["start"]) // 900
    assert np.array_equal(t, packet["start"] + ix * 900)
    control = np.asarray(packet["temperature"]["sac"])[ix]
    assert np.all(control == control[0])
    constant = float(control[0])
    with closing(connect(db)) as conn:
        recent = readings(conn, "FPT", issue - 7 * DAY + 900, issue)
        assert len(recent) == old["history"]["n"]
        last = recent[max(recent)][0]
        hist = hours(list(recent), [r[0] for r in recent.values()], issue)
        anchor = day_mean(hist, 0)
        choice = "day"
        if anchor is None:
            fresh = issue - max(recent) <= 14400
            anchor = last if fresh else constant
            choice = "last" if fresh else "constant"
        history, flow, records, wet = {}, {}, {}, {}
        for k, site in SITES_BY_REACH.items():
            history[k], temp = upstream(conn, site, "water_temperature", issue)
            q, vol = upstream(conn, site, "discharge", issue)
            wet[k] = q
            flow[k] = float(np.nanmean(q)) if vol["hours"] >= 72 else 0.0
            records[k] = {"temperature": temp, "flow": vol}
    weights = {k: v / sum(flow.values()) if min(flow.values()) > 0 else 0.0 for k, v in flow.items()}
    past, _, pin = surface(work, root, day, issue)
    fields = {
        name: np.asarray(packet["weather"][name])[ix]
        for name in ("air_temperature", "dew_point", "wind_speed", "cloud_cover")
    }
    forecast = oq.surface_exchange.Atmosphere(fields, t, cfg["temperature"]["scalars"])

    def flux(atmo, z):
        return heat.net_flux(
            np.full_like(atmo.air, z, dtype=float), atmo.air, atmo.dew, atmo.wind, atmo.sun, atmo.cloud
        )

    power = np.concatenate([flux(past, anchor), flux(forecast, anchor)])
    exchange = float(np.mean((flux(forecast, anchor - 0.1) - flux(forecast, anchor + 0.1)) / 0.2))
    assert np.isfinite(power).all() and exchange > 0
    result, path = supply(history, weights, anchor, constant, depth, exchange, power, (len(t) + 95) // 96)
    extra = {}
    if extension is not None:
        revised, extra = extension(history, wet, anchor, constant, path, weights, result)
        result.update(revised)
    pred = {k: control + v[np.arange(len(t)) // 96] for k, v in result.items()}
    pred.update(constant=control, last=np.full_like(control, last))
    for v in pred.values():
        assert np.isfinite(v).all() and np.min(v) >= -2 and np.max(v) <= 45
    vol = volumes(g, w, clock, t, cfg["temperature"]["inflows"])["sac"]
    with closing(connect(db)) as conn:
        truth = readings(conn, "FPT", issue + 1, int(t[-1]))
    stamps = np.asarray(sorted(truth), dtype=int)
    j = np.searchsorted(t, stamps)
    np.testing.assert_array_equal(t[j], stamps)
    z = np.array([truth[u][0] for u in stamps])
    pos = vol[j] > 0
    scores = {k: measure(vol[j][pos], (v[j] - z)[pos]) for k, v in pred.items()}
    for k in ("constant", "last"):
        assert scores[k] == old["scores"][k]
    assert int(pos.sum()) == old["n"]
    return {
        **extra,
        "issue": issue,
        "water": water,
        "past": pin,
        "cycle": receipt["cycle"],
        "weather": receipt["driver_sha256"],
        "records": records,
        "flow": flow,
        "weights": weights,
        "choice": choice,
        "depth": depth,
        "exchange": exchange,
        "path": path,
        "scores": scores,
        "n": int(pos.sum()),
        "delta": {k: v.tolist() for k, v in result.items()},
    }


def prepare(work, root, db, out):
    records = {d: issue_data(work, root, db, d) for d in KEYS}
    summary = {"starts": records, "maps": {k: digest(REGION / (k + ".json")) for k in SITES_BY_REACH}}
    (out / "supply.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n")
    print([(k, v["choice"], v["weights"]) for k, v in records.items()])
    for k in records[KEYS[0]]["scores"]:
        print(k, float(np.mean([v["scores"][k]["rmse"] for v in records.values()])))


if __name__ == "__main__":
    prepare(*map(Path, sys.argv[1:]))
