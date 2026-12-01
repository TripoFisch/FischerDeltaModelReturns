"""A historical run of the Delta, for the survey check (#184): the published
cycles keep about two weeks and the surveys' readings downloaded end in 2025
and 2026, so the live record and the surveys do not meet. DWR's historical
inputs (ref:dwr2026dsm2input) do: this runs the Delta reach on them, as the
experiments do (fdmr_runner.experiment: DWR's historical study, unchanged but
for its dates; the region's own DSM2 settings), one window at a time, and
publishes each window like a cycle (geometry and <day>.quality.fdf, its
index.json marked "run_kind": "historical"), so compare.py scores the
surveys' readings against it with the same pairing as the live cycles.

Each window is run from `--spin-up-days` before it (QUAL starts every
channel at EC 0; dsm2.toml's days_back: 120 days reads within -13% to +41%
at the salinity stations), and only its own days are published. The
historical inputs carry no water temperature for QUAL, so the run is
salinity only. Recorded and scored, never tuned to.

usage (on the runner, from a checkout's python/, as fdmr_runner.experiment):
  python ../tools/validation/survey_wq/historical.py REGION WORK OUT --from 2016-10-01 --to 2025-10-01
         [--window-months 12] [--spin-up-days 120] [--keep-runs] [--lock FILE | --no-lock]

WORK holds each window's DSM2 run folder while it runs (deleted after, a few
GB each, unless --keep-runs); OUT gets one folder per window, the window's
end as its name. A window whose index.json exists is not run again.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from datetime import date, datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "python"))

DAY = 86_400


def windows(start: str, end: str, months: int) -> list[tuple[str, str]]:
    """[start, end) cut into windows of `months` calendar months (the last may be shorter)."""
    out, a = [], date.fromisoformat(start)
    stop = date.fromisoformat(end)
    while a < stop:
        m = a.month - 1 + months
        b = min(date(a.year + m // 12, m % 12 + 1, min(a.day, 28)), stop)
        out.append((a.isoformat(), b.isoformat()))
        a = b
    return out


def stamp_of(t: int) -> str:
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y%m%dT%H%MZ")


def index_for(stamp: str, now: int, reach: str, days: list[str], window: tuple[str, str], spin_up: int, inputs: str) -> dict:
    """The window's index.json: enough of a cycle's for compare.py (docs/format.md)."""
    return {"cycle": stamp, "now": datetime.fromtimestamp(now, timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
            "run_kind": "historical", "hindcast": True, "window": list(window), "spin_up_days": spin_up,
            "inputs": inputs, "made_by": "tools/validation/survey_wq/historical.py",
            "reaches": [{"id": reach, "kind": "1d-tidal-network", "time": {"days": days}}]}


def keep_quality_only(folder: Path) -> None:
    """Drop the hydraulics' day files: the check reads only <day>.quality.fdf."""
    for p in folder.glob("*.fdf"):
        if not p.name.endswith(".quality.fdf"):
            p.unlink()


def run_window(cfg: dict, window: tuple[str, str], spin_up: int, work: Path, out: Path, lock: str | None, keep_run: bool) -> Path:
    from fdmr_plugins.dsm2 import fields, grid, inp, output, study
    from fdmr_runner import delta, experiment

    a, b = experiment.midnight(window[0]), experiment.midnight(window[1])
    stamp = stamp_of(b)
    pub = out / stamp
    if (pub / "index.json").exists():
        print(f"{window[0]} to {window[1]}: already published in {pub}", flush=True)
        return pub
    t = time.time()
    s = experiment.settings_for(cfg)
    run_dir = work / f"run-{stamp}"
    if run_dir.exists():
        shutil.rmtree(run_dir)
    study.build(s, run_dir, a - spin_up * DAY, b + DAY, [])
    config = run_dir / "config.inp"
    config.write_text(inp.set_envvars(config.read_text(encoding="utf-8"), {"TEMPDIR": str(delta.temp_dir())}), encoding="utf-8")
    with experiment.held(lock):
        hydro = study.run_hydro(s, run_dir)
        qual = study.run_qual(s, run_dir, "qual_ec.inp")
    files = output.files(run_dir)
    tidefile, ec = files["tidefile"], files["ec"]
    if not ec.exists():
        raise RuntimeError(f"{window}: QUAL wrote no EC output ({ec})")
    channels, nodes = grid.load(str(delta.DSM2_ROOT / "inputs" / cfg["grid"]), grid.read_channels(tidefile))
    reach = cfg["reach"]
    tmp = out / f".{stamp}.part"
    if tmp.exists():
        shutil.rmtree(tmp)
    (tmp / "geometry").mkdir(parents=True)
    (tmp / "geometry" / f"{reach}.json").write_text(json.dumps(grid.geometry(reach, channels, nodes), separators=(",", ":")), encoding="utf-8")
    days = fields.write_days(tidefile, reach, tmp / reach, a, b, qual_file=ec)
    keep_quality_only(tmp / reach)
    (tmp / "index.json").write_text(json.dumps(index_for(stamp, b, reach, days, window, spin_up, cfg["inputs"]), indent=1), encoding="utf-8")
    if pub.exists():
        shutil.rmtree(pub)
    tmp.rename(pub)  # whole or not at all: a window cut short leaves no index.json
    if not keep_run:
        shutil.rmtree(run_dir)
    print(f"{window[0]} to {window[1]}: hydro {hydro:.0f} s, qual {qual:.0f} s, {len(days)} days, "
          f"{time.time() - t:.0f} s in all -> {pub}", flush=True)
    return pub


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region")
    ap.add_argument("work")
    ap.add_argument("out")
    ap.add_argument("--from", dest="start", required=True, help="the first day scored (YYYY-MM-DD, PST)")
    ap.add_argument("--to", dest="end", required=True, help="the day after the last scored")
    ap.add_argument("--window-months", type=int, default=12)
    ap.add_argument("--spin-up-days", type=int, default=120)
    ap.add_argument("--keep-runs", action="store_true", help="keep DSM2's run folders (a few GB each)")
    ap.add_argument("--lock", default=None, help="default: the experiments' own lock (fdmr_runner.lock)")
    ap.add_argument("--no-lock", action="store_true")
    a = ap.parse_args(argv)
    from fdmr_runner import lock as runner_lock
    from fdmr_runner.delta import load as load_dsm2

    lock = None if a.no_lock else (a.lock or str(runner_lock.EXPERIMENT_LOCK))
    if not a.no_lock and not a.lock:
        os.nice(runner_lock.EXPERIMENT_NICE)  # gives way to the hourly cycle, as the experiments do (#39)
    region_dir, work, out = Path(a.region), Path(a.work), Path(a.out)
    cfg = load_dsm2(region_dir)
    surveys = cfg.get("reservoir_surveys")
    if surveys and surveys != "none":  # the region's own reservoir tables, as the experiments run them
        from fdmr_plugins import flooded

        cfg = {**cfg, "reservoir_tables": flooded.load_surveys(region_dir / surveys)}
    work.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    for w in windows(a.start, a.end, a.window_months):
        run_window(cfg, w, a.spin_up_days, work, out, lock, a.keep_runs)
    return 0


if __name__ == "__main__":
    sys.exit(main())
