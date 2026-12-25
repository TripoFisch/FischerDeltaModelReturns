"""Measured crest clocks at South Amboy and two complete Keansburg events."""

import json
from unittest.mock import patch

import numpy as np
from fdmr_plugins import open_network
from fetch import RIVERS, STORMS, iso
from raritan import paths
from stage import interpolate
from support import DATA, ROOT, experiment, save, stamp, stats, utc

SA, KB = "01406710", "01407081"
WIND = "8530973"


def raw(key):
    return json.loads((DATA / "third" / (key + ".json")).read_bytes())


def usgs(key, site):
    code = {SA: "00065", KB: "72279"}.get(site, "00060")
    unit = "ft^3/s" if site in RIVERS else "ft"
    out = []
    for row in raw(key + site)["features"]:
        p = row["properties"]
        if (p["monitoring_location_id"], p["unit_of_measure"], p["parameter_code"]) != (
            "USGS-" + site,
            unit,
            code,
        ):
            raise ValueError("series mismatch")
        if p["value"] and p["approval_status"] == "Approved":
            out.append(
                (
                    stamp(p["time"]),
                    float(p["value"]) * (0.3048 if unit == "ft" else 0.028316846592),
                )
            )
    return sorted(out)


def level(key, sid):
    return [
        (stamp(x["t"]), float(x["v"]))
        for x in raw(key + sid)["data"]
        if x["v"] and x["q"] == "v"
    ]


def wind(key, legs, clock):
    t, s, d = np.array(
        [
            (stamp(r["t"]), float(r["s"]), np.deg2rad(float(r["d"])))
            for r in raw(key + WIND)["data"]
            if r["s"] and r["d"]
        ]
    ).T
    rise = np.zeros(len(t))
    for leg in legs:
        force = (
            -1.225
            * 0.0015
            * s**2
            * (leg["dx"] * np.sin(d) + leg["dy"] * np.cos(d))
            / (1025 * 9.81 * leg["depth"])
        )
        state = 0.0
        for j in range(1, len(t)):
            state += (1 - np.exp(-(t[j] - t[j - 1]) / leg["travel"])) * (
                force[j] - state
            )
            rise[j] += state
    return interpolate(list(zip(t, rise)), clock, 1800)


def compare(base, key, sid, t, z, shore=False):
    y = interpolate(usgs(key, sid), t, 360)
    legs = list(paths())[: 1 if sid == KB else 2]
    if shore:
        # Project the final wind fetch to the actual gauge instead of the
        # channel junction. Keep the previous section-mean depth.
        end = [-74.1475, 40.449167] if sid == KB else [-74.281389, 40.492222]
        start = [-74.0094, 40.47854] if sid == KB else [-74.125, 40.492]
        dx, dy = (
            (np.asarray(end) - start)
            * 111195
            * np.array([np.cos(np.deg2rad(start[1])), 1])
        )
        depth = legs[-1]["depth"]
        legs[-1] = {
            "dx": dx,
            "dy": dy,
            "depth": depth,
            "travel": np.hypot(dx, dy) / np.sqrt(9.81 * depth),
        }
    r = wind(key, legs, t)
    ok = np.isfinite(y + r + z)
    a = np.where(ok, y, np.nan)

    def curve(v):
        # Reject a peak near missing observations, including either shoulder.
        peak = int(np.nanargmax(v))
        # Stop at the first missing observation on either side. A gap
        # before the rising shoulder must not invalidate a measured peak.
        left = right = peak
        if not ok[peak]:
            return None
        while left > 0 and ok[left - 1]:
            left -= 1
        while right + 1 < len(t) and ok[right + 1]:
            right += 1
        if min(peak - left, right - peak) < 10:
            return None
        section = slice(left, right + 1)
        return base.crest_curve_shape_metrics(t[section], v[section])

    obs = curve(a)

    def score(v):
        m = stats(a, v)
        shape = curve(v)
        if not obs or not shape or not ok[abs(t - t[int(np.argmax(z))]) <= 3600].all():
            return dict(m, peak=None)
        lag = []
        for k in ("rising_minus20cm_ts", "crest_ts", "falling_minus20cm_ts"):
            lag.append(
                (shape[k] - obs[k]) / 60 if obs.get(k) and shape.get(k) else None
            )
        return dict(
            m,
            peak=shape["crest_m"],
            peak_time=shape["crest_time_utc"],
            delta_m=shape["crest_m"] - obs["crest_m"],
            lag_min=lag,
        )

    anchor, corrected = score(z), score(z + r)
    valid = False
    if corrected["peak"] and all(d is not None for d in corrected["lag_min"]):
        rise, pk, fall = corrected["lag_min"]
        valid = (
            abs(corrected["delta_m"]) <= 0.1
            and abs(pk) <= 15
            and max(abs(rise), abs(fall)) <= 30
            and corrected["rmse"] < anchor["rmse"]
        )
    result = {
        "plain": anchor,
        "wind": corrected,
        "observed": obs if corrected["peak"] else None,
        "passes": bool(valid),
        "possible": len(t),
    }
    if key == "sandy" and sid == KB:
        i = int(np.nanargmax(z + r))
        result["peak_only"] = {
            "model_peak_m": (z + r)[i],
            "time": utc(t[i]),
            "difference_m": (z + r)[i] - 13.8 * 0.3048,
            "lag_minutes": (t[i] - stamp("2012-10-30T00:54")) / 60,
        }
    return result


def simulate(base, key, sea=None):
    a, b = STORMS[key]
    start, end = stamp(iso(a)), stamp(iso(b))
    dt = 300
    steps = (end - start) // dt
    inlet = sea if sea is not None else level(key, "8531680")
    inflow = {s: usgs(key, s) for s in RIVERS if key != "sandy" or s != "01358000"}
    if key == "sandy":
        inflow["01358000"] = base.c96.fetch_usgs_series(
            "01358000", "00060", iso(a), iso(b)
        )
    streams = dict(inflow, **{"8531680": inlet, "8516945": level(key, "8516945")})

    def source(src, site, q, t0, t1):
        if q not in ("discharge", "water_level"):
            return []
        data = streams[site]
        if not data:
            raise ValueError(site)
        return base.c96.densify_for_drive(data, t0, t1, q, 0.0)

    drv = open_network.drive(ROOT / "regions/ny-harbor", "tidal", source, start, steps)
    sv = open_network.solver(drv)
    names = drv.net.node_ids
    site = SA if key == "sandy" else KB
    i = names.index("perth-amboy" if site == SA else "great-kills-fairway")
    levels = []
    for _ in range(steps):
        sv.step([], [])
        levels.append(sv.node_levels()[i])
    t = np.arange(start + 2 * 86400, end + 1, 360)
    if key == "sandy":
        t = t[(t >= stamp("2012-10-29T06")) & (t <= stamp("2012-10-31"))]
    z = np.interp(t, start + dt * np.arange(1, steps + 1), levels)
    return dict(
        compare(base, key, site, t, z), shore=compare(base, key, site, t, z, True)
    )


def main():
    base = experiment(105).c102_mod
    base.c96.CACHE_DIR = DATA / "cache/c96"
    peak = next(
        p["properties"]
        for p in raw("peaks" + SA)["features"]
        if p["properties"]["water_year"] == 2013
    )
    ts, h = max(usgs("sandy", SA), key=lambda x: x[1])
    assert (
        ts == stamp(peak["time"] + "T" + peak["time_of_day"])
        and abs(h - 0.3048 * float(peak["value"])) < 0.004
    )
    out = {"annual_peak": peak, "continuous_peak": [utc(ts), h], "gap_checks": {}}
    for sid in (KB, "01407600", "01407770"):
        p = raw("sandy" + sid)["features"]
        times = [stamp(x["properties"]["time"]) for x in p if x["properties"]["value"]]
        out["gap_checks"][sid] = sum(abs(t - ts) <= 3600 for t in times)

    def sample(arm, site, t, y, z):
        if "eyewall" in arm:
            sid = site.split("_")[1]
            out["frozen_" + sid] = compare(base, "sandy", sid, t, z)
            out["shore_" + sid] = compare(base, "sandy", sid, t, z, True)

    # Capture the original Sandy Hook forcing without using any interior data.
    frozen = []
    drive = open_network.drive

    def take(region, name, source, start, steps):
        frozen.append(
            source("noaa-tides", "8531680", "water_level", start, start + steps * 300)
        )
        return drive(region, name, source, start, steps)

    with (
        patch.object(base, "_ogc_query", return_value=[]),
        patch.object(open_network, "drive", take),
    ):
        result = base.run_c102b_sandy_raritan_and_shoulder_timing(sample=sample)
        out["references"] = result["usgs_raritan_reference_peaks"]
        st = result["arms"]["frozen_c0_outer_bight_eyewall"]["stations"]
        assert st["usgs_01407081_keansburg_raritan_bay"]["observed_shape"] is None
        assert (
            st["usgs_01406710_south_amboy_raritan_head"]["observed_shape"]["crest_ts"]
            == ts
        )
    for key in ("dec", "jan"):
        out[key] = simulate(base, key)
    # NOAA Technical Report NOS CO-OPS 067, p.206. Independent high-water
    # marks constrain amplitude, never the time of peak or the interior level.
    fail, last = level("sandy", "8531680")[-1]
    t, z = np.array(frozen[-1]).T
    crest = last + 0.274
    out["boundary"] = {
        "last_time": utc(fail),
        "last_m": last,
        "hwm_m": crest,
        "frozen_peak_m": np.max(z),
        "time": utc(t[z.argmax()]),
    }
    out["all_flows"] = simulate(base, "sandy", frozen[-1])
    # Adjust only the excess above the last level after the outage.
    assert z.max() > last
    where = (t > fail) & (z > last)
    z[where] = last + (z[where] - last) * 0.274 / (z.max() - last)
    out["high_water"] = simulate(base, "sandy", list(zip(t, z)))
    for k, v in out.items():
        if isinstance(v, dict) and "plain" in v:
            print(k, v["plain"]["n"], v["plain"]["rmse"], v["wind"], v["passes"])
    print(out["boundary"])
    save("storm", out)


if __name__ == "__main__":
    main()
