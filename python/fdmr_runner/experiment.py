"""Experiments (issue #33): a past intervention in the Delta, such as a
barrier or a gate operation, run on DWR's historical inputs once as it was and
once with the intervention taken away (regions/<region>/experiments.toml).
"The model said X would happen; they did it; Y happened."

Each scenario is DWR's historical study, unchanged except for its dates and,
for a scenario with an `override`, the run's own copy of DWR's gate file, in
which the named settings hold the given value over the given days. HYDRO and
QUAL run as in the live cycle (fdmr_runner.delta). From their station output:

- salinity (EC, uS/cm): each day's mean of QUAL's 15-minute values;
- net flow (m3/s): HYDRO's 15-minute flow through Godin's tidal filter
  (ref:godin1972), then each day's mean, as the agencies filter their gauges.

A day counts when it has 18 hours of values. Each scenario is scored against
the measured daily means over the judged days and over the days the
intervention was in place: mean, mean difference (model less measured) and mean
absolute difference. The intervention's effect, as the model sees it, is the
scenario without it less the scenario as it was, day by day; where the package
holds another model's runs with and without (DWR's SCHISM), its effect is
shown beside ours.

    python -m fdmr_runner.experiment REGION WORK OUT [--only NAME] [--rescore] [--lock FILE]
        [--experiments FILE] [--flows ours] [--check]

Historical experiments (#169, #170; regions/<region>/experiments_history.toml,
`--experiments`) add to this, each from its own table (fdmr_plugins.dsm2.history):

- `inputs` and `study`: another of DWR's input sets, for a year the region's
  does not reach (DWR's 2023.01 historical update for 2000 and 2001);
- `[experiment.forcing]`: a year no input set reaches (1977), forced from the
  experiment's own tables as the live cycle forces today (`study.build` with
  live series), the rest DWR's for the same days of a reference year;
- a scenario's `barriers`: rock barriers the experiment defines
  (`[[experiment.barrier]]`), added to the run's grid; its `shift`: a
  boundary series moved later by whole days (SJRG-24's shifted tide);
- `[[experiment.release]]` and `[[experiment.section]]`: tracer releases with
  one inflow, carried by QUAL and by our own transport block, and the share
  of each that went through each section (`tracer.json`), against another
  model's shares (`other_model`, the Fischer Delta Model's);
- stations by DSM2 channel (`channel`, `nodes`) for EC and for the daily
  highest and lowest level (`stage_high`, `stage_low`), and grab samples
  (`samples`) compared at their own times.

`--flows ours` runs our own solver (fdmr_plugins.dsm2.ours) in place of
HYDRO, the `ours` version's flows (#172), with `--transport` our own
transport block on them; use a WORK folder of its own. `--check` only builds
each scenario's run folder and says what each series comes from (seconds),
to try an experiment's definition before its runs.

WORK holds each scenario's run folder, its daily series (daily.json) and the
record of its run (run.json: when, how long, the code's and the region's
fingerprints as the live cycle records them, DWR's input set and the DSM2
build); a scenario with a daily.json is not run again unless --rerun. OUT gets
<name>.json, with every run's record, and index.json (served as
data/<region>/experiments/). This is part of the model's validation; the
results are written up in tools/validation/experiments/results.md.
"""

from __future__ import annotations

import argparse
import csv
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

from fdmr_plugins import measures
from fdmr_plugins.dsm2 import drains, dss, grid, inp, output, study
from fdmr_plugins.fvcom.correct import tidal_mean

from .delta import DSM2_ROOT
from .delta import load as load_dsm2
from .publish import model_version

DAY = 86_400
STEP = 900  # s: DWR's station output, 15 minutes
MIN_STEPS = 72  # of 96 a day: 18 hours


def load(region_dir: Path, file: str = "experiments.toml") -> list[dict]:
    p = region_dir / file
    return tomllib.load(open(p, "rb")).get("experiment", []) if p.exists() else []


def midnight(date: str) -> int:
    """UTC time of a date's midnight, Pacific Standard Time (DSM2's clock)."""
    return int(datetime.fromisoformat(date).replace(tzinfo=timezone.utc).timestamp()) + dss.PST


def day_of(t: int) -> str:
    return datetime.fromtimestamp(t - dss.PST, timezone.utc).strftime("%Y-%m-%d")


def overridden(points: list[tuple[int, float]], value: float, a: int, b: int | None) -> list[tuple[int, float]]:
    """An irregular setting with `value` in force from a to b (b None: to the
    end); at b the value the original had in force there comes back."""
    out = [(t, v) for t, v in points if t < a]
    out.append((a, value))
    if b is not None:
        at_b = [v for t, v in points if t <= b]
        if at_b:
            out.append((b, at_b[-1]))
        out += [(t, v) for t, v in points if t > b]
    return out


def in_run(points: list[tuple[int, float]], t0: int, t1: int) -> list[tuple[int, float]]:
    """The value in force at t0, then every change to t1."""
    before = [v for t, v in points if t <= t0]
    head = [(t0, before[-1])] if before else []
    return head + [(t, v) for t, v in points if t0 < t <= t1]


def daily(values: list[float | None], first: int, step: int = STEP, min_n: int = MIN_STEPS) -> dict[str, float]:
    """Each PST day's mean of a regular series whose first value is stamped at
    `first` (a value stamped t covers the step ending at t)."""
    s: dict[str, float] = defaultdict(float)
    n: dict[str, int] = defaultdict(int)
    for i, v in enumerate(values):
        if v is not None and np.isfinite(v):
            d = day_of(first + i * step - step)
            s[d] += v
            n[d] += 1
    return {d: s[d] / n[d] for d in s if n[d] >= min_n}


def subtidal(values: list[float | None]) -> list[float | None]:
    x = np.array([np.nan if v is None else v for v in values], dtype=float)
    m = tidal_mean(x, 3600 / STEP, edges="missing")  # no held ends in a judged mean (#71)
    return [None if not np.isfinite(v) else float(v) for v in m]


def compare(model: dict[str, float], measured: dict[str, float], lo: str, hi: str) -> dict:
    """Model against measured daily means over the days [lo, hi)."""
    days = [d for d in sorted(measured) if lo <= d < hi and d in model]
    if not days:
        return {"days": 0}
    m = np.array([model[d] for d in days])
    g = np.array([measured[d] for d in days])
    # The standard measures (fdmr_plugins.measures, #103), on daily means: tidally filtered.
    std = {k: (None if v is None else round(v, 3)) for k, v in measures.standard(g, m).items()}
    return {"days": len(days), "measured_mean": round(float(g.mean()), 1), "model_mean": round(float(m.mean()), 1),
            "mean_difference": round(float((m - g).mean()), 1), "mean_abs_difference": round(float(np.abs(m - g).mean()), 1),
            "measures": std}


def effect(without: dict[str, float], with_: dict[str, float], lo: str, hi: str) -> dict:
    days = [d for d in sorted(with_) if lo <= d < hi and d in without]
    if not days:
        return {"days": 0}
    e = np.array([without[d] - with_[d] for d in days])
    return {"days": len(days), "mean": round(float(e.mean()), 1), "largest": round(float(e[np.abs(e).argmax()]), 1)}


def monthly(series: dict[str, float], lo: str, hi: str) -> dict[str, float]:
    s: dict[str, list[float]] = defaultdict(list)
    for d, v in series.items():
        if lo <= d < hi:
            s[d[:7]].append(v)
    return {m: round(float(np.mean(v)), 1) for m, v in sorted(s.items()) if len(v) >= 15}


def read_table(path: Path, key_col: str) -> dict[tuple[str, str], dict[str, float]]:
    """{(station, key): {date: value}} from a measured.csv (key: quantity) or schism.csv (key: scenario)."""
    out: dict[tuple[str, str], dict[str, float]] = defaultdict(dict)
    if not path.exists():
        return out
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(x for x in f if not x.startswith("#")):  # a line starting # is a note
            out[(r["station"], r[key_col])][r["date"]] = float(r.get("value") or r.get("ec"))
    return out


def held(lock: str | None):
    """The runner's lock (fdmr_runner.lock) around a scenario's DSM2 runs, unless `--no-lock`."""
    from contextlib import nullcontext

    from . import lock as runner_lock

    return runner_lock.held(lock, what="experiment") if lock else nullcontext()


def settings_for(cfg: dict, exp: dict | None = None, depletion: study.Depletion | None = None) -> study.RunSettings:
    """DWR's study as the experiment runs it: the region's input set, or the
    experiment's own (`inputs`, `study`); with `forcing`, the region's
    replaced files written afresh, the rest from the forcing's reference year."""
    root = DSM2_ROOT
    exp = exp or {}
    forced = exp.get("forcing")
    return study.RunSettings(
        reservoir_out_ratio=dict(cfg.get("reservoir_out_ratio", {})),
        reservoir_surveys=dict(cfg.get("reservoir_tables", {})),
        forebay_guard=study.forebay_guard(cfg.get("forebay_guard")),
        study=find_study(root / "inputs" / exp.get("inputs", cfg["inputs"]), exp.get("study", cfg["study"])),
        replace=list(cfg["replace"]) if forced else [], version=cfg["version"],
        version_settings=list(cfg["version_settings"]) if forced else [],
        reference_year=int(forced["reference_year"]) if forced else cfg["reference_year"],
        tool=str(root / "bin" / "dsstool"), hydro=str(root / "bin" / "hydro"),
        qual=str(root / "bin" / "qual"), mains=["hydro.inp", "qual_ec.inp"], depletion=depletion,
    )


def find_study(inputs: Path, study_dir: str) -> Path:
    """DWR's study folder in an input set: `study_dir` under it, or, where an
    unzipped set keeps its own top folder, the first `study_dir` found below it."""
    direct = inputs / study_dir
    if (direct / "config.inp").exists() or not inputs.exists():
        return direct
    found = sorted(p.parent for p in inputs.glob(f"**/{study_dir}/config.inp"))
    return found[0] if found else direct


def forcing_live(cfg: dict, exp: dict, s: study.RunSettings, run_dir: Path, start: int,
                 end: int) -> tuple[list, study.RunSettings]:
    """A forced experiment's live series (fdmr_plugins.dsm2.history), and its
    settings with island water use following the forcing's daily net use."""
    from fdmr_plugins.dsm2 import history

    fc = exp["forcing"]
    folder = Path(exp["dir"])
    tables = {k: history.read_table(folder / fc[k]) for k in ("daily", "hourly") if fc.get(k)}
    forced = [history.Forced(**f) for f in fc.get("series", [])]
    held = [history.Held(**h) for h in fc.get("held", [])]
    run_cfg = study.rewrite_config(s, run_dir, start, end)
    paths = [r.run_path for r in study.series_refs(s, run_dir, run_cfg)]
    live = history.forcing_series(paths, tables, forced, held, start - DAY, end + DAY)
    # The region's fixed settings, as the live cycle sets them (dsm2.toml [[fixed]]).
    live += [study.LiveSetting(f["path"], f.get("units", "UNSPECIF"), [(start - DAY, float(f["value"]))])
             for f in cfg.get("fixed", []) if history.matching(paths, *study.ae(f["path"]).split("/")[2:4])]
    dep = fc.get("depletion")
    if dep and cfg.get("depletion"):
        dcfg = cfg["depletion"]
        t, cols = tables["daily"]
        v = cols[dep["column"]]
        # `less`: the same source's column for the reference year's same days; the
        # run then follows the source's change from it, not its total (#170).
        if dep.get("less"):
            v = v - cols[dep["less"]]
        days = {int(tt): float(x) for tt, x in zip(t, v) if np.isfinite(x)}
        d = study.Depletion(dcfg["file"], tuple(dcfg["use"]), tuple(dcfg["returns"]), days, dcfg.get("add_use", ""),
                            dcfg.get("wetter", True), tuple(dcfg.get("rain_months", ())), relative=bool(dep.get("less")))
        s = settings_for(cfg, exp, d)
    return live, s


def shift_series(s: study.RunSettings, run_dir: Path, config: Path, shift: dict, t0: int, t1: int) -> str:
    """A boundary series moved `days` later (a high tide of 15 April falls on
    22 April: SJRG-24's shifted tide), in the run's own copy of the file
    holding it. Returns the setting changed."""
    env = {**inp.envvars((s.study / "config.inp").read_text(encoding="utf-8", errors="replace")),
           **inp.envvars(config.read_text(encoding="utf-8"))}
    found = None
    for main in s.mains:
        for f in inp.included(run_dir / main, env):
            for token, path in inp.series(f.read_text(encoding="utf-8", errors="replace")):
                full = inp.expand(path, env)
                p = dss.parts(full)
                m = inp.VAR.fullmatch(token.strip())
                if m and p[1].upper() == shift["b"].upper() and p[2].upper() == shift["c"].upper():
                    found = (m.group(1), full)
    if not found:
        raise ValueError(f"shift {shift['b']}/{shift['c']}: no such series in the study")
    setting, path = found
    src = Path(inp.expand(f"${{{setting}}}", env))
    src = src if src.is_absolute() else (s.study / src).resolve()
    own = run_dir / f"shifted_{setting.lower()}.dss"
    if not own.exists():
        shutil.copyfile(src, own)
    d = dss.Dss(s.tool)
    step, k = dss.interval(path), int(round(float(shift["days"]) * DAY))
    n = (t1 - t0) // step + 1
    vals, units, kind = d.read(str(src), path, t0 - k, n)
    if sum(v is None for v in vals) > n // 100:
        raise ValueError(f"shift {path}: the file has no values {shift['days']} days before the run")
    d.write(str(own), path, t0, vals, units or "UNSPECIF", kind or "INST-VAL")
    config.write_text(inp.set_envvars(config.read_text(encoding="utf-8"), {setting: str(own)}), encoding="utf-8")
    return setting


def barriers_for(exp: dict, scen: dict, run_dir: Path, mains) -> list[dict]:
    """The scenario's barriers (by name, of the experiment's `barrier` list) added to the run's grid (#170)."""
    from fdmr_plugins.dsm2 import history

    wanted = scen.get("barriers", [])
    defs = {b["name"]: b for b in exp.get("barrier", [])}
    unknown = [n for n in wanted if n not in defs]
    if unknown:
        raise ValueError(f"{exp['name']}: no barrier {unknown}")
    return history.add_barriers(run_dir, list(mains), [barrier_of(defs[n]) for n in wanted])


BARRIER_FIELDS = ("width_ft", "crest_ft", "coef", "pipes", "pipe_radius_ft", "pipe_elev_ft", "pipe_coef", "pipe_op")


def barrier_of(d: dict):
    """One `[[experiment.barrier]]` as history.Barrier: its place and dates,
    and any of BARRIER_FIELDS it sets (#170)."""
    from fdmr_plugins.dsm2 import history

    extra = {k: d[k] for k in BARRIER_FIELDS if k in d}
    return history.Barrier(d["name"], int(d["channel"]), int(d["node"]), history.pst(d["closed"]),
                           history.pst(d["opened"]), **extra)


def releases_of(exp: dict) -> tuple[list, list]:
    from fdmr_plugins.dsm2 import history

    rels = [history.Release(r["name"], history.pst(r["start"]), float(r.get("hours", 24))) for r in exp.get("release", [])]
    secs = [history.Section(x["name"], x.get("channel"), x.get("node"), tuple(x.get("flows", []))) for x in exp.get("section", [])]
    return rels, secs


def tracer_run(cfg: dict, exp: dict, s: study.RunSettings, run_dir: Path, start: int, end: int) -> dict:
    """The experiment's tracer releases (#169): QUAL's own study of them on the
    run's tidefile, then, with `--transport`, our own transport block on the
    same water (the first transport item's scheme); each release's share
    through each section."""
    import h5py

    from fdmr_plugins.dsm2 import history, qual_driver, tracer

    rels, secs = releases_of(exp)
    env = {**inp.envvars((s.study / "config.inp").read_text(encoding="utf-8", errors="replace")),
           **inp.envvars((run_dir / "config.inp").read_text(encoding="utf-8"))}
    names = tracer.inflows(run_dir / "qual_ec.inp", env)
    inflow = next((f for f in names if f[0].lower() == exp["release_inflow"].lower()), None)
    if inflow is None:
        raise ValueError(f"no inflow {exp['release_inflow']!r} in QUAL's study: {[f[0] for f in names]}")
    watch = next((x.channel for x in secs if x.channel is not None), 1)
    main = history.release_study(run_dir, inflow, rels, s.tool, start - DAY, end + DAY, watch)
    t = time.time()
    study.run_qual(s, run_dir, main)
    out: dict = {"inflow": inflow[0], "qual_seconds": round(time.time() - t)}
    tf = output.tidefile(run_dir)
    g = qual_driver.grid(tf, cfg["transport_cell_length"]) if cfg.get("transport_cell_length") else qual_driver.grid(tf)
    first = qual_driver.record_of(g, start + DAY)  # QUAL's start
    h5 = output.output_dir(run_dir) / f"{history.RELEASE_STEM}.h5"
    out["qual"], out["missing"] = history.qual_fluxes(tf, h5, secs, inflow[0], rels, first)
    if cfg.get("transport"):
        _, scheme, key = transport_item(cfg["transport"][0])
        with h5py.File(tf, "r") as f:
            last = f["hydro/data/channel flow"].shape[0] - 1
        t = time.time()
        out["ours"], _, out["ours_checks"] = history.ours_fluxes(tf, g, run_dir / main, s.tool, secs, rels, first, last, scheme)
        out["ours_key"], out["ours_seconds"] = key, round(time.time() - t)
    return out


def station_problems(exp: dict, g, qual_main: Path) -> list[str]:
    """--check's look at each station in the run's grid `g` (qual_driver.Grid):
    a channel station's channel must be there and join the `nodes` it was
    placed by (DWR renumbers and splits channels between grids: in the 2020
    grid channel 432 at Emmaton ends at a new node), a reservoir station's
    reservoir must be there, and any other EC station must be one of QUAL's
    output stations in `qual_main`, which DWR keeps at the same place in
    every grid."""
    from fdmr_plugins.dsm2 import qual_driver

    problems = []
    for st in exp.get("station", []):
        if st.get("channel"):
            if st["channel"] not in g.channel_ids:
                problems.append(f"station {st['name']}: no channel {st['channel']}")
            elif st.get("nodes"):
                c = g.channel_ids.index(st["channel"])
                have = [g.node_ids[g.net.up[c]], g.node_ids[g.net.down[c]]]
                if have != list(st["nodes"]):
                    problems.append(f"station {st['name']}: channel {st['channel']} joins nodes {have}, not {st['nodes']}")
        elif st.get("reservoir"):
            if st["reservoir"].lower() not in g.pool_names:
                problems.append(f"station {st['name']}: no reservoir {st['reservoir']}")
        elif st["quantity"] == "ec":
            if not qual_driver.stations_from(qual_main, g, [st.get("output", st["name"])]):
                problems.append(f"station {st['name']}: not one of QUAL's output stations")
    return problems


def barrier_problems(exp: dict, g, gates: list[dict]) -> list[str]:
    """--check's look at each of the experiment's barriers in the run's grid
    `g`: its channel must be there and end at its node, and no gate of the
    study's own (`gates`, grid.read_gates) may stand at that same channel end
    (#170: 1977's Old River barriers stand at the other ends of DWR's)."""
    ours = {b["name"].lower() for b in exp.get("barrier", [])}
    problems = []
    for b in exp.get("barrier", []):
        if b["channel"] not in g.channel_ids:
            problems.append(f"barrier {b['name']}: no channel {b['channel']}")
            continue
        c = g.channel_ids.index(b["channel"])
        if b["node"] not in (g.node_ids[g.net.up[c]], g.node_ids[g.net.down[c]]):
            problems.append(f"barrier {b['name']}: channel {b['channel']} has no end at node {b['node']}")
        for gt in gates:
            if gt["name"].lower() not in ours and gt.get("channel") == b["channel"] and gt["node"] == b["node"]:
                problems.append(f"barrier {b['name']}: the study's gate {gt['name']} already stands at channel "
                                f"{b['channel']}'s end at node {b['node']}")
    return problems


def preflight(cfg: dict, exp: dict, s: study.RunSettings, run_dir: Path, start: int, summary: dict,
              report: dict) -> dict:
    """--check: HYDRO (or our solver) over the run's first two days, then every
    station, section and inflow the experiment names looked for in what it
    wrote. Fills `report`; nothing is scored."""
    from fdmr_plugins.dsm2 import qual_driver, tracer

    config = run_dir / "config.inp"
    text = config.read_text(encoding="utf-8")
    two = study.dsm2_date(start + 2 * DAY)
    config.write_text(inp.set_envvars(text, {"END_DATE": two[0], "END_TIME": two[1]}), encoding="utf-8")
    report["filled_from_reference_year"] = summary.get("filled", [])
    report["live"] = summary.get("live", [])
    try:
        study.run_hydro(s, run_dir)
    except Exception as e:  # noqa: BLE001  the check says so and goes on
        report["hydro"] = f"FAILED: {type(e).__name__}: {e}"[:400]
        return {}
    report["hydro"] = "ran two days"
    g = qual_driver.grid(output.tidefile(run_dir))
    problems = station_problems(exp, g, run_dir / "qual_ec.inp")
    _, secs = releases_of(exp)
    from fdmr_plugins.dsm2 import history

    fx = history.Fluxes(secs, g.channel_ids, g.net.up, g.net.down, g.node_ids, g.qext_names, 1, g.dt)
    problems += fx.missing
    problems += barrier_problems(exp, g, grid.read_gates(output.tidefile(run_dir)))
    if exp.get("release_inflow"):
        env = {**inp.envvars((s.study / "config.inp").read_text(encoding="utf-8", errors="replace")),
               **inp.envvars(config.read_text(encoding="utf-8"))}
        names = [f[0].lower() for f in tracer.inflows(run_dir / "qual_ec.inp", env)]
        if exp["release_inflow"].lower() not in names:
            problems.append(f"release inflow {exp['release_inflow']}: QUAL's study has {names}")
        # The release study's parameters are QUAL's standard ones (tracer.study_main).
        std = Path(inp.expand("${DSM2INPUTDIR}/scalar_qual_std.inp", env))
        if not std.exists():
            problems.append(f"the release study's parameters: no {std}")
    report["problems"] = problems
    if exp.get("forcing"):
        report["hydro_lowest"] = lowest_week(exp, s, run_dir, text)
        if cfg.get("check_run_through"):
            end = midnight(exp["judge_to"]) + DAY
            report["ours_through"] = run_through(s, run_dir, text, start, end, int(cfg.get("ours_segment_days", 60)))
    return {}


def run_through(s: study.RunSettings, run_dir: Path, config_text: str, start: int, end: int, days: int = 60) -> str:
    """--check for a forced run (#170): our solver through the whole run, in
    segments as `history.ours_in_segments` runs it but keeping nothing, so a
    channel the forcing drains dry shows here and not hours into the run.
    1977's first runs went dry on 9 June and, once that was mended, on 7 July:
    neither shows in HYDRO's first two days nor round the lowest tide. Our
    solver takes about two minutes for 60 days on the runner."""
    import re

    from fdmr_plugins.dsm2 import driver, history
    from fdmr_plugins.dsm2.fields import interval_s

    config = run_dir / "config.inp"
    cuts = history.segments(start, end, days, 3)
    try:
        for s0, _, b in cuts:
            when = dict(zip(("START_DATE", "START_TIME"), study.dsm2_date(s0))) | dict(zip(("END_DATE", "END_TIME"), study.dsm2_date(b)))
            config.write_text(inp.set_envvars(config_text, when), encoding="utf-8")
            inputs = driver.read(run_dir / "hydro.inp")
            dt = interval_s(inputs.scalar("hydro_time_step"))
            d = driver.drive(inputs, s0, (b - s0) // dt, s.tool)
            try:
                driver.run(d)
            except Exception as e:  # noqa: BLE001  the check says where and goes on
                m = re.match(r"step (\d+)", str(e))
                at = "".join(study.dsm2_date(s0 + int(m.group(1)) * dt)) if m else f"the segment from {''.join(study.dsm2_date(s0))}"
                return f"FAILED at {at}: {type(e).__name__}: {e}"[:400]
    finally:
        config.write_text(config_text, encoding="utf-8")
    return f"ran {len(cuts)} segments of {days} days, {''.join(study.dsm2_date(start))} to {''.join(study.dsm2_date(end))}"


LOWEST_LEAD_DAYS = 5  # HYDRO's start before the forced tide's lowest water: its stage settles in a few tides
LOWEST_AFTER_DAYS = 2


def lowest_week(exp: dict, s: study.RunSettings, run_dir: Path, config_text: str) -> str:
    """--check for a forced run (#170): HYDRO again over the week round the
    forced tide's lowest water, where a shallow channel first runs dry. The
    first two days alone did not show 1977's run drying in June."""
    from fdmr_plugins.dsm2 import history

    fc = exp["forcing"]
    folder = Path(exp["dir"])
    tables = {k: history.read_table(folder / fc[k]) for k in ("daily", "hourly") if fc.get(k)}
    forced = [history.Forced(**f) for f in fc.get("series", [])]
    start, end = midnight(exp["run_from"]), midnight(exp["judge_to"]) + DAY
    low = history.lowest_stage(tables, forced, start + LOWEST_LEAD_DAYS * DAY, end - LOWEST_AFTER_DAYS * DAY)
    if low is None:
        return "no forced stage"
    a = low // DAY * DAY - LOWEST_LEAD_DAYS * DAY + (start % DAY)  # whole days, at the run's own hour
    b = a + (LOWEST_LEAD_DAYS + LOWEST_AFTER_DAYS) * DAY
    config = run_dir / "config.inp"
    when = dict(zip(("START_DATE", "START_TIME"), study.dsm2_date(a))) | dict(zip(("END_DATE", "END_TIME"), study.dsm2_date(b)))
    config.write_text(inp.set_envvars(config_text, when), encoding="utf-8")
    span = f"{when['START_DATE']} to {when['END_DATE']}, round the forced tide's lowest water"
    try:
        study.run_hydro(s, run_dir)
    except Exception as e:  # noqa: BLE001  the check says so
        return f"FAILED {span}: {type(e).__name__}: {e}"[:400]
    finally:
        config.write_text(config_text, encoding="utf-8")
    return f"ran {span}"


def run_scenario(cfg: dict, exp: dict, scen: dict, run_dir: Path, lock: str | None,
                 phases: dict[str, float] | None = None, check: dict | None = None) -> dict[str, dict[str, float]]:
    """Run one scenario; returns {"<station>/<quantity>": {date: daily mean}}.
    Each phase's wall-clock seconds go into `phases`, to find what is slow.
    With `check` (a dict), only build the run and look it over (`preflight`)."""
    phases = {} if phases is None else phases
    clock = [time.time()]

    def lap(name: str) -> None:
        now = time.time()
        phases[name] = round(phases.get(name, 0.0) + now - clock[0], 1)
        clock[0] = now

    s = settings_for(cfg, exp)
    start, end = midnight(exp["run_from"]), midnight(exp["judge_to"]) + DAY
    if run_dir.exists():
        shutil.rmtree(run_dir)
    live: list = []
    if exp.get("forcing"):  # a year DWR's input sets do not reach, forced from the experiment's tables (#170)
        live, s = forcing_live(cfg, exp, s, run_dir, start, end)
    summary = study.build(s, run_dir, start, end, live)
    lap("build")
    if live:
        print(f"  forced: {len(summary['live'])} series from the experiment's tables, {summary['reference_year']} "
              f"from DWR's {s.reference_year}", flush=True)
    config = run_dir / "config.inp"
    # Not /tmp, which is memory on the runner; and short: QUAL failed to read
    # the run folder's own tmp (77 characters) as its temp_dir (27 Nov 2026).
    tmp = DSM2_ROOT.parent / "qt"
    tmp.mkdir(exist_ok=True)
    new = {"TEMPDIR": str(tmp)}
    if scen.get("override"):
        # The run's own gate file where the run writes one afresh (a forced run), else DWR's.
        src = Path(summary["files"].get("GATEFILE") or inp.expand("${GATEFILE}", summary["env"]))
        gates = run_dir / "gates.dss"
        shutil.copyfile(src, gates)
        d = dss.Dss(s.tool)
        t0, t1 = start - DAY, end + DAY
        for o in scen["override"]:
            pts, units, kind = d.read_irregular(str(gates), o["path"], midnight("1980-01-01"), t1)
            a = midnight(o["from"]) if "from" in o else t0
            b = midnight(o["to"]) if "to" in o else None
            new_pts = in_run(overridden(pts, float(o["value"]), a, b), t0, t1)
            # DWR's records are in a form dsstool's write garbles: delete the
            # run's blocks, then write the run's whole series afresh (27 Nov 2026).
            for block in dss.irregular_blocks(o["path"], t0, t1):
                d.delete(str(gates), block)
            written = study.monthly(new_pts, t1)
            d.write_irregular(str(gates), o["path"], written, units or "UNSPECIF", kind or "INST-VAL")
            back, _, _ = d.read_irregular(str(gates), o["path"], t0, t1)
            if [(t, round(v, 4)) for t, v in back] != [(t, round(v, 4)) for t, v in written if t <= t1]:
                raise RuntimeError(f"{o['path']}: the run's gate file does not read back as written")
            print(f"  {o['path']} = {o['value']} from {o.get('from', 'the start')} to {o.get('to', 'the end')}", flush=True)
        new["GATEFILE"] = str(gates)
        lap("gate_override")
    config.write_text(inp.set_envvars(config.read_text(encoding="utf-8"), new), encoding="utf-8")
    added = barriers_for(exp, scen, run_dir, s.mains)
    for a in added:
        print(f"  {a['input']}: {a['how']}", flush=True)
    for sh in scen.get("shift", []):  # a boundary series moved later (SJRG-24's shifted tide, #169)
        setting = shift_series(s, run_dir, config, sh, start - DAY, end + DAY)
        print(f"  {sh['b']}/{sh['c']} moved {sh['days']} days later ({setting})", flush=True)
    if check is not None:  # --check: the run folder only, and HYDRO over its first two days
        return preflight(cfg, exp, s, run_dir, start, summary, check)
    with held(lock):
        lap("lock_wait")
        if cfg.get("flows") == "ours":  # our own solver in place of HYDRO (#126), the ours version's flows (#172)
            from fdmr_plugins.dsm2 import history

            # In segments: our solver keeps every step of its window until it writes the tidefile.
            made = history.ours_in_segments(s, run_dir, int(cfg.get("ours_segment_days", 60)))
            lap("flows_ours")
            print(f"  our solver {made.get('seconds')}", flush=True)
        else:
            secs = study.run_hydro(s, run_dir)
            lap("hydro")
            print(f"  hydro {secs:.0f} s", flush=True)
        secs = study.run_qual(s, run_dir, "qual_ec.inp")
        lap("qual")
        print(f"  qual {secs:.0f} s", flush=True)
        if exp.get("release"):  # tracer releases, in QUAL and our own block (#169)
            result = tracer_run(cfg, exp, s, run_dir, start, end)
            (run_dir.parent / "tracer.json").write_text(json.dumps(result))
            lap("tracer")
            print(f"  tracer: {phases['tracer']:.0f} s; not found: {result['missing'] or 'none'}", flush=True)
        has_ec = any(st["quantity"] == "ec" for st in exp.get("station", []))
        for item in cfg.get("transport", []) if has_ec else []:  # our own transport block beside QUAL, on the run's flows (#124)
            law, scheme, key = transport_item(item)
            # A soil store runs in passes, each from where the one before ended (#191, --store-passes).
            n_pass = int(cfg.get("store_passes", 1)) if law.startswith("soil-store") else 1
            begin = None
            for k in range(n_pass):
                series, check = transport_stations(exp, run_dir, start, law, cfg.get("land_units"),
                                                   cfg.get("transport_cell_length"), cfg.get("land_sources", {}).get(law),
                                                   begin, scheme or None)
                begin = check.get("land_store_end")
                if k < n_pass - 1:
                    print(f"  our transport ({key}) pass {k + 1}: salt held at the end "
                          f"{check.get('land_salt_held_end')}", flush=True)
            check["store_passes"] = n_pass
            (run_dir.parent / f"transport_{key}.json").write_text(json.dumps({"series": series, "check": check}))
            lap(f"transport_{key}")
            shown = {k: v for k, v in check.items() if k not in ("drains", "land_store_end")}
            print(f"  our transport ({key}): {phases[f'transport_{key}']:.0f} s, {shown}", flush=True)
        passes = int(cfg.get("drain_balance", 0))
        if passes:  # the land drains' salt balanced by passes (#43, fdmr_plugins.dsm2.drains)
            drains.own_files(run_dir, config)
            h5q = output.files(run_dir)["ec"]
            phases.setdefault("drain_passes", [])
            for k in range(passes):
                bal = drains.balance(run_dir, s.tool, start + DAY, end)
                drains.apply(bal, run_dir, s.tool, h5q, (start - 40 * DAY, end + 40 * DAY))
                secs = study.run_qual(s, run_dir, "qual_ec.inp")
                phases["drain_passes"].append(drains.summary(bal))
                print(f"  drain pass {k + 1}: {drains.summary(bal)}; qual {secs:.0f} s", flush=True)
            lap("drain_balance")
    out = read_stations(cfg, exp, run_dir, start, end)
    lap("read_output")
    print("  phases (s): " + ", ".join(f"{k} {v:.0f}" for k, v in phases.items() if isinstance(v, (int, float))), flush=True)
    return out


def read_samples(exp: dict) -> dict[str, list[str]]:
    """The times (PST, ISO) of an experiment's grab samples, by station (`samples`, a CSV of the experiment's)."""
    if not exp.get("samples") or not exp.get("dir"):
        return {}
    out: dict[str, list[str]] = defaultdict(list)
    with open(Path(exp["dir"]) / exp["samples"], newline="", encoding="utf-8") as f:
        for r in csv.DictReader(x for x in f if not x.startswith("#")):
            out[r["station"]].append(r["time"])
    return out


def at_times(values: list[float | None], first: int, times: list[str], step: int = STEP) -> dict[str, float]:
    """A regular series' value at each time (PST, ISO), drawn linearly between its steps."""
    from fdmr_plugins.dsm2.history import pst

    v = np.array([np.nan if x is None else x for x in values], dtype=float)
    t = first + step * np.arange(len(v))
    out = {}
    for s in times:
        x = pst(s)
        if t[0] <= x <= t[-1]:
            y = float(np.interp(x, t, v))
            if np.isfinite(y):
                out[s] = round(y, 3)
    return out


def read_stations(cfg: dict, exp: dict, run_dir: Path, start: int, end: int) -> dict[str, dict[str, float]]:
    tool = str(DSM2_ROOT / "bin" / "dsstool")
    first = start + DAY + STEP  # QUAL starts a day after HYDRO
    n = (end - first) // STEP
    out: dict[str, dict[str, float]] = {}
    samples = read_samples(exp)
    for st in exp.get("station", []):
        name = st.get("output", st["name"])
        key = f"{st['name']}/{st['quantity']}"
        if st["quantity"] in ("stage_high", "stage_low"):  # a channel's daily highest or lowest level (#170)
            from fdmr_plugins.dsm2 import history

            lv = history.channel_levels(output.tidefile(run_dir), st["channel"])
            if lv is None:
                print(f"  channel {st['channel']}: no levels", file=sys.stderr)
                continue
            which = "high" if st["quantity"] == "stage_high" else "low"
            out[key] = {d: v[which] for d, v in history.daily_extremes(*lv).items()}
            continue
        if st.get("channel") and st["quantity"] == "ec":  # a channel's EC from QUAL's HDF5 output (#170)
            r = output.channel_concentration(output.files(run_dir)["ec"], "ec", st["channel"])
            if r is None:
                print(f"  channel {st['channel']}: no EC", file=sys.stderr)
                continue
            vals = r.sampled(first, n, STEP)
            out[key] = {k: round(v, 3) for k, v in daily(vals, first).items()}
            if st["name"] in samples:
                out[f"{key}/at"] = at_times(vals, first, samples[st["name"]])
            continue
        if st.get("channel") and st["quantity"] == "net_flow":  # a channel DWR's output files do not name (#41)
            q = output.channel_flow(run_dir, st["channel"])
            if q is None:
                print(f"  channel {st['channel']}: not read", file=sys.stderr)
                continue
            out[f"{st['name']}/{st['quantity']}"] = {k: round(v, 3) for k, v in daily(subtidal(q.sampled(first, n, STEP)), first).items()}
            continue
        if st.get("reservoir"):  # a station inside one of DSM2's reservoirs: that reservoir's water (#42)
            r = output.reservoir_concentration(output.files(run_dir)["ec"], "ec", st["reservoir"])
            if r is None:
                print(f"  reservoir {st['reservoir']}: not read", file=sys.stderr)
                continue
            vals = r.sampled(first, n, STEP)
            out[key] = {k: round(v, 3) for k, v in daily(vals, first).items()}
            if st["name"] in samples:
                out[f"{key}/at"] = at_times(vals, first, samples[st["name"]])
            continue
        kind = "ec" if st["quantity"] == "ec" else "flow"
        try:
            vals = output.station_series(run_dir, tool, cfg["output_a"], kind, name, first, n)
        except Exception as e:  # a station the study does not write out
            print(f"  {name} ({kind}): not read ({e})", file=sys.stderr)
            continue
        if st["quantity"] == "net_flow":
            vals = subtidal(vals)
        elif st["name"] in samples:
            out[f"{key}/at"] = at_times(vals, first, samples[st["name"]])
        out[key] = {k: round(v, 3) for k, v in daily(vals, first).items()}
    return out


def transport_item(item: str) -> tuple[str, str | None, str]:
    """One --transport item: a land law, with "+" the land's own salt sources
    (#191), and optionally ":" one of the block's advection schemes (#156),
    such as "soil-store+groundwater:tvd-van-leer". Returns (the law as
    `fdmr_plugins.transport.land.parse_law` takes it, the scheme or None, the
    name its results are kept under: law, or law_scheme)."""
    from fdmr_plugins.transport import SCHEMES
    from fdmr_plugins.transport.land import parse_law

    law, _, scheme = item.partition(":")
    parse_law(law)
    if scheme and scheme not in SCHEMES:
        raise ValueError(f"no advection scheme {scheme!r} in {item!r}")
    return law, scheme or None, law if not scheme else f"{law}_{scheme}"


def transport_stations(exp: dict, run_dir: Path, start: int, land: str = "prescribed",
                       stores: dict[int, float] | None = None, cell_length: float | None = None,
                       sources: dict[int, float] | None = None,
                       store_start: dict[int, float] | None = None,
                       scheme: str | None = None) -> tuple[dict, dict]:
    """Our own transport block (fdmr_plugins.transport, #124) on the run's
    HYDRO tidefile with QUAL's own inputs, from QUAL's start: each EC
    station's daily means, as `read_stations` gives QUAL's, and the block's
    mass check. `scheme`: the block's advection scheme (fdmr_plugins.transport.SCHEMES), its own by default."""
    from fdmr_plugins.dsm2 import qual_driver

    tool = str(DSM2_ROOT / "bin" / "dsstool")
    tf, main = output.tidefile(run_dir), run_dir / "qual_ec.inp"
    g = qual_driver.grid(tf, cell_length) if cell_length else qual_driver.grid(tf)
    t_q, c0 = qual_driver.qual_start(main)
    import h5py

    with h5py.File(tf, "r") as f:
        last = f["hydro/data/channel flow"].shape[0] - 1
    times = g.t0 + g.dt * np.arange(last + 1, dtype=np.int64)
    src = qual_driver.sources(main, g, times, tool)
    keys, sts = [], []
    for st in exp.get("station", []):
        if st["quantity"] != "ec":
            continue
        if st.get("reservoir"):
            sts.append((st["name"], "pool", g.pool_names.index(st["reservoir"].lower())))
        elif st.get("channel"):  # a channel's water, at its middle (QUAL's: the mean of its ends) (#170)
            if st["channel"] not in g.channel_ids:
                print(f"  {st['name']}: no channel {st['channel']}", file=sys.stderr)
                continue
            c = g.channel_ids.index(st["channel"])
            sts.append((st["name"], c, float(g.net.length[c]) / 2))
        else:
            found = qual_driver.stations_from(main, g, [st.get("output", st["name"])])
            if not found:
                print(f"  {st['name']}: not one of QUAL's output stations", file=sys.stderr)
                continue
            sts.append(found[0])
        keys.append(f"{st['name']}/{st['quantity']}")
    first = qual_driver.record_of(g, t_q)
    rows: list = []
    more = {"scheme": scheme} if scheme else {}
    rec, out, _, check = qual_driver.run(tf, src, g, first, last, sts, c0, land=land, stores=stores, drains=rows,
                                         sources=sources, store_start=store_start, **more)
    t1 = g.t0 + int(rec[1]) * g.dt  # the first 15-minute value after QUAL's start, as read_stations reads QUAL's
    series = {k: {d: round(v, 3) for d, v in daily(list(out[1:, j]), t1).items()} for j, k in enumerate(keys)}
    samples = read_samples(exp)  # grab samples, each at its own time (#170)
    for j, k in enumerate(keys):
        name = k.split("/")[0]
        if name in samples:
            series[f"{k}/at"] = at_times([float(x) for x in out[1:, j]], t1, samples[name])
    dr = np.array(rows)
    # Each land drain's daily mean (#128): what it returned, to score against the drains' grab samples.
    check["drains"] = {n: {d: round(v, 1) for d, v in daily(list(dr[1:, j]), t1).items()}
                       for j, n in enumerate(qual_driver.drain_names(g))}
    return series, {k: (round(v, 1) if isinstance(v, float) else v) for k, v in check.items()}


def score(exp: dict, series: dict[str, dict[str, dict[str, float]]], measured, other) -> dict:
    """The experiment's published result: per station, each scenario against
    the measured, the effect (without less as built) beside another model's."""
    jl, jh, el, eh = exp["judge_from"], exp["judge_to"], exp["effect_from"], exp["effect_to"]
    base = next(s["name"] for s in exp["scenario"] if not s.get("without"))
    without = next(s["name"] for s in exp["scenario"] if s.get("without"))
    om = exp.get("other_model")
    stations = []
    for st in exp["station"]:
        key = f"{st['name']}/{st['quantity']}"
        meas = measured.get((st["name"], st["quantity"]), {})
        row = {"station": st["name"], "place": st["place"], "quantity": st["quantity"],
               "unit": UNITS.get(st["quantity"], ""), "scenarios": {}}
        if st.get("known"):  # a known misfit: its cause as far as it is known, and its issue
            row["known"] = st["known"]
        for sc in exp["scenario"]:
            m = series.get(sc["name"], {}).get(key)
            if m is None:
                continue
            row["scenarios"][sc["name"]] = {"judged": compare(m, meas, jl, jh), "in_place": compare(m, meas, el, eh)}
        a, b = series.get(base, {}).get(key), series.get(without, {}).get(key)
        if a and b:
            row["effect"] = effect(b, a, el, eh)
        months = {"measured": monthly(meas, jl, jh)}
        for sc in exp["scenario"]:
            if key in series.get(sc["name"], {}):
                months[sc["name"]] = monthly(series[sc["name"]][key], jl, jh)
        if om and st["quantity"] == "ec":
            w, wo = other.get((st["name"], om["with"])), other.get((st["name"], om["without"]))
            if w and wo:
                row["other_model"] = {"effect": effect(wo, w, el, eh), "with": compare(w, meas, el, eh),
                                      "without": compare(wo, meas, el, eh)}
                months[f"{om['name']}: {om['with']}"] = monthly(w, jl, jh)
                months[f"{om['name']}: {om['without']}"] = monthly(wo, jl, jh)
        row["monthly"] = months
        ip = row["scenarios"]
        if base in ip and without in ip and ip[base]["in_place"].get("days") and ip[without]["in_place"].get("days"):
            row["closer"] = base if ip[base]["in_place"]["mean_abs_difference"] <= ip[without]["in_place"]["mean_abs_difference"] else without
        stations.append(row)
    out = {"name": exp["name"], "title": exp["title"], "what": exp["what"], "refs": exp.get("refs", []),
           "run_from": exp["run_from"], "judged": [jl, jh], "in_place": [el, eh],
           "scenarios": [{"name": s["name"], "label": s["label"], "override": s.get("override", [])} for s in exp["scenario"]],
           "as_built": base, "without": without, "other_model": om["name"] if om else None, "stations": stations}
    if exp.get("samples") and exp.get("dir"):  # grab samples, each at its own time (#170)
        out["samples"] = score_samples(exp, series, read_sample_values(Path(exp["dir"]) / exp["samples"]))
    if exp.get("summary"):  # published statements of what was measured (#170)
        out["summaries"] = score_summaries(exp, series)
    return out


UNITS = {"ec": "uS/cm", "net_flow": "m3/s", "stage_high": "m NAVD88", "stage_low": "m NAVD88"}


def read_sample_values(path: Path) -> list[dict]:
    """Grab samples: station, time (PST, ISO), quantity (ec in uS/cm, salinity in psu), value, source."""
    with open(path, newline="", encoding="utf-8") as f:
        return [{**r, "value": float(r["value"])} for r in csv.DictReader(x for x in f if not x.startswith("#"))
                if r.get("value") not in ("", None)]


def as_quantity(ec: list[float], quantity: str, exp: dict) -> list[float]:
    """The model's EC as a sample's quantity: EC itself, salinity (PSS-78, as
    the published salinity, fdmr_math) or chloride (the experiment's own
    linear relation, `chloride`)."""
    if quantity == "ec":
        return list(ec)
    if quantity == "salinity":
        from fdmr_plugins.salinity import from_conductance

        return from_conductance(ec).tolist()
    if quantity == "chloride":
        c = exp["chloride"]
        return [c["slope"] * x + c["intercept"] for x in ec]
    raise ValueError(f"no sample quantity {quantity!r}")


def score_samples(exp: dict, series: dict, rows: list[dict]) -> list[dict]:
    """Each station's grab samples against each scenario's value at the sample's time."""
    groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in rows:
        groups[(r["station"], r["quantity"])].append(r)
    out = []
    for (name, quantity), rs in sorted(groups.items()):
        row = {"station": name, "quantity": quantity, "samples": len(rs), "scenarios": {}}
        for sc in exp["scenario"]:
            at = series.get(sc["name"], {}).get(f"{name}/ec/at", {})
            pairs_ = [(r["value"], at[r["time"]]) for r in rs if r["time"] in at]
            if not pairs_:
                continue
            g = np.array([p[0] for p in pairs_])
            m = np.array(as_quantity([p[1] for p in pairs_], quantity, exp))
            row["scenarios"][sc["name"]] = {"n": len(g), "measured_mean": round(float(g.mean()), 2),
                                            "model_mean": round(float(m.mean()), 2),
                                            "mean_difference": round(float((m - g).mean()), 2),
                                            "mean_abs_difference": round(float(np.abs(m - g).mean()), 2)}
        out.append(row)
    return out


def score_summaries(exp: dict, series: dict) -> list[dict]:
    """A published statement of what was measured (a station's mean over some
    days: `observed`, in `quantity`), beside each scenario's mean over the same days."""
    out = []
    for s in exp["summary"]:
        row = {k: s[k] for k in ("station", "quantity", "from", "to", "observed", "says", "source") if k in s}
        row["scenarios"] = {}
        for sc in exp["scenario"]:
            d = series.get(sc["name"], {}).get(f"{s['station']}/ec", {})
            v = [x for day, x in d.items() if s["from"] <= day < s["to"]]
            if v:
                row["scenarios"][sc["name"]] = round(float(np.mean(as_quantity(v, s["quantity"], exp))), 1)
        out.append(row)
    return out


def read_other_shares(path: Path) -> dict[tuple[str, str, str], float]:
    """Another model's tracer shares: {(scenario, release, section): percent}."""
    if not path.exists():
        return {}
    with open(path, newline="", encoding="utf-8") as f:
        return {(r["scenario"], r["release"], r["section"]): float(r["percent"])
                for r in csv.DictReader(x for x in f if not x.startswith("#"))}


def score_tracer(exp: dict, tracers: dict[str, dict], other: dict) -> dict:
    """A tracer experiment's result: each release's share through each section,
    in QUAL and our own block on each scenario's flows, beside another model's
    (the Fischer Delta Model's, `other_model`), and their differences.
    Neither model is the measure: a difference is a finding (#169)."""
    om = exp.get("other_model", {})
    rows = []
    for sc in exp["scenario"]:
        t = tracers.get(sc["name"], {})
        for rel in exp["release"]:
            for sec in exp["section"]:
                row = {"scenario": sc["name"], "release": rel["name"], "date": rel["start"][:10], "section": sec["name"]}
                o = other.get((sc.get("other", sc["name"]), rel["name"], sec["name"]))
                if o is not None:
                    row["other"] = o
                for who in ("qual", "ours"):
                    v = t.get(who, {}).get(rel["name"], {}).get(sec["name"])
                    if v is not None and np.isfinite(v):
                        row[who] = v
                        if o is not None:
                            row[f"{who}_less_other"] = round(v - o, 2)
                rows.append(row)
    summary = {}
    for who in ("qual", "ours"):
        d = [abs(r[f"{who}_less_other"]) for r in rows if f"{who}_less_other" in r]
        if d:
            summary[who] = {"pairs": len(d), "mean_abs_difference_points": round(float(np.mean(d)), 2),
                            "largest_points": round(float(np.max(d)), 2)}
    return {"name": exp["name"], "title": exp["title"], "what": exp["what"], "refs": exp.get("refs", []),
            "kind": "tracer", "run_from": exp["run_from"], "to": exp["judge_to"],
            "scenarios": [{"name": s["name"], "label": s["label"], "shift": s.get("shift", [])} for s in exp["scenario"]],
            "other_model": om.get("name"), "sections": exp["section"], "releases": exp["release"],
            "shares": rows, "summary": summary,
            "missing": sorted({m for t in tracers.values() for m in t.get("missing", [])})}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region")
    ap.add_argument("work")
    ap.add_argument("out")
    ap.add_argument("--only", help="one experiment by name")
    ap.add_argument("--scenario", help="run only this scenario of each experiment (such as as-built); the others' "
                                       "daily series already in WORK are scored as they are")
    ap.add_argument("--transport-cell-length", type=float, default=None,
                    help="m: our transport block's target cell length (default the block's own)")
    ap.add_argument("--rerun", action="store_true", help="run scenarios again even if their daily series exist")
    ap.add_argument("--rescore", action="store_true", help="only score the daily series already in WORK")
    ap.add_argument("--keep", action="store_true", help="keep DSM2's run folders (they are large)")
    ap.add_argument("--lock", default=None, help="the lock to hold while DSM2 runs (default: the experiments' own, fdmr_runner.lock)")
    ap.add_argument("--no-lock", action="store_true", help="run without the lock (a machine with nothing else on it)")
    ap.add_argument("--reservoir-out-ratio", default="",
                    help="a trial: name=ratio,... sets those reservoirs' COEF_OUT to ratio x COEF_IN, in place of the region's")
    ap.add_argument("--transport", default="",
                    help="also run our own transport block on each run's flows (#124): laws for the land's drains, "
                         "comma separated (prescribed, salt-balance, soil-store, and soil-store with the land's own salt "
                         "sources from land.toml joined by +, such as soil-store+groundwater, #191), each optionally "
                         "law:scheme for one of the block's advection schemes (#156), such as soil-store+groundwater:tvd-van-leer; "
                         "writes transport_<law>.json (transport_<law>_<scheme>.json) beside daily.json")
    ap.add_argument("--store-passes", type=int, default=1,
                    help="soil-store laws: runs of the block in a row, each store starting where the last ended "
                         "(#191; the given drain salinity in the first)")
    ap.add_argument("--drain-balance", type=int, default=None,
                    help="a trial: passes balancing the land drains' salt (#43), in place of the region's setting; 0 for none")
    ap.add_argument("--reservoir-surveys", default=None,
                    help="a trial: a folder of the region's (such as bathymetry) whose surveys give those reservoirs' "
                         "area against level below the tide, in place of the region's setting; 'none' for DWR's tables")
    ap.add_argument("--experiments", default="experiments.toml",
                    help="the region's file of experiments (experiments_history.toml: the historical ones, #169, #170)")
    ap.add_argument("--flows", choices=("hydro", "ours"), default="hydro",
                    help="whose flows: DWR's HYDRO, or our own solver (the ours version, #172); give each its own WORK")
    ap.add_argument("--segment-days", type=int, default=60,
                    help="--flows ours: our solver's window, days (memory follows it: about 18 MB a day plus 0.5 GB)")
    ap.add_argument("--check", action="store_true",
                    help="only build each scenario's run and run HYDRO over its first two days, then say what each "
                         "series comes from and whether every station, section and barrier is found; nothing is scored")
    args = ap.parse_args(argv)
    if not args.no_lock and not args.lock:
        from . import lock as runner_lock

        # The experiments' own lock, not the cycle's: an experiment no longer
        # holds up the hourly cycle; it gives way on the CPU instead (#39).
        args.lock = str(runner_lock.EXPERIMENT_LOCK)
        os.nice(runner_lock.EXPERIMENT_NICE)
    if args.no_lock:
        args.lock = None
    region_dir, work, out = Path(args.region), Path(args.work), Path(args.out)
    cfg = load_dsm2(region_dir)
    cfg = {**cfg, "flows": args.flows, "ours_segment_days": args.segment_days}
    if args.drain_balance is not None:
        cfg = {**cfg, "drain_balance": args.drain_balance}
    if args.transport:
        cfg = {**cfg, "transport": [x.strip() for x in args.transport.split(",") if x.strip()]}
        if args.transport_cell_length:
            cfg["transport_cell_length"] = args.transport_cell_length
        cfg["store_passes"] = args.store_passes
        from fdmr_plugins.transport import land

        laws = {spec: land.parse_law(spec) for spec in dict.fromkeys(transport_item(x)[0] for x in cfg["transport"])}
        if any(law == "soil-store" for law, _ in laws.values()):  # the land units' stores (#128)
            cfg["land_units"] = land.load_units(region_dir)
            # and their own salt (#191)
            cfg["land_sources"] = {spec: land.load_sources(region_dir, names) for spec, (_, names) in laws.items() if names}
    if args.reservoir_out_ratio:
        cfg = {**cfg, "reservoir_out_ratio": {k: float(v) for k, v in (x.split("=") for x in args.reservoir_out_ratio.split(","))}}
    surveys = args.reservoir_surveys if args.reservoir_surveys is not None else cfg.get("reservoir_surveys")
    if surveys and surveys != "none":
        from fdmr_plugins import flooded

        cfg = {**cfg, "reservoir_tables": flooded.load_surveys(region_dir / surveys)}
    else:
        cfg = {k: v for k, v in cfg.items() if k != "reservoir_surveys"}
    exps = [{**e, "dir": str(region_dir / "experiments" / e["name"])}
            for e in load(region_dir, args.experiments) if not args.only or e["name"] == args.only]
    out.mkdir(parents=True, exist_ok=True)
    if args.check:
        reports = {}
        for exp in exps:
            for k, sc in enumerate(exp["scenario"]):
                report: dict = {}
                print(f"{exp['name']} {sc['name']}: checking", flush=True)
                # A forced year is run through by our solver once, in its first scenario (`run_through`).
                ccfg = {**cfg, "check_run_through": k == 0}
                try:
                    run_scenario(ccfg, exp, sc, work / exp["name"] / sc["name"] / "check", None, {}, check=report)
                except Exception as e:  # noqa: BLE001  every scenario is checked
                    report["error"] = f"{type(e).__name__}: {e}"[:600]
                reports[f"{exp['name']}/{sc['name']}"] = report
                print(json.dumps({k: v for k, v in report.items() if k != "filled_from_reference_year"}, indent=1), flush=True)
                if not args.keep:
                    shutil.rmtree(work / exp["name"] / sc["name"] / "check", ignore_errors=True)
        (out / "check.json").write_text(json.dumps(reports, indent=1))
        return 0 if all(not r.get("error") and not r.get("problems") and not str(r.get("hydro", "")).startswith("FAILED")
                        and not str(r.get("hydro_lowest", "")).startswith("FAILED")
                        and not str(r.get("ours_through", "")).startswith("FAILED")
                        for r in reports.values()) else 1
    for exp in exps:
        print(f"{exp['name']}: {exp['title']}", flush=True)
        series, runs, tracers = {}, [], {}
        for sc in exp["scenario"]:
            folder = work / exp["name"] / sc["name"]
            daily_file, record = folder / "daily.json", folder / "run.json"
            run_it = not (daily_file.exists() and not args.rerun) and not args.rescore
            if args.scenario and sc["name"] != args.scenario:
                run_it = False  # kept as it is in WORK, still scored
            if run_it:
                print(f" {sc['name']}: {sc['label']}", flush=True)
                t = time.time()
                started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
                phases: dict[str, float] = {}
                result = run_scenario(cfg, exp, sc, folder / "run", args.lock, phases)
                daily_file.write_text(json.dumps(result))
                record.write_text(json.dumps({"scenario": sc["name"], "label": sc["label"], "started": started,
                                              "seconds": round(time.time() - t), "model_version": model_version(region_dir, None),
                                              "inputs": exp.get("inputs", cfg["inputs"]), "dsm2": cfg["output_a"],
                                              "flows": cfg["flows"], "transport": cfg.get("transport", []),
                                              "forced": bool(exp.get("forcing")), "barriers": sc.get("barriers", []),
                                              "shift": sc.get("shift", []),
                                              "period": [exp["run_from"], exp["judge_to"]], "override": sc.get("override", []),
                                              "reservoir_out_ratio": cfg.get("reservoir_out_ratio", {}),
                                              "reservoir_surveys": sorted(cfg.get("reservoir_tables", {})),
                                              "drain_balance": int(cfg.get("drain_balance", 0)),
                                              "phases": phases}))
                if not args.keep:
                    c = time.time()
                    shutil.rmtree(folder / "run")
                    print(f"  cleanup {time.time() - c:.0f} s", flush=True)
                print(f"  done in {time.time() - t:.0f} s: {len(result)} station series", flush=True)
            if daily_file.exists():
                series[sc["name"]] = json.loads(daily_file.read_text())
                runs.append(json.loads(record.read_text()) if record.exists() else {"scenario": sc["name"], "label": sc["label"]})
                if (folder / "tracer.json").exists():
                    tracers[sc["name"]] = json.loads((folder / "tracer.json").read_text())
        exp_dir = region_dir / "experiments" / exp["name"]
        if exp.get("release"):  # a tracer experiment (#169): shares, beside another model's
            other_shares = read_other_shares(exp_dir / exp["other_model"]["file"]) if exp.get("other_model") else {}
            result = score_tracer(exp, tracers, other_shares)
        else:
            measured = read_table(exp_dir / "measured.csv", "quantity")
            other = read_table(exp_dir / exp["other_model"]["file"], "scenario") if exp.get("other_model") else {}
            result = score(exp, series, measured, other)
        result["generated"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
        result["inputs"] = exp.get("inputs", cfg["inputs"])
        result["flows"] = cfg["flows"]
        result["runs"] = runs
        (out / f"{exp['name']}.json").write_text(json.dumps(result, indent=1))
    names = [p.stem for p in sorted(out.glob("*.json")) if p.stem not in ("index", "check")]
    index = [{"name": n, "title": json.loads((out / f"{n}.json").read_text())["title"]} for n in names]
    (out / "index.json").write_text(json.dumps({"experiments": index}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
