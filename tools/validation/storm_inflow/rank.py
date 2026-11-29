"""The false-precision test of issue #116: for each stretch between real
gauges (and below each lone release gauge), how much water the model puts in
the wrong place in storms, and for how long, against what the gauges' own
accuracy allows.

    python -I tools/validation/storm_inflow/rank.py [--cache DIR]

prints the tables of results.md.

Reads `stretches.toml` beside it and the region's reach geometry
(regions/sf-bay-delta/<reach>.json, region.toml). Fetches, and keeps in the
cache (default: the system's temporary folder):

- daily discharge, water years 2017 to 2026: USGS's daily means
  (ref:usgs_waterdata), CDEC's daily, hourly or event values (ref:cdec);
- USGS's field measurements at the stretch's gauges, for the water's speed;
- NHDPlus V2 flowlines along each reach (ref:nhdplus, through NLDI,
  ref:nldi): the drainage area along the main stem and every tributary
  joining it, with its area and where it joins.

For each stretch:

1. Length L, and travel time T = L / (1.5 v): the model's own wave speed
   (fdmr_plugins.river_routing.model, WAVE_TO_WATER), v the water's speed
   from a power law v = c Q^b fitted to the field measurements, at the
   stretch's median storm flow.
2. The drainage area entering along it that no gauge measures, and where:
   NHDPlus's area at the foot less the top's and the gauged inflows'.
3. The ungauged inflow in each storm, as water: the foot gauge less the
   top gauge and gauged inflows, each shifted by its travel time to the foot
   (G = D(t) - U(t - T) - sum J(t - T_j)), over each storm's days; its share
   of the storm's water at the foot is s. Where there is no gauge at the foot,
   a gauge part way down (`check`) or a nearby catchment's runoff per km2
   (`like`) gives it, scaled to the ungauged area: an estimate, said so.

How much of it the model misplaces: between two gauges the flow is a blend of
the two records by distance (model.build), so at a fraction f of the way down
it carries f of the water the stretch gains; the water really entered where
the area enters, a(x) of it by x. Below a lone release gauge it carries none
of it. The misplaced share at x is |f(x) M - (G a(x) + J(x))| / Q (blended)
or (G a(x) + J(x)) / Q (lone), J(x) the gauged inflows joined by x; w is its
mean along the stretch.

What it changes on the page: a release crossing the stretch travels at the
water's speed, v ~ Q^b, so too little or too much water shifts its arrival by
about dT = b w T (and its spread with it, dispersion growing with speed). The
gauges' own accuracy, epsilon (USGS's "good" records, 95% of days within 10%,
ref:usgs_wdr1983), shifts it by b epsilon T. A stretch earns a virtual gauge
only where its ungauged water's dT clears both b epsilon T and the hour within
which the blend is right anyway (the owner's figure, issue #116). Where the
water is lost (it enters the Delta model without it), the Delta's inflow and
the concentration of anything in it are off by s: that clears where s >
epsilon.

Gauged inflows the blend spreads (J) are reported apart: they need no
estimate, only placing where they join.

Standard library only.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import statistics
import sys
import tempfile
import time
import tomllib
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REGION = ROOT / "regions" / "sf-bay-delta"
CFS = 0.028316846592  # m3/s per ft3/s
FT = 0.3048
SQMI = 2.589988  # km2
WAVE_TO_WATER = 1.5  # the model's wave speed over the water's (fdmr_plugins.river_routing.model)
USGS = "https://api.waterdata.usgs.gov/ogcapi/v0/collections"
CDEC = "https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet"
NLDI = "https://api.water.usgs.gov/nldi/linked-data"
WMA = "https://api.water.usgs.gov/geoserver/wmadata/ows"
PST = dt.timezone(dt.timedelta(hours=-8))
CACHE = Path(tempfile.gettempdir()) / "fdmr-storm-inflow"


# ---------------------------------------------------------------- fetching

def get_json(url: str):
    """A JSON answer, from the cache if it has it."""
    f = CACHE / (hashlib.sha1(url.encode()).hexdigest() + ".json")
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "fdmr-validation"})
            with urllib.request.urlopen(req, timeout=180) as r:
                data = json.loads(r.read().decode("utf-8"))
            break
        except Exception:
            if attempt == 3:
                raise
            time.sleep(5 * (attempt + 1))
    CACHE.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(data), encoding="utf-8")
    return data


def usgs_items(collection: str, query: dict) -> list[dict]:
    out, url = [], f"{USGS}/{collection}/items?" + urllib.parse.urlencode({**query, "f": "json", "limit": 10000})
    while url:
        d = get_json(url)
        out += d.get("features", [])
        url = next((ln["href"] for ln in d.get("links", []) if ln.get("rel") == "next"), None)
    return out


def usgs_daily(site: str, start: str, end: str, code: str = "00060") -> dict[dt.date, float]:
    """Daily means: discharge (00060), or a tidal gauge's tidally filtered discharge (72137)."""
    feats = usgs_items("daily", {"monitoring_location_id": f"USGS-{site}", "parameter_code": code,
                                 "statistic_id": "00003", "time": f"{start}/{end}"})
    out = {}
    for f in feats:
        p = f["properties"]
        if p.get("value") not in (None, ""):
            out[dt.date.fromisoformat(p["time"][:10])] = float(p["value"]) * CFS
    return out


def cdec_daily(station: str, sensor: str, dur: str, start: str, end: str) -> dict[dt.date, float]:
    """Daily means; hourly or event values averaged over Pacific Standard Time days."""
    s, e = dt.date.fromisoformat(start), dt.date.fromisoformat(end)
    sums: dict[dt.date, list[float]] = {}
    step = dt.timedelta(days=3650 if dur == "D" else 90)
    a = s
    while a <= e:
        b = min(e, a + step)
        q = urllib.parse.urlencode({"Stations": station, "SensorNums": sensor, "dur_code": dur, "Start": a.isoformat(), "End": b.isoformat()})
        for row in get_json(f"{CDEC}?{q}"):
            v = row.get("value")
            if v is None or v in (-9999, -9998, -9997) or v < 0:
                continue
            day = dt.datetime.strptime(row["date"].strip(), "%Y-%m-%d %H:%M").date()
            sums.setdefault(day, []).append(float(v) * CFS)
        a = b + dt.timedelta(days=1)
    return {d: sum(v) / len(v) for d, v in sums.items() if dur == "D" or len(v) >= (20 if dur == "H" else 80)}


def series(spec: str, start: str, end: str) -> tuple[float, dict[dt.date, float]]:
    sign = -1.0 if spec.startswith("-") else 1.0
    kind, *rest = spec.lstrip("-").split(":")
    if kind == "usgs":
        return sign, usgs_daily(rest[0], start, end, *rest[1:])
    return sign, cdec_daily(rest[0], rest[1], rest[2], start, end)


def site_of(spec: str) -> str:
    return spec.lstrip("-").split(":")[1]


def usgs_area_km2(site: str) -> float | None:
    p = get_json(f"{USGS}/monitoring-locations/items/USGS-{site}?f=json")["properties"]
    a = p.get("drainage_area")
    return float(a) * SQMI if a not in (None, "") else None


def usgs_lonlat(site: str) -> tuple[float, float]:
    c = get_json(f"{USGS}/monitoring-locations/items/USGS-{site}?f=json")["geometry"]["coordinates"]
    return float(c[0]), float(c[1])


def velocity_law(sites: list[str]) -> list[tuple[float, float]]:
    """(c, b) of v = c Q^b, SI, from each site's field measurements."""
    laws = []
    for s in sites:
        xs, ys = [], []
        for f in usgs_items("channel-measurements", {"monitoring_location_id": f"USGS-{s}"}):
            p = f["properties"]
            try:
                q = float(p["channel_flow"]) * CFS
                v = float(p["channel_velocity"]) * FT
            except (KeyError, TypeError, ValueError):
                continue
            if q > 0.5 and v > 0.01:
                xs.append(math.log(q))
                ys.append(math.log(v))
        if len(xs) >= 8:
            mx, my = statistics.fmean(xs), statistics.fmean(ys)
            b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
            laws.append((math.exp(my - b * mx), b))
    return laws


# ---------------------------------------------------------------- NHDPlus

def wma(cql: str, props: str) -> list[dict]:
    q = urllib.parse.urlencode({"service": "WFS", "version": "1.0.0", "request": "GetFeature", "typeName": "wmadata:nhdflowline_network",
                                "outputFormat": "application/json", "propertyName": props, "CQL_FILTER": cql})
    return [f["properties"] for f in get_json(f"{WMA}?{q}").get("features", [])]


PROPS = "comid,gnis_name,lengthkm,pathlength,totdasqkm,divdasqkm,areasqkm,divergence,hydroseq,dnhydroseq,levelpathi"


def attrs(comids: list[int]) -> list[dict]:
    out = []
    for i in range(0, len(comids), 80):
        out += wma(f"comid IN ({','.join(str(c) for c in comids[i:i + 80])})", PROPS)
    return out


def position(lon: float, lat: float) -> int:
    d = get_json(f"{NLDI}/comid/position?coords=POINT({lon:.6f}%20{lat:.6f})&f=json")
    return int(d["features"][0]["properties"]["comid"])


def main_stem(reach: str, cfg: dict, geo: dict) -> list[dict]:
    """The reach's NHDPlus flowlines, top to foot, each with `km`: the chainage
    of its downstream end, from the reach's top."""
    length_km = geo.get("model_length_m", geo["length_m"]) / 1000
    line = cfg.get("line", {})
    if line.get("source") == "nhd":
        comids, run, last = set(), 0.0, None
        for x, y, *_ in geo["coords"]:
            if last is not None:
                run += dist_m(last, (x, y))
            if last is None or run >= 1000:
                comids.add(position(x, y))
                run = 0.0
            last = (x, y)
        got = attrs(sorted(comids))
        fl = [a for a in got if (a.get("gnis_name") or "").strip() in set(line["names"])]
        if not fl:  # NHDPlus V2 names none of them: every flowline under the line, but braids
            fl = [a for a in got if int(a.get("divergence") or 0) != 2]
    else:
        top = position(*geo["coords"][0][:2])
        d = get_json(f"{NLDI}/comid/{top}/navigation/DM/flowlines?distance={length_km + 2:g}&f=json")
        fl = attrs(sorted({int(f["properties"]["nhdplus_comid"]) for f in d["features"]}))
        path = next(a["levelpathi"] for a in fl if int(a["comid"]) == top)
        fl = [a for a in fl if a["levelpathi"] == path]  # not the river it runs into
    fl.sort(key=lambda a: -float(a["pathlength"]))
    km = 0.0
    for a in fl:
        km += float(a["lengthkm"])
        a["km"] = km
    return [a for a in fl if a["km"] - float(a["lengthkm"]) <= length_km]


def tributaries(fl: list[dict]) -> list[dict]:
    """Flowlines that end in the main stem, not on it: each with its area and
    `km`, where it joins (the top of the main-stem flowline it flows into)."""
    main = {int(a["hydroseq"]): a for a in fl}
    on = {int(a["comid"]) for a in fl}
    out = []
    hs = sorted(main)
    for i in range(0, len(hs), 80):
        for t in wma(f"dnhydroseq IN ({','.join(str(h) for h in hs[i:i + 80])})", PROPS):
            if int(t["comid"]) in on:
                continue
            m = main[int(t["dnhydroseq"])]
            out.append({**t, "km": m["km"] - float(m["lengthkm"]), "name": (t.get("gnis_name") or "").strip() or "(unnamed)"})
    return out


def area_at(fl: list[dict], km: float) -> float:
    for a in fl:
        if a["km"] >= km - 1e-6:
            return float(a["divdasqkm"])
    return float(fl[-1]["divdasqkm"])


def dist_m(a, b) -> float:
    k = math.cos(math.radians((a[1] + b[1]) / 2))
    return math.hypot((b[0] - a[0]) * k, b[1] - a[1]) * 111_195.0


def chainage_at(geo: dict, lon: float, lat: float) -> float:
    i = min(range(len(geo["coords"])), key=lambda j: dist_m(geo["coords"][j], (lon, lat)))
    return geo["chainage_m"][i] / 1000


# ---------------------------------------------------------------- the test

def lagged(s: dict[dt.date, float], d: dt.date, lag_days: float) -> float | None:
    """s at d - lag, linear between days."""
    t = d - dt.timedelta(days=math.floor(lag_days))
    frac = lag_days - math.floor(lag_days)
    a, b = s.get(t), s.get(t - dt.timedelta(days=1))
    if a is None or b is None:
        return None
    return (1 - frac) * a + frac * b


def storms(s: dict[dt.date, float], pct: float) -> list[list[dt.date]]:
    """Runs of days above the series' percentile, merged across gaps of up to
    3 days, each widened by a day before and two after."""
    vals = sorted(s.values())
    if len(vals) < 300:
        return []
    thr = vals[int(len(vals) * pct / 100)]
    days = sorted(d for d, v in s.items() if v >= thr)
    events: list[list[dt.date]] = []
    for d in days:
        if events and (d - events[-1][-1]).days <= 4:
            events[-1].append(d)
        else:
            events.append([d])
    return [[e[0] + dt.timedelta(days=k) for k in range(-1, (e[-1] - e[0]).days + 3)] for e in events]


def measure(st: dict, cfg: dict, start: str, end: str) -> dict:
    reach = st["reach"]
    geo = json.loads((REGION / f"{reach}.json").read_text(encoding="utf-8"))
    rcfg = next(r for r in cfg["reaches"] if r["id"] == reach)
    gauges = {g["site"]: g for g in cfg["gauges"] if g["reach"] == reach}
    ch = geo.get("gauges_m", {})
    end_km = geo.get("model_length_m", geo["length_m"]) / 1000
    top_km = float(st["top_km"]) if "top_km" in st else ch.get(site_of(st["top"]), 0.0) / 1000
    foot_km = ch[site_of(st["foot"])] / 1000 if "foot" in st else end_km
    L = foot_km - top_km

    fl = main_stem(reach, rcfg, geo)
    tribs = tributaries(fl)

    def gauge_area(spec: str, j: dict | None = None) -> float:
        if j is not None and "area_km2" in j:
            return float(j["area_km2"])
        s = site_of(spec)
        if spec.lstrip("-").startswith("usgs:"):
            a = usgs_area_km2(s)
            if a:
                return a
        g = next((g for g in cfg["gauges"] if g["site"] == s), {})
        if g.get("usgs_site"):
            a = usgs_area_km2(g["usgs_site"])
            if a:
                return a
            return float(next(iter(attrs([position(*usgs_lonlat(g["usgs_site"]))])))["divdasqkm"])
        return float(next(iter(attrs([position(g["lon"], g["lat"])])))["divdasqkm"])

    joins, land = [], []
    for j in st.get("joins", []):
        s = site_of(j["series"])
        if "km" in j:
            km = float(j["km"])
        elif "at" in j:
            km = chainage_at(geo, *j["at"])
        elif "name" in j:
            km = max((t for t in tribs if t["name"] == j["name"]), key=lambda t: float(t["totdasqkm"]))["km"]
        else:
            km = geo["tributary_joins_m"][s] / 1000
        if j.get("ungauged"):  # a gauge with no record over these storms: its land counts as ungauged
            land.append((km, gauge_area(j["series"], j), j.get("label", s)))
            continue
        joins.append({**j, "km": km, "area": gauge_area(j["series"], j)})

    # The land entering along the stretch: every NHDPlus flowline ending in the
    # main stem (by its divergence-routed area, so a braid or a bypass that
    # carries the river's own water counts only its own land), and each
    # main-stem flowline's own catchment. A gauged tributary counts only its
    # part below the gauge.
    inc: list[tuple[float, float, str]] = []  # (km, km2, name)
    for a in fl:
        if top_km < a["km"] - float(a["lengthkm"]) / 2 <= foot_km:
            inc.append((a["km"] - float(a["lengthkm"]) / 2, float(a.get("areasqkm") or 0.0), ""))
    for t in tribs:
        if not (top_km < t["km"] <= foot_km + 0.5) or int(t.get("divergence") or 0) == 2:
            continue
        if any(abs(t["km"] - x["km"]) <= 1.0 and float(t["divdasqkm"]) >= x["over_km2"] for x in st.get("exclude", [])):
            continue  # counted in another stretch (stretches.toml says why)
        a = float(t["divdasqkm"])
        gauged = [j for j in joins if abs(t["km"] - j["km"]) < 2.5 and j["area"] > 0]
        if gauged and a >= 0.5 * max(j["area"] for j in gauged):
            a = max(0.0, a - max(j["area"] for j in gauged))
        inc.append((min(t["km"], foot_km), a, t["name"]))
    inc += land
    if "ungauged_km2" in st:  # where NHDPlus does not follow the channel: given, with its reason
        inc = [(foot_km, float(st["ungauged_km2"]), "")]
    inc.sort()
    ung_area = sum(a for _, a, _ in inc)
    entries = sorted(((a, k - top_km, n) for k, a, n in inc if n and a >= 5), reverse=True)
    a_top = area_at(fl, top_km + 0.5)
    a_foot = a_top + ung_area + sum(j["area"] for j in joins if top_km < j["km"] <= foot_km)

    # a(x): the share of the ungauged area entered by x.
    xs = [top_km + L * (k + 0.5) / 200 for k in range(200)]

    def entered(x: float) -> float:
        return sum(a for k, a, _ in inc if k <= x)

    ax = [entered(x) / ung_area if ung_area > 0 else 0.0 for x in xs]

    # Travel time at storm flow.
    laws = velocity_law(st.get("measured", []))
    sign_top, top = series(st["top"], start, end)
    foot = series(st["foot"], start, end)[1] if "foot" in st else None
    jser = [(j, *series(j["series"], start, end)) for j in joins]
    check = series(st["check"]["series"], start, end)[1] if "check" in st else None
    like = series(st["like"], start, end)[1] if "like" in st else None
    boundary = series(st["boundary"], start, end)[1] if "boundary" in st else None
    storm_series = foot if foot is not None else (check if check is not None else (like if like is not None else top))
    events = storms(storm_series, cfg["_t"]["storm_percentile"])
    scale = 0.0
    if check is not None:
        ck_km = chainage_at(geo, *st["check"]["at"])
        ck_area = max(1.0, entered(ck_km))
        scale = ung_area / ck_area
    elif like is not None:
        scale = ung_area / usgs_area_km2(site_of(st["like"]))
    if foot is not None:
        peaks = [max(foot.get(d, 0.0) for d in e) for e in events]
    else:  # the stretch's own storm flow: the release, the gauged inflows and the ungauged water
        peaks = [max(top.get(d, 0.0) for d in e) + sum(max(sg * s.get(d, 0.0) for d in e) for _, sg, s in jser)
                 + (max(storm_series.get(d, 0.0) for d in e) * scale if storm_series is not top else 0.0) for e in events]
    q_storm = statistics.median(peaks) if peaks else 1.0
    if laws:
        v = statistics.fmean(c * q_storm**b for c, b in laws)
        b = statistics.fmean(b for _, b in laws)
    else:  # the region's channel for the gauge: wide-channel uniform flow
        ch_ = gauges[site_of(st["top"])]["channel"]
        h = (q_storm * ch_["manning_n"] / (ch_["width_m"] * math.sqrt(ch_["slope"]))) ** 0.6
        v, b = q_storm / (ch_["width_m"] * h), 0.4
    c = WAVE_TO_WATER * v
    T_h = L * 1000 / c / 3600
    T_d = T_h / 24

    # The ungauged water, storm by storm.
    if check is not None:
        lag_ck = T_d * (ck_km - top_km) / L

    rows = []
    for e in events:
        G = Jt = Q = Top = 0.0
        ok = True
        peak_day = max(e, key=lambda d: storm_series.get(d, 0.0))
        for d in e:
            u = lagged(top, d, T_d) if foot is not None else top.get(d)
            raw = [(sg, lagged(s, d, T_d * (foot_km - j["km"]) / L) if foot is not None else s.get(d)) for j, sg, s in jser]
            if u is None or any(x is None for _, x in raw):
                ok = False
                break
            jsum = sum(sg * x for sg, x in raw)
            if foot is not None:
                q = foot.get(d)
                if q is None:
                    ok = False
                    break
                g = q - u - jsum
            else:
                if check is not None:
                    cq, cu = check.get(d), lagged(top, d, lag_ck)
                    if cq is None or cu is None:
                        ok = False
                        break
                    g = (cq - cu - sum(sg * s.get(d, 0.0) for j, sg, s in jser if j["km"] <= ck_km)) * scale
                elif like is not None:
                    lq = like.get(d)
                    if lq is None:
                        ok = False
                        break
                    g = lq * scale
                else:
                    g = 0.0
                q = u + jsum + g
            G += g
            Jt += jsum
            Q += q
            Top += u
        if not ok or Q <= 0:
            continue
        s_g, s_j = G / Q, Jt / Q
        # Its share of the Delta inflow it joins: the boundary flow the Delta
        # model takes, which holds none of it.
        if boundary is not None:
            B = sum(boundary.get(d, 0.0) for d in e)
        else:
            B = Q - G
        s_delta = G / (B + G) if B + G > 0 else 0.0
        # The same with a third of the estimated water: is an estimate's yes robust?
        s_delta3 = (G / 3) / (B + G / 3) if B + G / 3 > 0 else 0.0
        # Misplaced share along the stretch, mean over x.
        f = [(x - top_km) / L for x in xs]
        shares = join_shares(jser, e, T_d, foot_km, L, foot is not None, Q)
        jx = [sum(sh for j, sh in zip(joins, shares) if j["km"] <= x) for x in xs]
        if foot is not None:
            e_g = max(abs(fk * s_g - s_g * ak) for fk, ak in zip(f, ax))
            w_g = statistics.fmean(abs(fk * s_g - s_g * ak) for fk, ak in zip(f, ax))
            w_j = statistics.fmean(abs(fk * s_j - jk) for fk, jk in zip(f, jx))
            w = statistics.fmean(abs(fk * (s_g + s_j) - (s_g * ak + jk)) for fk, ak, jk in zip(f, ax, jx))
        else:
            e_g = max(s_g * ak for ak in ax)
            w_g = statistics.fmean(s_g * ak for ak in ax)
            w_j = statistics.fmean(jx)
            w = w_g + w_j
        rows.append({"day": peak_day, "peak": storm_series.get(peak_day, 0.0), "s_g": s_g, "s_delta": s_delta, "s_delta3": s_delta3, "yield": G / len(e) / ung_area if ung_area else 0.0, "q_join": (B + G) / len(e), "s_j": s_j, "e_g": e_g, "w_g": w_g, "w_j": w_j, "w": w,
                     "dT_g": b * w_g * T_h, "dT_j": b * w_j * T_h})
    return {"stretch": st, "L": L, "T_h": T_h, "v": v, "b": b, "q_storm": q_storm, "ung_area": ung_area, "a_top": a_top, "a_foot": a_foot,
            "entries": entries, "events": rows, "joins": joins, "laws": len(laws)}


def join_shares(jser, e, T_d, foot_km, L, blended, Q) -> list[float]:
    """Each gauged inflow's share of the storm's water at the foot."""
    out = []
    for j, sg, s in jser:
        tot = 0.0
        for d in e:
            x = lagged(s, d, T_d * (foot_km - j["km"]) / L) if blended else s.get(d)
            tot += sg * (x or 0.0)
        out.append(tot / Q)
    return out


def clears(e: dict, m: dict, eps: float, floor_h: float) -> bool:
    """Does this storm's ungauged water clear the bar?"""
    if m["stretch"]["fate"] == "lost" and e["s_delta"] > eps:
        return True
    return e["s_g"] > 0 and e["w_g"] > eps and e["dT_g"] > max(m["b"] * eps * m["T_h"], floor_h)


def verdict(m: dict, eps: float, floor_h: float) -> tuple[str, str, float]:
    """Yes where the median storm clears the bar: in the reach (a release's
    arrival) or, for water lost, at the Delta's inflow. The score ranks."""
    ev = m["events"]
    fate = m["stretch"]["fate"]
    if not ev:
        return "no", "no storm with every gauge reporting", 0.0
    m["clear"] = sum(clears(e, m, eps, floor_h) for e in ev)
    s = statistics.median(e["s_g"] for e in ev)
    sd = statistics.median(e["s_delta"] for e in ev)
    w = statistics.median(e["w_g"] for e in ev)
    dT = statistics.median(e["dT_g"] for e in ev)
    bar = max(m["b"] * eps * m["T_h"], floor_h)
    if s < -eps:
        return "no", f"the stretch loses water in storms ({s:.0%}): spills, overbank flow and diversions, which a virtual inflow cannot give back", dT
    reach = w > eps and dT > bar
    delta = fate == "lost" and sd > eps
    if delta:
        sd3 = statistics.median(e["s_delta3"] for e in ev)
        robust = "" if "foot" in m["stretch"] or "check" in m["stretch"] else (
            f"; with a third of the estimated water, {sd3:.0%}" + (", still clear" if sd3 > eps else ", not clear: the estimate decides"))
        return "yes", (f"{sd:.0%} of the Delta inflow it joins is ungauged water the Delta model never gets: its volume, and the concentration of what it carries, "
                       f"wrong by more than the gauges' {eps:.0%}{robust}" + (f"; in the reach, arrival shift {dT:.1f} h against {bar:.1f} h" if reach else "")), 10 + sd
    if reach:
        return "yes", (f"misplaced water {w:.0%} of the flow for {m['T_h']:.0f} h: arrival shift {dT:.1f} h against {bar:.1f} h"
                       + (f"; but only {sd:.0%} of the Delta inflow it joins" if fate == "lost" else "")), dT
    if fate == "lost" and w <= eps:
        return "no", f"ungauged water {s:.0%} of the storm's, {sd:.0%} of the Delta inflow it joins: within the gauges' own {eps:.0%}", dT
    if fate == "lost" and sd <= eps:
        return "no", f"{sd:.0%} of the Delta inflow it joins, within the gauges' {eps:.0%}; in the reach, arrival shift {dT:.1f} h, within {bar:.1f} h", dT
    if w <= eps:
        return "no", f"misplaced water {w:.0%} of the flow on average along it, within the gauges' own {eps:.0%}", dT
    if dT <= bar:
        return "no", f"arrival shift {dT:.1f} h, within {bar:.1f} h (the gauges' own {m['b'] * eps * m['T_h']:.1f} h, or the hour)", dT
    return "yes", f"misplaced water {w:.0%} of the flow for {m['T_h']:.0f} h: arrival shift {dT:.1f} h against {bar:.1f} h", dT


def main() -> int:
    global CACHE
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--cache", type=Path, default=CACHE)
    args = ap.parse_args()
    CACHE = args.cache
    sys.stdout.reconfigure(encoding="utf-8")
    t = tomllib.loads((HERE / "stretches.toml").read_text(encoding="utf-8"))
    cfg = tomllib.loads((REGION / "region.toml").read_text(encoding="utf-8"))
    cfg["_t"] = t
    eps, floor_h = t["epsilon"], t["floor_h"]
    results = []
    for st in t["stretch"]:
        print(f"measuring {st['name']}", file=sys.stderr)
        m = measure(st, cfg, t["start"], t["end"])
        m["verdict"] = verdict(m, eps, floor_h)
        ev = m["events"]
        print(f"  L {m['L']:.1f} km, T {m['T_h']:.1f} h (v {m['v']:.2f} m/s, b {m['b']:.2f}, {m['laws']} laws, storm Q {m['q_storm']:.0f}), "
              f"area {m['a_top']:.0f} -> {m['a_foot']:.0f}, ungauged {m['ung_area']:.0f} km2, {len(ev)} storms, "
              f"s {[round(e['s_g'], 2) for e in ev]}: {m['verdict'][0]}", file=sys.stderr)
        results.append(m)
    results.sort(key=lambda m: (m["verdict"][0] != "yes", -m["verdict"][2]))
    write(results, t)
    thresholds(results, eps)
    return 0


def thresholds(results: list[dict], eps: float) -> None:
    """For each stretch that clears: the drainage area whose storm water alone
    would be epsilon of the flow it joins, at that stretch's storm runoff per km2."""
    rows = [m for m in results if m["verdict"][0] == "yes" and m["events"] and m["ung_area"] > 0]
    if not rows:
        return
    print()
    print("## The size at which a catchment's storm water reaches the gauges' accuracy")
    print()
    print(f"For each stretch that clears: its median storm runoff per km² of ungauged land, the median storm flow of what it joins "
          f"(the Delta inflow for water lost, else the stretch's foot), and the catchment area whose storm water alone is {eps:.0%} of that.")
    print()
    print("| Stretch | Storm runoff (L/s per km²) | Flow it joins in storms (m³/s) | Area for 10% (km²) |")
    print("| --- | --- | --- | --- |")
    for m in rows:
        y = statistics.median(e["yield"] for e in m["events"])
        qj = statistics.median(e["q_join"] for e in m["events"])
        print(f"| {m['stretch']['name']} | {y * 1000:.0f} | {qj:.0f} | {eps * qj / y:.0f} |" if y > 0 else f"| {m['stretch']['name']} | 0 | {qj:.0f} | - |")


def pct(x: float) -> str:
    return f"{x:+.0%}" if abs(x) >= 0.005 else "0%"


def write(results: list[dict], t: dict) -> None:
    eps = t["epsilon"]
    print("# Storm inflow between gauges: the ranking (#116)\n")
    print(f"`python -I tools/validation/storm_inflow/rank.py` on {dt.date.today():%d %b %Y}, water years 2017 to 2026 "
          f"(storms: days above each stretch's {t['storm_percentile']}th percentile). The bar: the gauges' own accuracy, "
          f"{eps:.0%} (ref:usgs_wdr1983), and the hour within which a blend is right anyway.\n")
    print("| Rank | Stretch | Length (km) | Travel at storm flow (h) | Ungauged area entering (km²) | Largest ungauged entries (km², km down) | Storms | Ungauged share of storm water: median (largest storm) | Misplaced: mean along it (worst point) | Arrival shift (h) | Share of the Delta inflow it joins | Storms clearing the bar | Gauged inflows the model spreads or misses: share, shift (h) | Virtual gauge? | Why |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for i, m in enumerate(results, 1):
        ev = m["events"]
        st = m["stretch"]
        if ev:
            big = max(ev, key=lambda e: e["peak"])
            s_med = statistics.median(e["s_g"] for e in ev)
            share = f"{pct(s_med)} ({pct(big['s_g'])}, {big['day']:%b %Y})"
            w = f"{statistics.median(e['w_g'] for e in ev):.1%} ({statistics.median(e['e_g'] for e in ev):.0%})"
            clr = f"{m.get('clear', 0)} of {len(ev)}"
            sd = pct(statistics.median(e["s_delta"] for e in ev)) if st["fate"] == "lost" else "held by a gauge"
            dT = f"{statistics.median(e['dT_g'] for e in ev):.1f}"
            sj = statistics.median(e["s_j"] for e in ev)
            gj = f"{pct(sj)}, {statistics.median(e['dT_j'] for e in ev):.1f}" if m["joins"] else "none"
        else:
            share = w = dT = clr = sd = "no record"
            gj = "none" if not m["joins"] else "no record"
        ent = "; ".join(f"{n} {a:.0f}, {k:.0f}" for a, k, n in m["entries"][:3]) or "none over 5 km²"
        how = {"blend": "", "downstream": " (water held further down)", "lost": " (into the Delta without it)"}[st["fate"]]
        est = " (est.)" if "foot" not in st else ""
        yes, why, _ = m["verdict"]
        print(f"| {i} | {st['name']}{how} | {m['L']:.1f} | {m['T_h']:.0f} | {m['ung_area']:.0f} | {ent} | {len(ev)} | {share}{est} | {w} | {dT} | {sd} | {clr} | {gj} | **{yes}** | {why} |")


if __name__ == "__main__":
    sys.exit(main())
