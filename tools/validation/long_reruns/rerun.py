"""The long reruns (#132): DSM2's HYDRO and QUAL on DWR's historical inputs,
a water year at a time (plan.toml's chunks), keeping each check station's
flow, stage and EC every 15 minutes for score.py.

Each chunk is run as the experiments and the survey check's historical run
run DWR's study (fdmr_runner.experiment.settings_for: DWR's historical study
unchanged but for its dates, the region's own DSM2 settings: the surveyed
reservoirs, the forebay guard), from `spin_up_days` before its first day
(dsm2.toml days_back: QUAL starts every channel at EC 0), never before the
input set's first day (plan.toml `inputs_reach`). Recorded and scored, never
tuned to.

What a chunk keeps, in OUT/<chunk>/:
- series.npz: per station and quantity, the 15-minute series over the chunk's
  own days (UTC from `t0`, step `step_s`), float32, NaN where none;
- run.json: when, how long, the input set, the forebay guard's report, the
  stations read and those not, the code's fingerprint. Written last: a chunk
  with a run.json is done and is not run again (unless --rerun).

Chunked and resumable, so no job holds the runner for long: a job runs the
chunks named (or every chunk not yet done, in plan order), and with
--max-hours starts no new chunk once that long has passed. A chunk whose run
fails is logged, its run folder kept, and the next run; the exit status is
then 1. A chunk on DWR's older set (`inputs = "older"`, dsm2.toml
older_inputs) is skipped, with the reason, while that set is not installed.

usage (on the runner, from a checkout's python/):
  python ../tools/validation/long_reruns/rerun.py REGION WORK OUT [--only wy2015,wy2016] [--max-hours 3]
         [--rerun] [--keep-runs] [--lock FILE | --no-lock] [--plan FILE]

WORK holds each chunk's DSM2 run folder while it runs (a few GB, deleted after
unless --keep-runs).
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import tomllib
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "python"))

DAY = 86_400
FT = 0.3048
PLAN = HERE / "plan.toml"


def load_plan(path: Path = PLAN) -> dict:
    return tomllib.loads(Path(path).read_text(encoding="utf-8"))


def midnight(date: str) -> int:
    """A date's midnight, PST, as UTC seconds (as fdmr_runner.experiment.midnight)."""
    d = datetime.fromisoformat(date).replace(tzinfo=timezone.utc)
    return int(d.timestamp()) + 8 * 3600


def run_span(plan: dict, chunk: dict) -> tuple[int, int, int]:
    """(HYDRO's first second, the chunk's first scored second, its end): the
    spin-up is `spin_up_days`, cut at the input set's first day."""
    a, b = midnight(chunk["from"]), midnight(chunk["to"])
    start = a - int(plan["spin_up_days"]) * DAY
    if chunk.get("inputs") != "older" and plan.get("inputs_reach"):
        start = max(start, midnight(plan["inputs_reach"]))
    return start, a, b


def done(out: Path, chunk: dict) -> bool:
    return (out / chunk["name"] / "run.json").exists()


def todo(plan: dict, out: Path, only: list[str] | None, rerun: bool) -> list[dict]:
    """The chunks to run, in plan order: those named, or all; those done left out unless rerun."""
    chunks = plan["chunk"]
    if only:
        names = {c["name"] for c in chunks}
        unknown = [n for n in only if n not in names]
        if unknown:
            raise SystemExit(f"no such chunk in the plan: {', '.join(unknown)}")
        chunks = [c for c in chunks if c["name"] in only]
    return [c for c in chunks if rerun or not done(out, c)]


def series_key(st: dict) -> str:
    return f"{st['quantity']}:{st['source']}:{st['site']}"


def at_distance(ends: np.ndarray, length: float, distance: float | None) -> np.ndarray:
    """A channel quantity at a distance from its upstream end, drawn linearly
    between its two ends (`ends`: records by [upstream, downstream]); the mean
    of the two without a distance."""
    ends = np.asarray(ends, dtype=float)
    if distance is None or not length:
        return ends.mean(axis=1)
    w = min(max(float(distance) / float(length), 0.0), 1.0)
    return (1 - w) * ends[:, 0] + w * ends[:, 1]


def channel_ends(path: Path, data: str, channels: list[int], constituent: str | None = None):
    """Several channels' two ends from one HDF5 dataset, read once:
    (t0, step, {channel: ends[records, 2]}, {channel: length ft}). `data` is
    HYDRO's tidefile's "channel flow" (m3/s) or "channel stage" (m, NAVD88:
    depth over the bed plus the bed, as fdmr_plugins.dsm2.history.channel_levels),
    or QUAL's "channel concentration" of `constituent`; lengths come from the
    tidefile (pass it as `path` for those, and QUAL's file as `data`'s own)."""
    import h5py

    from fdmr_plugins.dsm2.fields import interval_s, tidefile_start
    from fdmr_plugins.dsm2.output import TO_CFS

    with h5py.File(path, "r") as f:
        nums = [int(c) for c in f["hydro/geometry/channel_number"][:]]
        lengths = {c: float(f["hydro/input/channel"][nums.index(c)]["length"]) for c in channels if c in nums}
        if constituent is None:
            have = sorted({nums.index(c) for c in channels if c in nums})
            ds = f[f"hydro/data/{data}"]
            block = ds[:, have, :].astype(float)  # (records, channels, 2): one read for them all
            if data == "channel flow":
                block /= TO_CFS
            else:
                bed = np.asarray(f["hydro/geometry/channel_bottom"][:], dtype=float)[:, have]  # (2 ends, channels)
                block = (block + bed.T[None, :, :]) * FT
            ends = {nums[k]: block[:, i, :] for i, k in enumerate(have)}
            return tidefile_start(ds.attrs["start_time"][0]), interval_s(ds.attrs["interval"][0]), ends, lengths
    with h5py.File(data, "r") as f:
        consts = [x.decode().strip() for x in f["output/constituent_names"][:]]
        qnums = [int(c) for c in f["output/channel_number"][:]]
        if constituent not in consts:
            return None
        have = sorted({qnums.index(c) for c in channels if c in qnums})
        ds = f["output/channel concentration"]
        block = ds[:, consts.index(constituent), have, :].astype(float)
        ends = {qnums[k]: block[:, i, :] for i, k in enumerate(have)}
        return tidefile_start(ds.attrs["start_time"][0]), interval_s(ds.attrs["interval"][0]), ends, lengths


def on_grid(t0: int, step: int, values: np.ndarray, first: int, n: int, grid_step: int) -> np.ndarray:
    """A regular series sampled every grid_step s from `first` (n values): NaN outside it."""
    out = np.full(n, np.nan, dtype=np.float32)
    if grid_step % step:
        raise ValueError(f"a {grid_step} s grid is not a whole number of the series' {step} s steps")
    j = (first - t0) // step + (grid_step // step) * np.arange(n)
    ok = (j >= 0) & (j < len(values))
    out[ok] = np.asarray(values, dtype=float)[j[ok]]
    return out


def dss_station(run_dir: Path, cfg: dict, st: dict, first: int, n: int) -> np.ndarray:
    """A station from DWR's own output files (DSS), every 15 minutes: flow
    (m3/s), stage (m) or EC (uS/cm)."""
    from fdmr_plugins.dsm2 import output
    from fdmr_plugins.dsm2.dss import Dss
    from fdmr_runner.delta import DSM2_ROOT

    tool = str(DSM2_ROOT / "bin" / "dsstool")
    if st["quantity"] == "stage":  # output.station_series reads flow, EC and temperature; stage is HYDRO's, in ft
        mod = output.run_modifier(run_dir)
        f = output.output_dir(run_dir) / f"{mod}_hydro.dss"
        vals, _, _ = Dss(tool).read(str(f), f"/{cfg['output_a']}/{st['output']}/STAGE//15MIN/{mod.upper()}/", first, n)
        vals = [None if v is None else v * FT for v in vals]
    else:
        vals = output.station_series(run_dir, tool, cfg["output_a"], "ec" if st["quantity"] == "ec" else "flow", st["output"], first, n)
    return np.asarray([np.nan if v is None else v for v in vals], dtype=np.float32)


def read_stations(run_dir: Path, cfg: dict, stations: list[dict], first: int, n: int, step: int) -> dict[str, np.ndarray | Exception | None]:
    """Every station's series on the chunk's steps, by series_key: DWR's own
    output (DSS) for a station with `output`; the channel's ends, drawn at
    its distance, for one with `channel` (each HDF5 dataset read once).
    None where the run has no such channel; an exception where reading failed."""
    from fdmr_plugins.dsm2 import output

    out: dict[str, np.ndarray | Exception | None] = {}
    for st in stations:
        if st.get("output"):
            try:
                out[series_key(st)] = dss_station(run_dir, cfg, st, first, n)
            except Exception as e:  # a station the study does not write out
                out[series_key(st)] = e
    files = output.files(run_dir)
    for quantity, data in (("flow", "channel flow"), ("stage", "channel stage"), ("ec", files["ec"])):
        mine = [st for st in stations if st.get("channel") and st["quantity"] == quantity]
        if not mine:
            continue
        chans = [int(st["channel"]) for st in mine]
        try:
            got = channel_ends(files["tidefile"], data, chans, "ec" if quantity == "ec" else None)
        except Exception as e:
            for st in mine:
                out[series_key(st)] = e
            continue
        if got is None:
            continue
        t0, dt, ends, lengths = got
        for st in mine:
            c = int(st["channel"])
            out[series_key(st)] = (on_grid(t0, dt, at_distance(ends[c], lengths.get(c, 0.0), st.get("distance")), first, n, step)
                                   if c in ends else None)
    return out


def code_sha() -> str | None:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True, text=True, check=True).stdout.strip()
    except Exception:  # a plain copy, not a checkout
        return None


def input_settings(cfg: dict, chunk: dict) -> dict:
    """The region's DSM2 settings with the chunk's input set: DWR's older set for `inputs = "older"`."""
    if chunk.get("inputs") != "older":
        return cfg
    older = cfg.get("older_inputs")
    if not older:
        raise RuntimeError("dsm2.toml names no older_inputs")
    return {**cfg, "inputs": older["inputs"], "study": older["study"]}


def older_missing(cfg: dict, chunk: dict) -> str | None:
    """Why a chunk on DWR's older set cannot run here (not installed), or None."""
    if chunk.get("inputs") != "older":
        return None
    from fdmr_runner.delta import DSM2_ROOT

    older = cfg.get("older_inputs") or {}
    where = DSM2_ROOT / "inputs" / older.get("inputs", "?")
    return None if where.exists() else f"DWR's older input set is not installed ({where})"


def run_chunk(plan: dict, cfg: dict, chunk: dict, stations: list[dict], work: Path, out: Path, lock: str | None,
              keep_run: bool) -> dict:
    from fdmr_plugins.dsm2 import inp, study
    from fdmr_runner import delta, experiment

    t = time.time()
    start, a, b = run_span(plan, chunk)
    step = int(plan["step_s"])
    ccfg = input_settings(cfg, chunk)
    s = experiment.settings_for(ccfg)
    run_dir = work / f"run-{chunk['name']}"
    if run_dir.exists():
        shutil.rmtree(run_dir)
    summary = study.build(s, run_dir, start, b + DAY, [])
    config = run_dir / "config.inp"
    config.write_text(inp.set_envvars(config.read_text(encoding="utf-8"), {"TEMPDIR": str(delta.temp_dir())}), encoding="utf-8")
    with experiment.held(lock):
        hydro = study.run_hydro(s, run_dir)
        qual = study.run_qual(s, run_dir, "qual_ec.inp")
    from fdmr_plugins.dsm2 import output

    files = output.files(run_dir)
    if not files["ec"].exists():
        raise RuntimeError(f"{chunk['name']}: QUAL wrote no EC output ({files['ec']})")
    n = (b - a) // step
    arrays, read, missing = {}, [], []
    for key, v in read_stations(run_dir, ccfg, stations, a, n, step).items():
        if isinstance(v, Exception) or v is None or not np.isfinite(v).any():
            missing.append({"key": key, "why": str(v) if isinstance(v, Exception) else "not in the run's output"})
            continue
        arrays[key] = v
        read.append(key)
    guard = summary.get("forebay_guard")
    if guard:
        guard = {**guard, **study.forebay_report(files["tidefile"], guard), "settings": cfg.get("forebay_guard")}
    folder = out / chunk["name"]
    tmp = out / f".{chunk['name']}.part"
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir(parents=True)
    np.savez_compressed(tmp / "series.npz", t0=np.int64(a), step_s=np.int64(step), **arrays)
    rec = {"chunk": chunk["name"], "from": chunk["from"], "to": chunk["to"], "class": chunk.get("class"),
           "run_from": datetime.fromtimestamp(start, timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
           "spin_up_days": (a - start) / DAY, "inputs": ccfg["inputs"], "study": ccfg["study"],
           "hydro_s": round(hydro, 1), "qual_s": round(qual, 1), "total_s": round(time.time() - t, 1),
           "stations_read": read, "stations_missing": missing, "forebay_guard": guard, "code": code_sha(),
           "made": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "made_by": "tools/validation/long_reruns/rerun.py"}
    (tmp / "run.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    if folder.exists():
        shutil.rmtree(folder)
    tmp.rename(folder)  # whole or not at all: a chunk cut short leaves no run.json
    if not keep_run:
        shutil.rmtree(run_dir)
    print(f"{chunk['name']}: hydro {hydro:.0f} s, qual {qual:.0f} s, {len(read)} series read, {len(missing)} not, "
          f"{rec['total_s']:.0f} s in all -> {folder}", flush=True)
    return rec


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region")
    ap.add_argument("work")
    ap.add_argument("out")
    ap.add_argument("--plan", default=str(PLAN))
    ap.add_argument("--only", default="", help="chunk names, comma separated (default: every chunk not done)")
    ap.add_argument("--max-hours", type=float, default=None, help="start no new chunk after this long")
    ap.add_argument("--rerun", action="store_true", help="run chunks already done again")
    ap.add_argument("--keep-runs", action="store_true", help="keep DSM2's run folders (a few GB each)")
    ap.add_argument("--lock", default=None, help="default: the experiments' own lock (fdmr_runner.lock)")
    ap.add_argument("--no-lock", action="store_true")
    a = ap.parse_args(argv)
    from fdmr_runner import lock as runner_lock
    from fdmr_runner.delta import load as load_dsm2

    lock = None if a.no_lock else (a.lock or str(runner_lock.EXPERIMENT_LOCK))
    if not a.no_lock and not a.lock:
        os.nice(runner_lock.EXPERIMENT_NICE)  # gives way to the hourly cycle, as the experiments do (#39)
    plan = load_plan(Path(a.plan))
    region_dir, work, out = Path(a.region), Path(a.work), Path(a.out)
    cfg = load_dsm2(region_dir)
    surveys = cfg.get("reservoir_surveys")
    if surveys and surveys != "none":  # the region's own reservoir tables, as the experiments run them
        from fdmr_plugins import flooded

        cfg = {**cfg, "reservoir_tables": flooded.load_surveys(region_dir / surveys)}
    work.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    began, failed = time.time(), []
    for chunk in todo(plan, out, [x for x in a.only.split(",") if x] or None, a.rerun):
        if a.max_hours is not None and time.time() - began > a.max_hours * 3600:
            print(f"{chunk['name']}: not started, past --max-hours {a.max_hours}; run the job again to go on", flush=True)
            break
        why = older_missing(cfg, chunk)
        if why:
            print(f"{chunk['name']}: skipped: {why}", flush=True)
            continue
        try:
            run_chunk(plan, cfg, chunk, plan["station"], work, out, lock, a.keep_runs)
        except (RuntimeError, subprocess.CalledProcessError, OSError) as e:
            print(f"{chunk['name']}: FAILED: {e}", flush=True)
            failed.append(chunk["name"])
    if failed:
        print(f"{len(failed)} chunk(s) failed: {', '.join(failed)}", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
