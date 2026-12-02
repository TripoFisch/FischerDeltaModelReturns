"""Hindcasts of past levee breaches (#158): a breach that happened, run on
DWR's historical study as the experiments run it (fdmr_runner.experiment),
with the breach made as the what-ifs make it (fdmr_plugins.dsm2.breach, the
island from islands.toml), scored against what was measured and what DWR
reported (regions/<region>/hindcasts.toml).

Each scenario is DWR's historical study over the hindcast's dates, from
DWR's input set that reaches them (`input_set`): the region's (dsm2.toml
`inputs`), or for a run that starts before that set's `inputs_from`, DWR's
older set (`older_inputs`, the 2023.01 historical update); an error if that
set is not installed. The boundary file (BNDRYINPUT), the null zone's
(NULLZONEINPUT) and the events file (EVENTSINPUT), where the study has them,
are the run's own, written by `study.build` as the live cycle writes them: a
series is DWR's own for the same days (`reference_year`, the hindcast's own
year) where its file has them, otherwise from the hindcast's `boundary`
records, otherwise DWR's for the same days of `stand_in_year`, otherwise
nought (`inputs`). A scenario without DWR's flood (`dwr_flood` false) has
DWR's flows into, out of and pumped from the island set to nought, whichever
of DWR's files holds them (`flood_settings`); the scenario with it stops with
an error if DWR's set does not hold them for its days. One with a
coefficient (`coef`) gets the island and its breach, opened at `breach_at`
and shut at `closed_at`. HYDRO, or our own solver (`flows = "ours"`), then
QUAL for salinity (not on our solver's shorter window).

What is scored (`score`):

- **The island:** its volume a day, two and three days after the breach
  (thousand acre-feet, from its level and its area against level), against
  what DWR reported; its daily mean inflow over the first week, against
  DWR's own DSM2 run of 2005; the tide inside it once full (the mean daily
  range from a week after the breach to its closing), against about a foot.
- **The tides' drop:** at each stage station, the breach run's level less
  the no-breach run's, as a tidal mean (Godin's filter, hourly), its lowest
  from the breach to three days after; measured, the same of the gauge's
  level less the no-breach run's, less that difference's mean over the week
  before the breach (the gauges' datums are their own). And the lowest
  hourly difference on the breach's day, with its time.
- **Salinity:** each EC station's hourly model against measured over the
  judged days: mean difference and mean absolute difference.
- **The calibration:** each breach scenario's errors, each divided by its
  scale (`SCALES`) and averaged; the lowest is the best coefficient.

    python -m fdmr_runner.hindcast REGION WORK OUT [--only NAME] [--scenario NAME] [--rescore] [--keep]

WORK holds each scenario's run folder and its series (series.json); a
scenario with a series.json is not run again unless --rerun. OUT gets
<name>.json and <name>.md. Runs take the experiments' lock and give way to
the cycles on the CPU, as the experiments do.
"""

from __future__ import annotations

import argparse
import csv
import dataclasses
import json
import os
import shutil
import sys
import time
import tomllib
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from fdmr_plugins.dsm2 import dss, study
from fdmr_plugins.dsm2.network import ACRE, CFS, FT

DAY = 86_400
HOUR = 3600
STEP = 900  # s: the series kept, every 15 minutes
REPLACE = ["BNDRYINPUT", "NULLZONEINPUT", "EVENTSINPUT"]  # the run's own files (DWR's names)
TAF = 1000 * ACRE * FT  # m3 in a thousand acre-feet
# Each error's scale in the calibration's score (FDMR's choice): about the spread of what was reported.
SCALES = {"volume_taf": 25.0, "inflow_cfs": 10_000.0, "tide_inside_m": 0.15, "stage_drop_m": 0.15}


def load(region_dir: Path) -> list[dict]:
    p = Path(region_dir) / "hindcasts.toml"
    return tomllib.load(open(p, "rb")).get("hindcast", []) if p.exists() else []


def midnight(date: str) -> int:
    """UTC time of a date's midnight, Pacific Standard Time (DSM2's clock)."""
    return int(datetime.fromisoformat(date).replace(tzinfo=timezone.utc).timestamp()) + dss.PST


def stamp(t: str) -> int:
    return int(datetime.fromisoformat(t.replace("Z", "+00:00")).timestamp())


def pst(t: int) -> str:
    return datetime.fromtimestamp(t - dss.PST, timezone.utc).strftime("%Y-%m-%dT%H:%M")


# --- Inputs -------------------------------------------------------------------------------------------

def boundary(path: Path) -> dict[str, dict[str, float]]:
    """{path (A to E): {date: daily value}} from a boundary.csv."""
    out: dict[str, dict[str, float]] = defaultdict(dict)
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out[study.ae(r["path"])][r["date"]] = float(r["value"])
    return out


def daily_on_grid(days: dict[str, float], t0: int, step: int, n: int) -> list[float]:
    """A daily record on a regular grid: the value stamped t is the mean of
    the PST day holding the step ending at t; a day missing holds the last
    day before it (the first day after, before the record starts)."""
    have = sorted(days)
    if not have:
        raise ValueError("an empty record")
    out = []
    for i in range(n):
        d = datetime.fromtimestamp(t0 + i * step - step - dss.PST, timezone.utc).strftime("%Y-%m-%d")
        if d in days:
            out.append(days[d])
            continue
        before = [x for x in have if x < d]
        out.append(days[before[-1]] if before else days[have[0]])
    return out


def inputs(refs: list[study.SeriesRef], env: dict[str, str], records: dict[str, dict[str, float]], start: int, end: int,
           read_year, zero: set[str], need: set[str] = frozenset()) -> tuple[list[study.LiveSeries], list[dict]]:
    """The run's own series for the replaced files' references: DWR's own
    for the run's days where its file has them (`read_year(src, path, t0, n,
    step, own=True)`; left to `study.build`), else the hindcast's records,
    else DWR's for the same days of the stand-in year (`own=False`, None
    where it has none), else nought; and how each was made. `zero`: paths
    set to nought. `need`: paths that must be DWR's own; an error if not."""
    from fdmr_plugins.dsm2 import inp

    t0, t1 = start - DAY, end + DAY
    live, how = [], []
    for ref in refs:
        key = study.ae(ref.run_path)
        if dss.is_irregular(ref.run_path):
            continue  # settings: DWR's own, from its file
        step = dss.interval(ref.run_path)
        n = (t1 - t0) // step + 1
        units = "CFS" if "FLOW" in dss.parts(ref.run_path)[2].upper() else "UMHOS/CM"
        if key in zero:
            live.append(study.LiveSeries(key, units, t0, [0.0] * n))
            how.append({"path": key, "from": "nought"})
            continue
        src = inp.expand(f"${{{ref.setting}}}", env)
        if read_year(src, ref.dwr_path, t0, n, step, own=True) is not None:
            continue  # DWR's own for the run's days
        if key in need:
            raise ValueError(f"DWR's {key} has no values for {pst(t0)[:10]} to {pst(t1)[:10]} in {src}")
        if key in records:
            live.append(study.LiveSeries(key, "CFS", t0, daily_on_grid(records[key], t0, step, n)))
            how.append({"path": key, "from": "boundary records"})
        else:
            got = read_year(src, ref.dwr_path, t0, n, step, own=False)
            if got is not None:
                live.append(study.LiveSeries(key, got[1] or units, t0, got[0]))
                how.append({"path": key, "from": "stand-in year"})
            else:
                live.append(study.LiveSeries(key, units, t0, [0.0] * n))
                how.append({"path": key, "from": "nought: no record"})
    return live, how


def year_reader(d: dss.Dss, own: int, stand_in: int):
    """read_year for `inputs`: n values from DWR's file for the same days of
    the run's own year or of the stand-in year; None if any is missing."""
    years = {True: study.ReferenceYear(d, own), False: study.ReferenceYear(d, stand_in)}

    def read(src: str, path: str, t0: int, n: int, step: int, own: bool):
        y = years[own]
        s = y.regular(src, path, step)
        vals = y.same_days(s, t0, n)
        # Nearly whole: the step ending at the year's first midnight is the year before's (study.ReferenceYear),
        # and DSM2 fills a lone gap (FILLIN last).
        if sum(v is None for v in vals) > max(2, n // 100):
            return None
        return [v if v is not None else next((w for w in vals if w is not None), 0.0) for v in vals], s.units

    return read


def input_set(cfg: dict, start: int, root: Path) -> dict[str, str]:
    """DWR's input set (`inputs`, `study`, under root/inputs) for a run from
    `start`: the region's, or DWR's older set (`older_inputs`) for a run whose
    first day is before the region's `inputs_from`. An error if that set is
    not installed: the run would stop in HYDRO's first hour."""
    from .experiment import find_study

    if not cfg.get("inputs_from") or start - DAY >= midnight(cfg["inputs_from"]):
        return {"inputs": cfg["inputs"], "study": cfg["study"]}
    older = cfg.get("older_inputs")
    before = f"the run starts {pst(start)[:10]}, before DWR's input set {cfg['inputs']} reaches ({cfg['inputs_from']})"
    if not older:
        raise ValueError(f"{before}, and dsm2.toml names no older_inputs")
    folder = root / "inputs" / older["inputs"]
    if not (find_study(folder, older["study"]) / "config.inp").exists():
        raise FileNotFoundError(f"{before}: it needs DWR's older set {older['inputs']} (its {older['study']}/config.inp) "
                                f"in {folder}, which is not there. Install it as for the historical experiments "
                                f"(experiments_history.toml) and run again.")
    return {"inputs": older["inputs"], "study": older["study"]}


def settings_of(cfg: dict, h: dict, start: int) -> study.RunSettings:
    """DWR's study for a hindcast's run from `start`, as the experiments set
    it (experiment.settings_for), from the input set that reaches it, with the
    run's own boundary, null-zone and events files where the study has them."""
    from fdmr_plugins.dsm2 import inp

    from . import experiment

    s = experiment.settings_for(cfg, input_set(cfg, start, experiment.DSM2_ROOT))
    have = inp.envvars((s.study / "config.inp").read_text(encoding="utf-8", errors="replace"))
    return dataclasses.replace(s, replace=[n for n in REPLACE if n in have], reference_year=int(h["reference_year"]),
                               version="FDMR-HINDCAST", version_settings=[n for n in cfg["version_settings"] if n in have])


def setting_of(token: str, env: dict[str, str]) -> str | None:
    """The setting a FILE column names, following settings that are only
    another name for one (DWR's QUALBNDINP is just ${BNDRYINPUT})."""
    from fdmr_plugins.dsm2 import inp

    name, seen = None, set()
    while (m := inp.VAR.fullmatch(token.strip())) and m.group(1) not in seen:
        name = m.group(1)
        seen.add(name)
        token = env.get(name, "")
    return name


def flood_settings(mains: list[str], run_dir: Path, env: dict[str, str], paths: set[str]) -> dict[str, str]:
    """For each of `paths` (A to E parts) the study's main files read, the
    setting naming the file it is read from (EVENTSINPUT in DWR's 2026 set)."""
    from fdmr_plugins.dsm2 import inp

    out = {}
    included = [f for main in mains for f in inp.included(run_dir / main, env)]
    for f in dict.fromkeys(included):
        for token, path in inp.series(f.read_text(encoding="utf-8", errors="replace")):
            key = study.ae(inp.expand(path, env))
            if key in paths and (name := setting_of(token, env)):
                out[key] = name
    return out


# --- Running a scenario ----------------------------------------------------------------------------

def breach_of(region_dir: Path, h: dict, sc: dict) -> dict:
    """The scenario's breach as fdmr_plugins.dsm2.breach.Breach's fields, from islands.toml."""
    from .whatif import scenario_of

    edit = {"change": "levee-breach", "island": h["island"], "at": h["breach_at"]}
    _, (b,), _ = scenario_of(region_dir, [edit])
    b = {**b, "coef": float(sc["coef"]), "closes": stamp(h["closed_at"])}
    if sc.get("start_width_m") is not None:
        b.update(start_width_m=float(sc["start_width_m"]), widen_min=int(sc["widen_min"]))
    return b


def run_scenario(region_dir: Path, cfg: dict, h: dict, sc: dict, run_dir: Path, lock: str | None, phases: dict) -> dict:
    """Run one scenario; returns its series (`read_series`) and how its inputs were made."""
    from fdmr_plugins.dsm2 import breach, inp, ours

    from .delta import DSM2_ROOT
    from .experiment import held

    clock = [time.time()]

    def lap(name: str) -> None:
        now = time.time()
        phases[name] = round(phases.get(name, 0.0) + now - clock[0], 1)
        clock[0] = now

    start, end = midnight(sc.get("run_from", h["run_from"])), midnight(h["run_to"]) + DAY
    s = settings_of(cfg, h, start)
    if run_dir.exists():
        shutil.rmtree(run_dir)
    rc = study.rewrite_config(s, run_dir, start, end)
    # DWR's own flood: its flows into, out of and pumped from the island, whichever file holds them.
    flood = {study.ae(p) for p in h["dwr_flood"]}
    where = flood_settings(s.mains, run_dir, rc.env_dwr, flood)
    if more := [n for n in dict.fromkeys(where.values()) if n not in s.replace]:
        s = dataclasses.replace(s, replace=[*s.replace, *more])
        shutil.rmtree(run_dir)
        rc = study.rewrite_config(s, run_dir, start, end)
    if sc.get("dwr_flood") and (lacking := flood - set(where)):
        raise ValueError(f"DWR's input set at {s.study} does not read DWR's flood ({', '.join(sorted(lacking))})")
    d = dss.Dss(s.tool)
    refs = study.series_refs(s, run_dir, rc)
    keep = bool(sc.get("dwr_flood"))
    live, how = inputs(refs, rc.env_dwr, boundary(region_dir / h["boundary"]), start, end,
                       year_reader(d, int(h["reference_year"]), int(h["stand_in_year"])),
                       zero=set() if keep else set(where), need=set(where) if keep else set())
    shutil.rmtree(run_dir)
    summary = study.build(s, run_dir, start, end, live)
    lap("build")
    # QUAL's temp folder: short, and not /tmp, which is memory on the runner (as the experiments set it).
    tmp = DSM2_ROOT.parent / "qt"
    tmp.mkdir(exist_ok=True)
    config = run_dir / "config.inp"
    config.write_text(inp.set_envvars(config.read_text(encoding="utf-8"), {"TEMPDIR": str(tmp)}), encoding="utf-8")
    island = None
    if sc.get("coef") is not None:
        b = breach_of(region_dir, h, sc)
        island = b
        made = breach.Breach(**{k: tuple(v) if isinstance(v, list) else v for k, v in b.items() if k in breach.Breach.__dataclass_fields__})
        how.append({"breach": breach.add(run_dir, s.mains, [made])})
    with held(lock):
        lap("lock_wait")
        if sc.get("flows") == "ours":
            ours.run(s, run_dir)
            lap("ours")
        else:
            study.run_hydro(s, run_dir)
            lap("hydro")
            study.run_qual(s, run_dir, "qual_ec.inp")
            lap("qual")
    series = read_series(cfg, h, run_dir, start, end, island, qual=sc.get("flows") != "ours")
    lap("read_output")
    return {"series": series, "inputs": how, "live": summary["live"], "start": start, "study": str(s.study)}


def tidefile_stage(path: Path, channel: int, dist: float) -> tuple[int, int, np.ndarray] | None:
    """The water surface (m NAVD88) at a distance (ft) along a channel, from
    a tidefile's "inst water surface" at HYDRO's computational points, drawn
    linearly between the two either side; (first time, step, values)."""
    import h5py

    from fdmr_plugins.dsm2.fields import interval_s
    from fdmr_plugins.dsm2.output import tidefile_start

    with h5py.File(path, "r") as f:
        geo = f["hydro/geometry"]
        nums = list(geo["channel_number"][:])
        if channel not in nums:
            return None
        k = nums.index(channel)
        pts = sorted((float(r["distance"]), int(r["comp_index"]) - 1) for r in geo["hydro_comp_point"][:] if int(r["channel"]) == k + 1)
        x = [p[0] for p in pts]
        j = min(max(int(np.searchsorted(x, dist, side="right")) - 1, 0), len(x) - 2)
        w = min(max((dist - x[j]) / (x[j + 1] - x[j]), 0.0), 1.0)
        ds = f["hydro/data/inst water surface"]
        z = (1 - w) * ds[:, pts[j][1]].astype(float) + w * ds[:, pts[j + 1][1]].astype(float)
        return tidefile_start(ds.attrs["start_time"][0]), interval_s(ds.attrs["interval"][0]), z * FT


def tidefile_pool_level(path: Path, name: str) -> tuple[int, int, np.ndarray] | None:
    """A reservoir's level (m NAVD88) from a tidefile's "reservoir height"."""
    import h5py

    from fdmr_plugins.dsm2.fields import interval_s
    from fdmr_plugins.dsm2.output import tidefile_start

    with h5py.File(path, "r") as f:
        names = [(x.decode() if isinstance(x, bytes) else str(x)).strip().lower() for x in f["hydro/geometry/reservoir_names"][:]]
        if name.lower() not in names:
            return None
        ds = f["hydro/data/reservoir height"]
        z = ds[:, names.index(name.lower())].astype(float)
        return tidefile_start(ds.attrs["start_time"][0]), interval_s(ds.attrs["interval"][0]), z * FT


def _on(series: tuple[int, int, np.ndarray] | None, first: int, n: int) -> list[float | None]:
    if series is None:
        return []
    t0, step, v = series
    out = []
    for i in range(n):
        j = (first + i * STEP - t0) / step
        if j < 0 or j > len(v) - 1:
            out.append(None)
            continue
        a = int(j)
        f = j - a
        out.append(round(float(v[a] * (1 - f) + v[min(a + 1, len(v) - 1)] * f), 4))
    return out


def read_series(cfg: dict, h: dict, run_dir: Path, start: int, end: int, island: dict | None, qual: bool = True) -> dict:
    """Every 15 minutes from the judged days' start to the run's end: each
    station's stage (m) and EC (uS/cm), and the island's level (m)."""
    from fdmr_plugins.dsm2 import output

    from .experiment import DSM2_ROOT

    first = max(midnight(h["judge_from"]), start + DAY + STEP)
    n = (end - first) // STEP
    tf = output.tidefile(run_dir)
    out: dict = {"first": first, "step": STEP, "stage": {}, "ec": {}}
    for st in h["station"]:
        if st.get("stage"):
            out["stage"][st["name"]] = _on(tidefile_stage(tf, int(st["stage"]["channel"]), float(st["stage"]["dist"])), first, n)
        if st.get("ec") and qual:
            try:
                out["ec"][st["name"]] = [None if v is None else round(v, 1) for v in
                                         output.station_series(run_dir, str(DSM2_ROOT / "bin" / "dsstool"), cfg["output_a"], "ec",
                                                               st.get("output", st["name"]), first, n)]
            except Exception as e:  # noqa: BLE001  a station the study does not write out
                print(f"  {st['name']} (ec): not read ({e})", file=sys.stderr)
    if island:
        out["island"] = _on(tidefile_pool_level(tf, island["name"]), first, n)
        out["island_table"] = {"levels": island["levels"], "areas": island["areas"]}
    return out


# --- Scoring -----------------------------------------------------------------------------------------

def volume(level: float, levels: list[float], areas: list[float]) -> float:
    """m3 below a level, from an area against level (a flat floor of the first area, then linear)."""
    if level <= levels[0]:
        return 0.0
    v, z0, a0 = 0.0, levels[0], areas[0]
    for z1, a1 in zip(levels[1:], areas[1:]):
        if level <= z1:
            a = a0 + (a1 - a0) * (level - z0) / (z1 - z0)
            return v + (a0 + a) / 2 * (level - z0)
        v += (a0 + a1) / 2 * (z1 - z0)
        z0, a0 = z1, a1
    return v + a0 * (level - z0)


def hourly(values: list[float | None], first: int, step: int = STEP) -> tuple[int, np.ndarray]:
    """Hourly values (the value at each whole hour) from a 15-minute series."""
    x = np.array([np.nan if v is None else v for v in values], dtype=float)
    off = (-(first % HOUR)) % HOUR // step
    return first + off * step, x[off::HOUR // step]


def tidal(x: np.ndarray) -> np.ndarray:
    from fdmr_plugins.fvcom.correct import tidal_mean

    return tidal_mean(x, 1.0, edges="missing")


def island_scores(s: dict, at: int, closes: int) -> dict:
    lv = s.get("island") or []
    if not lv:
        return {}
    first, levels, areas = s["first"], s["island_table"]["levels"], s["island_table"]["areas"]
    vol = [None if z is None else volume(z, levels, areas) for z in lv]

    def at_time(t: int):
        i = (t - first) // STEP
        return vol[i] if 0 <= i < len(vol) else None

    v0 = at_time(at) or 0.0
    out = {f"volume_taf_{k}d": round((at_time(at + k * DAY) - v0) / TAF, 1) for k in (1, 2, 3, 4) if at_time(at + k * DAY) is not None}
    # Daily mean inflow (cfs): each PST day's change in volume, the breach's day from the breach.
    days = []
    d0 = midnight(pst(at)[:10])
    for k in range(7):
        a, b = max(d0 + k * DAY, at), d0 + (k + 1) * DAY
        va, vb = at_time(a), at_time(b)
        if va is not None and vb is not None:
            days.append(round((vb - va) / (b - a) / CFS))
    out["daily_inflow_cfs"] = days
    # The tide inside once full: each day's range, from a week after the breach to its closing.
    ranges = []
    for t in range(at + 7 * DAY, closes - DAY + 1, DAY):
        i, j = (t - first) // STEP, (t + DAY - first) // STEP
        w = [z for z in lv[max(i, 0):max(j, 0)] if z is not None]
        if len(w) > 80:
            ranges.append(max(w) - min(w))
    if ranges:
        out["tide_inside_m"] = round(float(np.mean(ranges)), 3)
    return out


def stage_drops(s: dict, nob: dict, obs: dict[str, list[tuple[int, float]]], at: int) -> dict:
    """Each stage station's drop as the island filled, modelled (this run less
    the no-breach run) and measured (the gauge less the no-breach run, less
    that difference's mean over the week before the breach)."""
    out = {}
    for name, z in s.get("stage", {}).items():
        zb = nob.get("stage", {}).get(name)
        if not z or not zb:
            continue
        t0, a = hourly(z, s["first"])
        _, b = hourly(zb, nob["first"])
        m = min(len(a), len(b))
        diff = a[:m] - b[:m]
        times = t0 + HOUR * np.arange(m)
        win = (times >= at) & (times <= at + 3 * DAY)
        day1 = (times >= at) & (times <= at + DAY)
        row = {}
        td = tidal(diff)
        if np.isfinite(td[win]).any():
            row["model_tidal_drop_m"] = round(float(np.nanmin(td[win])), 3)
        if np.isfinite(diff[day1]).any():
            k = int(np.nanargmin(np.where(day1, diff, np.nan)))
            row["model_hourly_drop_m"], row["model_hourly_drop_at_pst"] = round(float(diff[k]), 3), pst(int(times[k]))
        meas = dict(obs.get(name, []))
        g = np.array([meas.get(int(t), np.nan) for t in times])
        od = g - b[:m]
        before = (times >= at - 7 * DAY) & (times < at)
        if np.isfinite(od[before]).sum() > 100:
            od = od - np.nanmean(od[before])
            tod = tidal(od)
            if np.isfinite(tod[win]).any():
                row["measured_tidal_drop_m"] = round(float(np.nanmin(tod[win])), 3)
            if np.isfinite(od[day1]).any():
                k = int(np.nanargmin(np.where(day1, od, np.nan)))
                row["measured_hourly_drop_m"], row["measured_hourly_drop_at_pst"] = round(float(od[k]), 3), pst(int(times[k]))
        out[name] = row
    return out


def ec_scores(s: dict, obs: dict[str, list[tuple[int, float]]], lo: int, hi: int) -> dict:
    out = {}
    for name, x in s.get("ec", {}).items():
        t0, a = hourly(x, s["first"])
        meas = dict(obs.get(name, []))
        times = t0 + HOUR * np.arange(len(a))
        g = np.array([meas.get(int(t), np.nan) for t in times])
        ok = np.isfinite(a) & np.isfinite(g) & (times >= lo) & (times < hi)
        if ok.sum() < 24:
            continue
        out[name] = {"hours": int(ok.sum()), "measured_mean": round(float(g[ok].mean()), 1), "model_mean": round(float(a[ok].mean()), 1),
                     "mean_difference": round(float((a[ok] - g[ok]).mean()), 1),
                     "mean_abs_difference": round(float(np.abs(a[ok] - g[ok]).mean()), 1)}
    return out


def observed(path: Path) -> dict[tuple[str, str], list[tuple[int, float]]]:
    """{(station, quantity): [(UTC s, value)]} from an observed.csv (times PST); stage in m."""
    out: dict[tuple[str, str], list[tuple[int, float]]] = defaultdict(list)
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            t = int(datetime.fromisoformat(r["time"]).replace(tzinfo=timezone.utc).timestamp()) + dss.PST
            v = float(r["value"]) * (FT if r["unit"] == "ft" else 1.0)
            out[(r["station"], r["quantity"])].append((t, v))
    return out


def misfit(row: dict, rep: dict) -> dict:
    """A breach scenario's errors against what was reported, each over its scale, and their mean."""
    e = {}
    isl = row.get("island", {})
    k = int(rep.get("volume_days", 3))
    if f"volume_taf_{k}d" in isl:
        lo, hi = rep["volume_taf"]
        v = isl[f"volume_taf_{k}d"]
        e["volume_taf"] = (0.0 if lo <= v <= hi else min(abs(v - lo), abs(v - hi))) / SCALES["volume_taf"]
    got, want = isl.get("daily_inflow_cfs", []), rep.get("dsm2_daily_inflow_cfs", [])
    m = min(len(got), len(want), 5)
    if m:
        e["inflow_cfs"] = float(np.sqrt(np.mean([(got[i] - want[i]) ** 2 for i in range(m)]))) / SCALES["inflow_cfs"]
    if "tide_inside_m" in isl:
        e["tide_inside_m"] = abs(isl["tide_inside_m"] - rep["tide_inside_m"]) / SCALES["tide_inside_m"]
    drops = [abs(r["model_tidal_drop_m"] - r["measured_tidal_drop_m"]) for r in row.get("stage_drop", {}).values()
             if "model_tidal_drop_m" in r and "measured_tidal_drop_m" in r]
    if drops:
        e["stage_drop_m"] = float(np.mean(drops)) / SCALES["stage_drop_m"]
    e = {k: round(v, 3) for k, v in e.items()}
    return {"terms": e, "score": round(float(np.mean(list(e.values()))), 3) if e else None}


def score(h: dict, series: dict[str, dict], obs: dict) -> dict:
    at, closes = stamp(h["breach_at"]), stamp(h["closed_at"])
    lo, hi = midnight(h["judge_from"]), midnight(h["judge_to"])
    stage_obs = {st: v for (st, q), v in obs.items() if q == "stage"}
    ec_obs = {st: v for (st, q), v in obs.items() if q == "ec"}
    nob = series.get("no-breach", {})
    rows = []
    for sc in h["scenario"]:
        s = series.get(sc["name"])
        if s is None:
            continue
        row = {"name": sc["name"], "label": sc["label"], "coef": sc.get("coef"), "flows": sc.get("flows", "hydro"),
               "island": island_scores(s, at, closes), "ec": ec_scores(s, ec_obs, lo, hi)}
        if nob and sc["name"] != "no-breach":
            row["stage_drop"] = stage_drops(s, nob, stage_obs, at)
        if sc.get("coef") is not None:
            row["misfit"] = misfit(row, h.get("reported", {}))
        rows.append(row)
    ranked = [r for r in rows if r.get("misfit", {}).get("score") is not None and r["flows"] == "hydro"]
    best = min(ranked, key=lambda r: r["misfit"]["score"]) if ranked else None
    return {"name": h["name"], "title": h["title"], "what": h["what"], "refs": h.get("refs", []),
            "breach_at": h["breach_at"], "closed_at": h["closed_at"], "reported": h.get("reported", {}),
            "scenarios": rows, "best": best and {"name": best["name"], "coef": best["coef"], "score": best["misfit"]["score"]}}


def markdown(r: dict) -> str:
    lines = [f"# {r['title']}", "", r["what"], "", f"Breach {r['breach_at']}, shut {r['closed_at']}.", ""]
    rep = r["reported"]
    lines += ["| Scenario | Volume 1/2/3 days (TAF) | Inflow, first days (cfs) | Tide inside (m) | Drop RRI/ANH/BAC, model vs measured (m) | Misfit |",
              "|---|---|---|---|---|---|"]
    for s in r["scenarios"]:
        isl = s.get("island", {})
        vols = "/".join(str(isl.get(f"volume_taf_{k}d", "-")) for k in (1, 2, 3))
        inflow = ", ".join(str(x) for x in isl.get("daily_inflow_cfs", [])[:5])
        drops = "; ".join(f"{k} {v.get('model_tidal_drop_m', '-')} vs {v.get('measured_tidal_drop_m', '-')}"
                          for k, v in s.get("stage_drop", {}).items())
        lines.append(f"| {s['label']} | {vols} | {inflow} | {isl.get('tide_inside_m', '-')} | {drops} | "
                     f"{s.get('misfit', {}).get('score', '-')} |")
    lines += ["", f"Reported: {rep.get('volume_taf')} TAF in {rep.get('volume_days')} days; DSM2's inflow "
              f"{rep.get('dsm2_daily_inflow_cfs')}; about {rep.get('tide_inside_m')} m of tide inside; drops {rep.get('stage_drop_m')}.", ""]
    if r.get("best"):
        lines.append(f"Best coefficient on HYDRO: {r['best']['coef']} ({r['best']['name']}, misfit {r['best']['score']}).")
    lines += ["", "| Scenario | EC: station mean difference / mean absolute difference (uS/cm) |", "|---|---|"]
    for s in r["scenarios"]:
        lines.append(f"| {s['label']} | " + "; ".join(f"{k} {v['mean_difference']}/{v['mean_abs_difference']}" for k, v in s.get("ec", {}).items()) + " |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    from . import lock as runner_lock
    from .delta import load as load_dsm2
    from .publish import model_version

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region")
    ap.add_argument("work")
    ap.add_argument("out")
    ap.add_argument("--only", help="one hindcast by name")
    ap.add_argument("--scenario", action="append", help="run only these scenarios; the others' series in WORK are scored as they are")
    ap.add_argument("--rerun", action="store_true", help="run scenarios again even if their series exist")
    ap.add_argument("--rescore", action="store_true", help="only score the series already in WORK")
    ap.add_argument("--keep", action="store_true", help="keep the run folders (they are large)")
    ap.add_argument("--no-lock", action="store_true", help="run without the experiments' lock")
    a = ap.parse_args(argv)
    lock = None if a.no_lock else str(runner_lock.EXPERIMENT_LOCK)
    if lock:
        os.nice(runner_lock.EXPERIMENT_NICE)
    region_dir, work, out = Path(a.region), Path(a.work), Path(a.out)
    cfg = load_dsm2(region_dir)
    if cfg.get("reservoir_surveys"):  # the surveyed reservoirs, as the experiments and the live run take them (#123)
        from fdmr_plugins import flooded

        cfg = {**cfg, "reservoir_tables": flooded.load_surveys(region_dir / cfg["reservoir_surveys"])}
    out.mkdir(parents=True, exist_ok=True)
    for h in load(region_dir):
        if a.only and h["name"] != a.only:
            continue
        print(f"{h['name']}: {h['title']}", flush=True)
        series, runs = {}, []
        for sc in h["scenario"]:
            folder = work / h["name"] / sc["name"]
            f = folder / "series.json"
            run_it = (a.rerun or not f.exists()) and not a.rescore and (not a.scenario or sc["name"] in a.scenario)
            if run_it:
                print(f" {sc['name']}: {sc['label']}", flush=True)
                t, phases = time.time(), {}
                folder.mkdir(parents=True, exist_ok=True)
                res = run_scenario(region_dir, cfg, h, sc, folder / "run", lock, phases)
                f.write_text(json.dumps(res["series"]))
                (folder / "run.json").write_text(json.dumps({"scenario": sc["name"], "seconds": round(time.time() - t), "phases": phases,
                                                             "study": res["study"], "inputs": res["inputs"], "model_version": model_version(region_dir, None)}))
                print(f"  done in {time.time() - t:.0f} s; phases {phases}", flush=True)
                if not a.keep:
                    shutil.rmtree(folder / "run", ignore_errors=True)
            if f.exists():
                series[sc["name"]] = json.loads(f.read_text())
                rj = folder / "run.json"
                runs.append(json.loads(rj.read_text()) if rj.exists() else {"scenario": sc["name"]})
        result = score(h, series, observed(region_dir / h["observed"]))
        result["generated"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
        result["runs"] = runs
        (out / f"{h['name']}.json").write_text(json.dumps(result, indent=1))
        (out / f"{h['name']}.md").write_text(markdown(result), encoding="utf-8")
        print(markdown(result), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
