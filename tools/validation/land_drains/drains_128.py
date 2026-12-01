"""#128: what the land's drains return, under each land law, against what was
measured in them.

The model's drains: each land drain's daily salinity in the experiments'
as-built runs (fdmr_runner.experiment --transport LAWS writes it into
transport_<law>.json, check.drains), on DWR's historical inputs, 2014 to 2023.
The laws (fdmr_plugins.transport.land): `prescribed` (DWR's fixed seasonal
series, as QUAL takes them), `salt-balance` (Rath et al.'s six-month balance,
in one pass) and `soil-store` (the land unit's root zone, #128).

The measured:
1. **DWR's grab samples in the Delta's island drains** (ref:dwr_wq_discrete):
   MWQI's agricultural drain pumping plants, about 60 of them on 35 islands,
   1985 to 2004; DWR's Mayberry Farms drainage ditches on Sherman Island,
   July 2014 to July 2015; the drain at Arbor Road (south Delta), 2022 and
   2023. Field specific conductance, or the laboratory's where the field's
   is missing. Each station is placed on its DeltaCD subarea (ref:dwr_deltacd),
   whose drainage DeltaCD shares among DSM2 nodes; the model's value for it
   is those nodes' drains, weighted by the shares.
2. **USGS's surface-water salinity at Grizzly Island**, Suisun Marsh's
   managed wetlands, April, May and July of 2016 to 2019 (ref:schacter2021):
   published as shares of the wetland area above 2 ppt (3.6 mS/cm) and above
   9 ppt (14.8 mS/cm), across the four years.

Only each experiment's judged days count (experiments.toml, `judge_from` to
`judge_to`, #191): before them the channels are still filling with salt from
zero, as QUAL's do, and the land units take that fresh water in. #128 and
#173 scored every day of the runs; `--days all` still does.

Every law the runs hold is scored: the three laws, and the soil store with
the land's own salt sources (`soil-store+groundwater` and so on, #191).

Three comparisons, each in the standard measures (fdmr_plugins.measures)
where the data allow pairs:
- **Same days**: each sample whose day the runs cover (Mayberry Farms in the
  2015 experiment's run, Arbor Road in 2023's) against that day's drain.
- **Season by island**: MWQI's record does not overlap the runs (DWR's
  historical inputs start in September 2014). Per island, the median of its
  samples in each calendar month, against the mean of the island's modelled
  drain over the same calendar month in all four runs. It asks whether a law
  gets each island's level and seasonal cycle, not any one year.
- **Suisun's wetlands, 2018**: the share of the managed wetlands' area
  (land_units.json) whose drain's monthly mean is above 3.6 and above 14.8
  mS/cm in April, May and July 2018 (the 2018 experiment's run), against the
  bounds USGS give across 2016 to 2019. The survey sampled the ponds, whose
  water the drains return.

usage:
  python tools/validation/land_drains/drains_128.py fetch      (writes measured.csv, stations.json)
  python tools/validation/land_drains/drains_128.py score DIR [--days judged|all] [--out FILE]
      (DIR: the experiments' WORK folder, or an extract of its */*/transport_*.json; writes results.json)
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import tomllib
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "python"))

from fdmr_plugins.measures import standard  # noqa: E402

API = "https://data.cnra.ca.gov/api/3/action/datastore_search_sql"
STATIONS_RES = "24fc759a-ff0b-479a-a72a-c91a9384540f"  # DWR's discrete water quality: stations
LAB_RES = "a9e7ef50-54c3-4031-8e44-aa46f3c660fe"  # lab results
FIELD_RES = "1911e554-37ab-44c0-89b0-8d7044dd891d"  # field results
WHERE = ("(full_station_name ILIKE 'Ag Drain%' OR full_station_name ILIKE '%Drainage Ditch - Mayberry%' "
         "OR full_station_name ILIKE '%Drainage ditch - Mayberry%' OR station_number = 'B9542300' "
         "OR full_station_name ILIKE 'Staten Island New Ag Drain%')")
DELTACD = "https://raw.githubusercontent.com/CADWRDeltaModeling/deltacd/165022f54759672e8e6ae040db5589ffd9a3cb77"
LAWS = ("prescribed", "salt-balance", "soil-store")
PPT2, PPT9 = 3600.0, 14800.0  # uS/cm: USGS's 2 and 9 ppt (ref:schacter2021)
# USGS's bounds across 2016-2019 (ref:schacter2021, abstract): shares of the wetland area.
USGS = {"Apr-Jul": {"above_2ppt": (0.64, 1.00), "above_9ppt": (0.0, 0.42)},
        "May": {"above_2ppt": (0.81, 0.95), "above_9ppt": (0.05, 0.21)}}
MIN_MONTH_SAMPLES = 2  # samples in a calendar month for an island's median
MIN_MONTHS = 6  # calendar months with a median for an island to be compared


def sql(q: str) -> list[dict]:
    url = API + "?" + urllib.parse.urlencode({"sql": q})
    with urllib.request.urlopen(url, timeout=300) as r:
        d = json.loads(r.read().decode("utf-8"))
    if not d.get("success"):
        raise RuntimeError(str(d.get("error"))[:300])
    return d["result"]["records"]


def _ring_contains(ring, x, y) -> bool:
    inside = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    return inside


def _subarea_of(features, x, y):
    for f in features:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            if _ring_contains([tuple(p[:2]) for p in poly[0]], x, y) and \
                    not any(_ring_contains([tuple(p[:2]) for p in hole], x, y) for hole in poly[1:]):
                return f["properties"]
    return None


def fetch() -> None:
    import pyproj

    st = sql(f'SELECT station_id, station_number, station_name, full_station_name, latitude, longitude '
             f'FROM "{STATIONS_RES}" WHERE {WHERE} AND latitude BETWEEN 37.6 AND 38.5')
    ids = ",".join(f"'{s['station_id']}'" for s in st)
    field = sql(f'SELECT station_number, sample_code, sample_date, fdr_result FROM "{FIELD_RES}" '
                f"WHERE station_id IN ({ids}) AND parameter = 'SpecificConductance'")
    lab = sql(f'SELECT station_number, sample_code, sample_date, result FROM "{LAB_RES}" '
              f"WHERE station_id IN ({ids}) AND parameter IN ('Conductance', 'Specific Conductance')")
    samples = {}
    for r in lab:
        if r["result"] not in (None, ""):
            samples[(r["station_number"], r["sample_code"])] = (r["sample_date"], float(r["result"]), "lab")
    for r in field:  # the field reading where there is one
        if r["fdr_result"] not in (None, ""):
            samples[(r["station_number"], r["sample_code"])] = (r["sample_date"], float(r["fdr_result"]), "field")
    with urllib.request.urlopen(f"{DELTACD}/notebooks/maps/detaw_168_subareas.geojson", timeout=120) as r:
        features = json.loads(r.read().decode("utf-8"))["features"]
    with urllib.request.urlopen(f"{DELTACD}/tests/testinputs/inputs/drainage_factors_dsm2.csv", timeout=60) as r:
        factors = defaultdict(dict)
        for row in csv.DictReader(r.read().decode("utf-8").splitlines()):
            factors[int(row["area_id"])][row["node"]] = float(row["factor"])
    utm = pyproj.Transformer.from_crs("EPSG:4326", "EPSG:26910", always_xy=True)
    stations = {}
    for s in st:
        x, y = utm.transform(float(s["longitude"]), float(s["latitude"]))
        p = _subarea_of(features, x, y)
        sub = int(p["NEW_SUB"]) if p else None
        stations[s["station_number"]] = {"name": s["station_name"], "full_name": s["full_station_name"],
                                          "lat": float(s["latitude"]), "lon": float(s["longitude"]),
                                          "subarea": sub, "subarea_name": p["SUB_NAME"] if p else None,
                                          "nodes": factors.get(sub, {})}
    rows = sorted((k[0], v[0][:10], v[1], v[2], k[1]) for k, v in samples.items() if v[1] > 0)
    with open(HERE / "measured.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["station_number", "date", "ec_us_cm", "reading", "sample_code"])
        w.writerows(rows)
    (HERE / "stations.json").write_bytes((json.dumps({
        "source": "ref:dwr_wq_discrete (data.cnra.ca.gov, water-quality-data: stations, field and lab results); "
                  "subareas and node shares ref:dwr_deltacd (detaw_168_subareas.geojson, drainage_factors_dsm2.csv)",
        "stations": stations}, indent=1) + "\n").encode("utf-8"))
    placed = sum(1 for s in stations.values() if s["subarea"])
    print(f"{len(rows)} samples at {len(stations)} stations ({placed} on a DeltaCD subarea)")


def judged() -> dict[str, tuple[str, str]]:
    """Each experiment's judged days (experiments.toml): {name: (from, to)}, `to` excluded."""
    doc = tomllib.loads((ROOT / "regions/sf-bay-delta/experiments.toml").read_text(encoding="utf-8"))
    return {e["name"]: (e["judge_from"], e["judge_to"]) for e in doc["experiment"]}


def _runs(root: Path, days: str = "judged") -> dict[str, dict[str, dict]]:
    """Each law's as-built runs: {law: {experiment: {drain name: {day: value}}}},
    on the experiment's judged days only unless `days` is "all"."""
    out: dict = defaultdict(dict)
    window = judged()
    for p in sorted(root.glob("*/as-built/transport_*.json")):
        law, exp = p.stem[len("transport_"):], p.parent.parent.name
        drains = json.loads(p.read_text())["check"].get("drains")
        if drains:
            if days != "all":
                lo, hi = window[exp]
                drains = {n: {d: v for d, v in s.items() if lo <= d < hi} for n, s in drains.items()}
            out[law][exp] = drains
    return out


def _island(drains: dict, nodes: dict[str, float]) -> dict[str, float]:
    """An island's daily drain: its nodes' drains weighted by DeltaCD's shares."""
    s, w = defaultdict(float), defaultdict(float)
    for n, f in nodes.items():
        for d, v in drains.get(f"dicu_drain_{n}", {}).items():
            s[d] += f * v
            w[d] += f
    return {d: s[d] / w[d] for d in s if w[d] > 0}


def score(root: Path, days: str = "judged") -> dict:
    stations = json.loads((HERE / "stations.json").read_text(encoding="utf-8"))["stations"]
    meas = defaultdict(list)
    with open(HERE / "measured.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            meas[r["station_number"]].append((r["date"], float(r["ec_us_cm"])))
    runs = _runs(root, days)
    res: dict = {"laws": {}, "runs": {law: sorted(v) for law, v in runs.items()}, "days": days}
    for law in [x for x in LAWS if x in runs] + sorted(x for x in runs if x not in LAWS):
        exps = runs[law]
        merged: dict = defaultdict(dict)  # drain: {day: value} over all runs
        for drains in exps.values():
            for n, ser in drains.items():
                merged[n].update(ser)
        # Same days.
        same = defaultdict(lambda: ([], []))
        for sn, ss in meas.items():
            st = stations.get(sn)
            if not st or not st["nodes"]:
                continue
            isl = _island(merged, st["nodes"])
            for d, v in ss:
                if d in isl:
                    same[st["subarea_name"]][0].append(v)
                    same[st["subarea_name"]][1].append(isl[d])
        all_o = [x for o, _ in same.values() for x in o]
        all_m = [x for _, m in same.values() for x in m]
        same_out = {"all": standard(all_o, all_m), **{k: standard(o, m) for k, (o, m) in same.items()}}
        # Season by island.
        by_sub = defaultdict(lambda: defaultdict(list))
        nodes_of = {}
        for sn, ss in meas.items():
            st = stations.get(sn)
            if not st or not st["nodes"]:
                continue
            nodes_of[st["subarea_name"]] = st["nodes"]
            for d, v in ss:
                if d < "2014-01-01":  # MWQI's record; the recent samples are scored on their own days
                    by_sub[st["subarea_name"]][int(d[5:7])].append(v)
        obs, mod, islands = [], [], []
        for sub, months in sorted(by_sub.items()):
            med = {m: sorted(v)[len(v) // 2] for m, v in months.items() if len(v) >= MIN_MONTH_SAMPLES}
            if len(med) < MIN_MONTHS:
                continue
            isl = _island(merged, nodes_of[sub])
            mm = defaultdict(list)
            for d, v in isl.items():
                mm[int(d[5:7])].append(v)
            pairs = [(med[m], sum(mm[m]) / len(mm[m])) for m in sorted(med) if mm.get(m)]
            if not pairs:
                continue
            o, m = zip(*pairs)
            obs += o
            mod += m
            islands.append({"island": sub, "months": len(pairs), **standard(list(o), list(m))})
        # Suisun's wetlands, 2018.
        usgs = None
        units = json.loads((ROOT / "regions/sf-bay-delta/land_units.json").read_text(encoding="utf-8"))["units"]
        wet = {n: sum(t.get("managed-wetland", {}).values()) for n, t in units.items()}
        wet = {n: a for n, a in wet.items() if a > 0}
        if "suisun-gates-2018" in exps:
            dr = exps["suisun-gates-2018"]
            share = {}
            for label, months in (("Apr", (4,)), ("May", (5,)), ("Jul", (7,))):
                area = above2 = above9 = 0.0
                for n, a in wet.items():
                    v = [x for d, x in dr.get(f"dicu_drain_{n}", {}).items() if d.startswith("2018-") and int(d[5:7]) in months]
                    if not v:
                        continue
                    c = sum(v) / len(v)
                    area += a
                    above2 += a * (c > PPT2)
                    above9 += a * (c > PPT9)
                share[label] = {"above_2ppt": round(above2 / area, 3) if area else None,
                                "above_9ppt": round(above9 / area, 3) if area else None}
            def within(months, b):  # None where a month is not judged
                v = [share[m][k] for m in months for k in b]
                return None if None in v else all(b[k][0] <= share[m][k] <= b[k][1] for m in months for k in b)
            usgs = {"shares": share, "bounds": USGS,
                    "within": {"May": within(("May",), USGS["May"]), "Apr-Jul": within(("Apr", "May", "Jul"), USGS["Apr-Jul"])}}
        res["laws"][law] = {"same_days": same_out, "season": {"all": standard(obs, mod), "islands": islands},
                            "suisun_2018": usgs}
    return res


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("fetch")
    s = sub.add_parser("score")
    s.add_argument("root", type=Path)
    s.add_argument("--days", choices=("judged", "all"), default="judged",
                   help="the experiments' judged days only (the default), or every day of the runs")
    s.add_argument("--out", type=Path, default=HERE / "results.json")
    a = ap.parse_args()
    if a.cmd == "fetch":
        fetch()
    else:
        res = score(a.root, a.days)
        res["made"] = datetime.now().strftime("%Y-%m-%d")
        a.out.write_bytes((json.dumps(res, indent=1, default=float) + "\n").encode("utf-8"))
        for law, r in res["laws"].items():
            print(law, "same days", r["same_days"]["all"], "season", r["season"]["all"], "suisun", r["suisun_2018"])


if __name__ == "__main__":
    main()
