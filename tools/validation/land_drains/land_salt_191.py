"""#191: why the `soil-store` land law reads fresh on the long monthly record,
and the land's own salt. The rule-outs and the offline replays behind
land_salt_191.md.

The replays rebuild each land unit's store day by day from an experiment's
soil-store run (its drains' daily salinity, check.drains) and DWR's channel
depletion at the unit's node (DCD's diversion, seepage and drainage, in DWR's
DSM2 inputs, ref:dwr2026dsm2input): the salt the store took on a day is what
it gained plus what it drained. Rebuilt so, the four runs' salt taken,
returned and held at the end match the block's own ledger within 0.3%. The
replay then runs the store again from its own level (the run's last year,
cycled ten times) and with the land's own salt added. It leaves out one
thing the block has: a saltier drain makes its node saltier, and the next
day's take with it. So its scores are estimates; the runner's runs
(`--transport soil-store+...`) are the measure.

usage:
  python -I tools/validation/land_drains/land_salt_191.py fetch DATA
      DWR's DSM2 inputs (the DCD flows, read with pyhecdss), DeltaCD's factor
      tables and DWR's discrete channel conductance into DATA.
  python tools/validation/land_drains/land_salt_191.py ruleouts DATA RUNS
  python tools/validation/land_drains/land_salt_191.py replay DATA RUNS LABEL:UNITS:SOURCES...
      RUNS: the experiments' fixed-block runs (*/as-built/transport_soil-store.json and
      transport_prescribed.json). UNITS: node (as the block) or island (DeltaCD's
      subareas). SOURCES: + separated, from land.toml's farmed-island types
      (groundwater, fertilizer, peat), or none; groundwater@546 sets its conductance.
"""

from __future__ import annotations

import csv
import io
import json
import sys
import tomllib
import urllib.parse
import urllib.request
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(HERE))

from fdmr_plugins.transport.land import YEAR_S, load_units  # noqa: E402

REGION = ROOT / "regions/sf-bay-delta"
CFS = 0.028316846592
DSM2_ZIP = ("https://data.cnra.ca.gov/dataset/b167c7da-0c10-4687-9545-70e8b4b49db4/resource/"
            "ea5a737b-e761-45aa-a9c4-d185a7e0afc9/download/dsm2_input_2026-04-16_historical_update.zip")
DELTACD = "https://raw.githubusercontent.com/CADWRDeltaModeling/deltacd/165022f54759672e8e6ae040db5589ffd9a3cb77"
DCD_TABLES = ("diversion_factors_dsm2.csv", "drainage_factors_dsm2.csv", "subarea_info_dsm2.csv", "gwrates_dsm2.csv")
API = "https://data.cnra.ca.gov/api/3/action/datastore_search_sql"
FIELD_RES = "1911e554-37ab-44c0-89b0-8d7044dd891d"
STATIONS_RES = "24fc759a-ff0b-479a-a72a-c91a9384540f"
ACRE_M2 = 4046.8564224


# ---- fetch ----------------------------------------------------------------

def fetch(data: Path) -> None:
    import pyhecdss  # in WSL fdmr-dev's dss164 venv
    import pyhecdss._pyheclib as heclib

    if not hasattr(heclib, "intArray"):  # pyhecdss 1.5.12's SWIG module lost its array classes
        heclib.intArray, heclib.doubleArray = heclib.new_intArray, heclib.new_doubleArray
    data.mkdir(parents=True, exist_ok=True)
    z = data / "dsm2_input.zip"
    if not z.exists():
        urllib.request.urlretrieve(DSM2_ZIP, z)
    with zipfile.ZipFile(z) as f:
        for name in ("deltacd.dss", "smcd.dss"):
            (data / name).write_bytes(f.read(f"dsm2_studies/timeseries/{name}"))
        grid = f.read("dsm2_studies/common_input/channel_std_delta_grid.inp").decode()
    (data / "channel_std_delta_grid.inp").write_text(grid, encoding="utf-8")
    daily, monthly = {}, {}
    for name in ("deltacd.dss", "smcd.dss"):
        d = pyhecdss.DSSFile(str(data / name))
        for _, r in d.read_catalog().iterrows():
            c = str(r["C"])
            if c not in ("DIV-FLOW", "SEEP-FLOW", "DRAIN-FLOW"):
                continue
            df, _, _ = d.read_rts(f"/{r['A']}/{r['B']}/{c}//{r['E']}/{r['F']}/", "01JAN1985", "31DEC2023")
            s = df.iloc[:, 0]
            # pyhecdss gives each daily value at its day's start: the key is the day itself
            # (checked: the replay's salt ledger then matches the block's within 0.3%).
            daily[f"{r['B']}|{c}"] = {str(t)[:10]: round(float(v), 4) for t, v in s.items()
                                      if v == v and str(t)[:4] >= "2013"}
            m = s.resample("MS").mean() if hasattr(s, "resample") else s
            monthly[f"{r['B']}|{c}"] = {str(t)[:7]: round(float(v), 4) for t, v in m.items() if v == v}
    (data / "dcd_daily.json").write_text(json.dumps(daily))
    (data / "dcd_monthly.json").write_text(json.dumps(monthly))
    for t in DCD_TABLES:
        urllib.request.urlretrieve(f"{DELTACD}/tests/testinputs/inputs/{t}", data / t)
    urllib.request.urlretrieve(f"{DELTACD}/notebooks/maps/detaw_168_subareas.geojson", data / "subareas.geojson")

    def sql(q: str) -> list[dict]:
        with urllib.request.urlopen(API + "?" + urllib.parse.urlencode({"sql": q}), timeout=300) as r:
            return json.loads(r.read())["result"]["records"]

    st = sql(f'SELECT s.station_number, s.full_station_name, s.latitude, s.longitude FROM "{STATIONS_RES}" s '
             f"WHERE s.latitude BETWEEN 37.75 AND 38.3 AND s.longitude BETWEEN -121.9 AND -121.25 "
             f"AND s.full_station_name NOT ILIKE '%Drain%'")
    ids = ",".join(f"'{s['station_number']}'" for s in st)
    rows = []
    for lo, hi in (("1985-01-01", "2005-01-01"), ("2014-01-01", "2024-01-01")):
        rows += sql(f'SELECT station_number, sample_date, fdr_result FROM "{FIELD_RES}" WHERE station_number IN ({ids}) '
                    f"AND parameter = 'SpecificConductance' AND sample_date >= '{lo}' AND sample_date < '{hi}'")
    (data / "channel_ec.json").write_text(json.dumps({"stations": st, "samples": rows}))
    print(f"DCD: {len(daily)} series; channel conductance: {len(rows)} samples at {len(st)} stations")


# ---- shared ---------------------------------------------------------------

class Data:
    def __init__(self, data: Path, runs: Path) -> None:
        self.data, self.runs = data, runs
        self.daily = json.loads((data / "dcd_daily.json").read_text())
        self.monthly = json.loads((data / "dcd_monthly.json").read_text())
        self.stores = load_units(REGION)
        self.units = json.loads((REGION / "land_units.json").read_text(encoding="utf-8"))["units"]
        doc = tomllib.loads((REGION / "experiments.toml").read_text(encoding="utf-8"))
        self.judged = {e["name"]: (e["judge_from"], e["judge_to"]) for e in doc["experiment"]}
        self.soil = {p.parent.parent.name: json.loads(p.read_text())["check"]
                     for p in sorted(runs.glob("*/as-built/transport_soil-store.json"))}
        fac = {}
        for t in ("diversion", "drainage"):
            fac[t] = defaultdict(dict)
            with open(data / f"{t}_factors_dsm2.csv", encoding="utf-8") as f:
                for r in csv.DictReader(f):
                    fac[t][int(r["area_id"])][r["node"]] = float(r["factor"])
        with open(data / "subarea_info_dsm2.csv", encoding="utf-8") as f:
            self.info = {int(r["area_id"]): r for r in csv.DictReader(f)}
        self.acre = {a: float(r["acreage"]) * ACRE_M2 for a, r in self.info.items()}
        with open(data / "gwrates_dsm2.csv", encoding="utf-8") as f:
            last = list(csv.DictReader(f))[-1]
        self.gw = {int(k): float(v) for k, v in last.items() if k != "year"}
        self.div, self.drn = self._shares(fac["diversion"]), self._shares(fac["drainage"])
        self.factors = fac

    def _shares(self, fac: dict) -> dict:
        """Each subarea's share of each node's flow: its factor times its area, over all subareas' at the node."""
        den: dict = defaultdict(float)
        for b, m in fac.items():
            for n, f in m.items():
                den[n] += f * self.acre[b]
        return {a: {n: f * self.acre[a] / den[n] for n, f in m.items() if den[n] > 0} for a, m in fac.items()}

    def flows(self, node: str, days: list[str]) -> tuple[np.ndarray, np.ndarray]:
        """m3 per day taken (diversion and seepage) and drained at a node."""
        def g(c):
            s = self.daily.get(f"{node}|{c}", {})
            return np.array([s.get(d, 0.0) for d in days]) * CFS * 86_400.0
        return g("DIV-FLOW") + g("SEEP-FLOW"), g("DRAIN-FLOW")

    def ratio(self, node: str, y0: int, y1: int) -> tuple[float, float]:
        t = r = 0.0
        for c in ("DIV-FLOW", "SEEP-FLOW", "DRAIN-FLOW"):
            v = sum(x for k, x in self.monthly.get(f"{node}|{c}", {}).items() if y0 <= int(k[:4]) <= y1)
            if c == "DRAIN-FLOW":
                r += v
            else:
                t += v
        return t, r


def replay(w: float, into: np.ndarray, r: np.ndarray, s0: float, src: float = 0.0,
           cycles: int = 1) -> tuple[np.ndarray, float]:
    """The store day by day, as SoilStore steps it: salt in, the land's own, the drain's out."""
    s, out = s0, np.empty(len(r))
    for _ in range(cycles):
        for d in range(len(r)):
            c = s / max(w, r[d]) if w > 0 else 0.0
            out[d] = c
            s = max(s + (into[d] if into[d] == into[d] else 0.0) + src - r[d] * c, 0.0)
    return out, s


def taken(d: Data, c: dict, node: str):
    """A unit's days, drain salinity, flows and the salt it took each day, rebuilt from a run."""
    ser = c["drains"].get(f"dicu_drain_{node}")
    w = d.stores.get(int(node), 0.0) if node.isdigit() else 0.0
    if not ser or not w:
        return None
    days = sorted(ser)
    cc = np.array([ser[x] for x in days])
    t, r = d.flows(node, days)
    into = np.append(w * np.diff(cc) + r[:-1] * cc[:-1], 0.0)
    return days, cc, t, r, w, into


# ---- rule-outs --------------------------------------------------------------

def ruleouts(d: Data) -> dict:
    st = json.loads((HERE / "stations.json").read_text(encoding="utf-8"))["stations"]
    res = json.loads((HERE / "results.json").read_text(encoding="utf-8"))["laws"]
    islands = {i["island"]: i for i in res["soil-store"]["season"]["islands"]}
    nodes_of = {s["subarea_name"]: (s["subarea"], s["nodes"]) for s in st.values() if s["nodes"] and s["subarea_name"] in islands}
    out: dict = {"ledger": {}, "islands": {}}
    # The rebuilt ledger against the block's, and the stores' start against their end.
    for exp, c in d.soil.items():
        tin = tout = held = 0.0
        for name in c["drains"]:
            x = taken(d, c, name.split("_")[-1])
            if x:
                days, cc, t, r, w, into = x
                tin += np.nansum(into[:-1])
                tout += (r[:-1] * cc[:-1]).sum()
                held += w * cc[-1]
        start = c["land_salt_held_end"] - c["land_salt_taken"] + c["land_salt_returned"]
        out["ledger"][exp] = {"taken": [tin, c["land_salt_taken"]], "returned": [tout, c["land_salt_returned"]],
                              "held_end": [held, c["land_salt_held_end"]],
                              "held_end_over_start": c["land_salt_held_end"] / start,
                              "taken_over_returned": c["land_salt_taken"] / c["land_salt_returned"]}
    # Per island: DCD's take over drain at the unit's nodes and over the island, both eras; the store's time;
    # the run's drain on all days, judged days and at its own level; the node's salinity the take carried.
    for isl, (sub, nodes) in sorted(nodes_of.items()):
        a: dict = defaultdict(float)
        for node, f in nodes.items():
            to, ro = d.ratio(node, 1985, 2004)
            tn, rn = d.ratio(node, 2014, 2023)
            a["take_old"] += f * to
            a["drain_old"] += f * ro
            a["take_new"] += f * tn
            a["drain_new"] += f * rn
            for exp in ("false-river-barrier-2015", "false-river-barrier-2021"):
                x = taken(d, d.soil[exp], node)
                if not x:
                    continue
                days, cc, t, r, w, into = x
                lo, hi = d.judged[exp]
                jd = np.array([lo <= x < hi for x in days])
                jj = jd.copy()
                jj[-1] = False
                eq, _ = replay(w, into[jj], r[jj], w * cc[jj][0], cycles=12)
                a["drain_all_days"] += f * cc.mean() / 2
                a["drain_judged"] += f * cc[jd].mean() / 2
                a["drain_own_level"] += f * eq.mean() / 2
                a["node_conc"] += f * np.nansum(into[jj]) / max(t[jj].sum(), 1e-9) / 2
                a["holding_days"] += f * (w / max(r[jj].mean(), 1e-9)) / 2
        t_isl = sum(sh * d.ratio(n, 2014, 2023)[0] for n, sh in d.div.get(sub, {}).items())
        r_isl = sum(sh * d.ratio(n, 2014, 2023)[1] for n, sh in d.drn.get(sub, {}).items())
        out["islands"][isl] = {
            "measured": islands[isl]["observed_mean"], "soil_store_scored": islands[isl]["modelled_mean"],
            "unit_take_over_drain_1985_2004": a["take_old"] / max(a["drain_old"], 1e-9),
            "unit_take_over_drain_2014_2023": a["take_new"] / max(a["drain_new"], 1e-9),
            "island_take_over_drain_2014_2023": t_isl / r_isl if r_isl else None,
            "diversion_nodes": len(d.factors["diversion"].get(sub, {})), "drain_nodes": len(nodes),
            **{k: a[k] for k in ("drain_all_days", "drain_judged", "drain_own_level", "node_conc", "holding_days")}}
    out["channel"] = channel_eras(d)
    out["groundwater_water_m_per_yr"] = groundwater_water(d)
    return out


def groundwater_water(d: Data) -> dict:
    """DCD's groundwater per area per year, by soil: each Delta subarea's groundwater share g
    (gwrates_dsm2.csv, its last year) of its applied water and seepage, which DCD takes off
    what the island diverts and seeps (deltacd dcd.py: diversion = AW/eta - GW1 + leach water,
    seepage = S - GW2, GW = g (AW/eta + S)); so groundwater = g / (1 - g) x the island's take
    (leach water left in, a few per cent), the take its share of its nodes' in 2014-2023."""
    by: dict = defaultdict(lambda: [0.0, 0.0])
    for a, shares in d.div.items():
        if a not in d.info:
            continue
        take = sum(sh * d.ratio(n, 2014, 2023)[0] for n, sh in shares.items()) / 120 * CFS * YEAR_S  # m3/yr
        g = d.gw[a]
        soil = "lowland" if d.info[a]["uplow"].strip() == "low" else "upland"
        by[soil][0] += g / (1 - g) * take
        by[soil][1] += d.acre[a]
    return {soil: v[0] / v[1] for soil, v in by.items()}


def channel_eras(d: Data) -> dict:
    """Measured channel conductance near each island's drain nodes, MWQI's years against the runs'."""
    import pyproj

    raw = json.loads((d.data / "channel_ec.json").read_text())
    t = pyproj.Transformer.from_crs("EPSG:4326", "EPSG:26910", always_xy=True)
    pos = {s["station_number"]: t.transform(float(s["longitude"]), float(s["latitude"])) for s in raw["stations"]}
    name = {s["station_number"]: s["full_station_name"] for s in raw["stations"]}
    runs = [w for w in d.judged.values()]
    by: dict = defaultdict(lambda: {"mwqi": [], "runs": []})
    for r in raw["samples"]:
        if r["fdr_result"] in (None, "") or float(r["fdr_result"]) <= 0:
            continue
        day = r["sample_date"][:10]
        if "1987" <= day < "1995":
            by[r["station_number"]]["mwqi"].append(float(r["fdr_result"]))
        if any(lo <= day < hi for lo, hi in runs):
            by[r["station_number"]]["runs"].append(float(r["fdr_result"]))
    both = [s for s in pos if len(by[s]["mwqi"]) >= 20 and len(by[s]["runs"]) >= 10]
    grid = node_positions(d)
    st = json.loads((HERE / "stations.json").read_text(encoding="utf-8"))["stations"]
    out = {}
    for s in st.values():
        if not s["nodes"] or s["subarea_name"] in out:
            continue
        nodes = {n: f for n, f in s["nodes"].items() if n in grid}
        if not nodes:
            continue
        x = sum(f * grid[n][0] for n, f in nodes.items()) / sum(nodes.values())
        y = sum(f * grid[n][1] for n, f in nodes.items()) / sum(nodes.values())
        k = min(both, key=lambda q: (pos[q][0] - x) ** 2 + (pos[q][1] - y) ** 2)
        out[s["subarea_name"]] = {"station": name[k], "km": round(((pos[k][0] - x) ** 2 + (pos[k][1] - y) ** 2) ** 0.5 / 1000, 1),
                                  "median_1987_1994": float(np.median(by[k]["mwqi"])),
                                  "median_judged_days": float(np.median(by[k]["runs"]))}
    return out


def node_positions(d: Data) -> dict:
    """DSM2's node positions (UTM 10), from the grid shapefile beside the inputs (DWR's 2026-04-16 grid)."""
    p = d.data / "nodes.json"
    if p.exists():
        return json.loads(p.read_text())
    import shapefile  # pyshp

    url = ("https://data.cnra.ca.gov/dataset/ee79557d-1280-488b-9408-80e634119423/resource/"
           "fdcd15c6-693b-4feb-92e3-e4c481ae87f3/download/dsm2_grid_2026-04-16_historical_shapefiles.zip")
    with urllib.request.urlopen(url, timeout=120) as r, zipfile.ZipFile(io.BytesIO(r.read())) as z:
        base = next(n for n in z.namelist() if n.endswith("_nodes.shp"))[:-4]
        rd = shapefile.Reader(shp=io.BytesIO(z.read(base + ".shp")), dbf=io.BytesIO(z.read(base + ".dbf")))
        pos = {str(s.record["id"]): s.shape.points[0] for s in rd.iterShapeRecords()}
    p.write_text(json.dumps(pos))
    return pos


# ---- replays ------------------------------------------------------------------

def source_per_area(names: list[str], soil: str) -> float:
    """The farmed islands' own salt, uS/cm x m3 per m2 per day, as land.toml gives it (name@ec overrides a conductance)."""
    from fdmr_plugins.transport.land import source_rates

    rates = source_rates(REGION)["farmed-island"]
    doc = tomllib.loads((REGION / "land.toml").read_text(encoding="utf-8"))
    t = next(x for x in doc["land_type"] if x["type"] == "farmed-island")
    total = 0.0
    for nm in names:
        base, _, ec = nm.partition("@")
        if ec:
            water = t["salt_source"][base]["water"][soil]["value"]
            total += water * float(ec) / 365.25
        else:
            total += rates[base][soil] * YEAR_S / 365.25
    return total


def variant(d: Data, label: str, units: str, names: list[str], out_root: Path) -> None:
    """One replay of every soil-store run, written as transport_<label>.json for drains_128's scorer."""
    for exp, c in d.soil.items():
        lo, hi = d.judged[exp]
        drains: dict = {}
        if units == "island":
            mix: dict = {}
            nodec = node_concs(d, c)
            for a in d.drn:
                if a not in d.div:
                    continue
                days, t, s_in, r = island_forcing(d, a, nodec)
                k0 = max(0, len(days) - 365)
                soil = "lowland" if d.info[a]["uplow"].strip() == "low" else "upland"
                w = d.acre[a] * (0.22 * 1.219 if soil == "lowland" else 0.16 * 1.524)  # land.toml's depths
                src = d.acre[a] * source_per_area(names, soil)
                _, s0 = replay(w, s_in[k0:], r[k0:], w * 500.0, src, cycles=10)
                cc, _ = replay(w, s_in[k0:], r[k0:], s0, src)
                for n, sh in d.drn[a].items():
                    mix.setdefault(n, (days[k0:], np.zeros(len(days) - k0)))[1][:] += sh * cc
            for n, (days, m) in mix.items():
                drains[f"dicu_drain_{n}"] = {x: round(float(v), 1) for x, v in zip(days, m) if lo <= x < hi}
        for name, ser in c["drains"].items():
            if name in drains:
                continue
            node = name.split("_")[-1]
            x = taken(d, c, node)
            if x:
                days, cc, t, r, w, into = x
                by = d.units.get(node, {})
                src = sum(m2 * source_per_area(names, soil) for typ, soils in by.items() if typ == "farmed-island"
                          for soil, m2 in soils.items())
                k0 = max(0, len(days) - 365)
                _, s0 = replay(w, into[k0:], r[k0:], w * cc[k0], src, cycles=10)
                cc, _ = replay(w, into[k0:], r[k0:], s0, src)
                days = days[k0:]
            else:
                days = sorted(ser)
                cc = np.array([ser[x] for x in days])
            drains[name] = {x: round(float(v), 1) for x, v in zip(days, cc) if lo <= x < hi}
        p = out_root / exp / "as-built"
        p.mkdir(parents=True, exist_ok=True)
        (p / f"transport_{label}.json").write_text(json.dumps({"check": {"drains": drains}}))


def node_concs(d: Data, c: dict) -> dict:
    """The node salinity each store took in, day by day (a week's salt over a week's take)."""
    out = {}
    for name in c["drains"]:
        x = taken(d, c, name.split("_")[-1])
        if not x:
            continue
        days, cc, t, r, w, into = x
        k = np.ones(7)
        num, den = np.convolve(into, k, "same"), np.convolve(t, k, "same")
        out[name.split("_")[-1]] = (days, np.clip(np.where(den > 1e3, num / np.maximum(den, 1e-9), np.nan), 0, None))
    return out


def island_forcing(d: Data, a: int, nodec: dict):
    """A DeltaCD subarea's take (at its diversion nodes' salinity) and drain, its share of each node's."""
    days = nodec[next(iter(nodec))][0]
    t, s, r = np.zeros(len(days)), np.zeros(len(days)), np.zeros(len(days))
    own = [nodec[n][1] for n in d.drn.get(a, {}) if n in nodec]
    with np.errstate(all="ignore"):
        fallback = np.nanmean(np.vstack(own), axis=0) if own else np.full(len(days), np.nan)
    for n, sh in d.div.get(a, {}).items():
        tn, _ = d.flows(n, days)
        cn = nodec[n][1] if n in nodec else fallback
        cn = np.where(np.isnan(cn), fallback, cn)
        t += sh * tn
        s += sh * tn * np.nan_to_num(cn)
    for n, sh in d.drn.get(a, {}).items():
        r += sh * d.flows(n, days)[1]
    return days, t, s, r


def main() -> None:
    cmd, data = sys.argv[1], Path(sys.argv[2])
    if cmd == "fetch":
        fetch(data)
        return
    d = Data(data, Path(sys.argv[3]))
    if cmd == "ruleouts":
        res = ruleouts(d)
        (HERE / "ruleouts_191.json").write_bytes((json.dumps(res, indent=1, default=float) + "\n").encode("utf-8"))
        for k, v in res["islands"].items():
            print(k, {x: round(y, 2) if isinstance(y, float) else y for x, y in v.items()})
        return
    import drains_128

    out_root = data / "variants"
    scores = {}
    for spec in sys.argv[4:]:
        label, units, srcs = spec.split(":")
        names = [] if srcs == "none" else srcs.split("+")
        variant(d, label, units, names, out_root / label)
        drains_128.LAWS = (label,)
        scores[label] = drains_128.score(out_root / label)["laws"][label]
        a, s = scores[label]["same_days"]["all"], scores[label]["season"]["all"]
        print(f"{label}: same days r {a['correlation']:.2f} KGE {a['kge']:.2f} mean {a['modelled_mean']:.0f}; "
              f"season r {s['correlation']:.2f} KGE {s['kge']:.2f} mean {s['modelled_mean']:.0f}")
    p = HERE / "offline_191.json"
    old = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    old.update(scores)
    p.write_bytes((json.dumps(old, indent=1, default=float) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
