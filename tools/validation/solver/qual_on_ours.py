"""DWR's QUAL on a tidefile from our own solver (#120), against QUAL on
HYDRO's own tidefile, at DWR's EC output stations.

From a kept HYDRO and QUAL run (RUN_DIR: config.inp, qual_ec.inp and
output/<modifier>.h5), over a window of DAYS from START_DATE (a midnight,
PST), three QUAL runs, each in a folder of its own under WORK:
- base: QUAL on HYDRO's tidefile, as the run had it;
- identity: HYDRO's tidefile to the window's start, then HYDRO's own records
  over the window, read and written again by fdmr_plugins.dsm2.tidefile.
  QUAL should give the same EC, to rounding;
- ours: HYDRO's tidefile to the window's start, then our solver's flows over
  the window (network.read and simulate, as match_dsm2.py runs them), in a
  tidefile written the same way.

Both of the last two keep HYDRO's records before the window in the same
file (tidefile.write, keep_before), so that QUAL enters the window with the same salt as the base run,
and the differences come from the window's flows alone.

usage (on the runner, holding the experiment lock):
  flock -w 3000 /srv/fdmr-data/.experiment.lock nice -n 15 \\
    python qual_on_ours.py RUN_DIR START_DATE DAYS --work WORK [--json OUT] [--keep]
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import time
import tomllib
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from fdmr_plugins.dsm2 import inp, network, output, study, tidefile
from fdmr_plugins.dsm2.dss import PST
from fdmr_plugins.dsm2.fields import interval_s, tidefile_start
from fdmr_runner.delta import DSM2_ROOT

DSM2_BIN = DSM2_ROOT / "bin"
REGION = Path(__file__).resolve().parents[3] / "regions" / "sf-bay-delta"


def qual_folder(run_dir: Path, folder: Path, end: int, rows: list[tuple[str, str, str]]) -> None:
    """A copy of the run's QUAL setup in `folder`, ending at `end`, reading the tidefiles `rows`."""
    shutil.rmtree(folder, ignore_errors=True)
    (folder / "output").mkdir(parents=True)
    ed, et = study.dsm2_date(end)
    tmp = folder / "t"  # short: QUAL fails on a long temp_dir (study.RunSettings)
    tmp.mkdir()
    cfg = (run_dir / "config.inp").read_text(encoding="utf-8")
    cfg = inp.set_envvars(cfg, {"STUDYDIR": str(folder), "END_DATE": ed, "END_TIME": et, "TEMPDIR": str(tmp)})
    (folder / "config.inp").write_text(cfg, encoding="utf-8", newline="")
    main = study.with_tidefiles((run_dir / "qual_ec.inp").read_text(encoding="utf-8"), rows)
    (folder / "qual_ec.inp").write_text(main, encoding="utf-8", newline="")


def ec_stations(folder: Path) -> list[str]:
    """DWR's EC output stations, from QUAL's echo of its inputs: those written to the run's QUAL DSS file."""
    mod = output.run_modifier(folder)
    echo = next((folder / "output").glob("qual_ec_echo*.inp")).read_text(encoding="utf-8", errors="replace")
    names = []
    for key, header, rows in inp.blocks(echo):
        if key != "OUTPUT_CHANNEL":
            continue
        col = {h.upper(): i for i, h in enumerate(header)}
        for r in rows:
            if r[col["VARIABLE"]].lower() == "ec" and r[col["FILE"]].endswith(f"{mod}_qual.dss") and r[0] not in names:
                names.append(r[0])
    return names


def mass_balance(folder: Path) -> str:
    """QUAL's own check of the tidefiles' channel water budget, from its log."""
    log = (folder / "qual_ec.log").read_text(encoding="utf-8", errors="replace")
    m = re.findall(r"Maximum %error is\s*(\S+)\s*Channel:\s*(\d+)", log)
    return f"largest channel error {float(m[-1][0]):.2g}% (channel {m[-1][1]})" if m else "no mass balance line"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("start")
    ap.add_argument("days", type=float)
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--keep", action="store_true", help="keep the written tidefiles")
    a = ap.parse_args()
    tf = output.tidefile(a.run_dir).resolve()
    import h5py

    with h5py.File(tf) as h:
        d = h["hydro/data/channel flow"]
        t0, dt = tidefile_start(d.attrs["start_time"][0]), interval_s(d.attrs["interval"][0])
        area0 = h["hydro/data/channel area"]
        mean0 = h["hydro/data/channel avg area"]
        start = int(datetime.fromisoformat(a.start).replace(tzinfo=timezone.utc).timestamp()) + PST
        first = (start - t0) // dt
        hydro_area, hydro_mean = area0[first].astype(float) * tidefile.FT**2, mean0[first].astype(float) * tidefile.FT**2
    steps = int(a.days * 86_400 // dt)
    end = start + steps * dt
    a.work.mkdir(parents=True, exist_ok=True)
    res: dict = {"run": str(a.run_dir), "start": a.start, "days": a.days}

    # The identity: HYDRO's own records, read and written again.
    t = time.time()
    same = a.work / "identity.h5"
    tidefile.write(tf, same, first, tidefile.from_tidefile(tf, first, steps + 1),
                   f"HYDRO's own records, rewritten ({tf.name})", keep_before=True)
    print(f"identity tidefile written in {time.time() - t:.0f} s", flush=True)

    # Ours: our solver over the window, from HYDRO's state at its start.
    t = time.time()
    net, run = network.read(tf, first, steps)
    _, _, e, pts = network.simulate(net, run, every=1, points=True)
    res["solver_s"] = round(time.time() - t, 1)
    print(f"our solver: {steps} steps in {res['solver_s']:.0f} s", flush=True)
    # The start's areas, from our sections at HYDRO's levels, against HYDRO's own.
    rel_end = np.abs(pts.area[0] - hydro_area) / np.maximum(hydro_area, 1.0)
    our_mean = pts.volume[0] / np.array([c[2] for c in net.channels])
    rel_mean = np.abs(our_mean - hydro_mean) / np.maximum(hydro_mean, 1.0)
    res["start_areas"] = {"end_median": float(np.median(rel_end)), "end_max": float(rel_end.max()),
                          "mean_median": float(np.median(rel_mean)), "mean_max": float(rel_mean.max())}
    print(f"start: end areas from our sections against HYDRO's, median {np.median(rel_end):.1e}, largest {rel_end.max():.1e}; "
          f"mean areas median {np.median(rel_mean):.1e}, largest {rel_mean.max():.1e}", flush=True)
    ours = a.work / "ours.h5"
    tidefile.write(tf, ours, first, tidefile.from_solver(tf, net, run, e, pts),
                   f"HYDRO ({tf.name}) to {a.start}, then fdmr_math::saint_venant (fdmr_plugins.dsm2.tidefile, #120)",
                   keep_before=True)
    del pts, e

    # QUAL three ways.
    folders = {"base": [("runtime", "length", str(tf))], "identity": [("runtime", "length", str(same))],
               "ours": [("runtime", "length", str(ours))]}
    for name, rows in folders.items():
        qual_folder(a.run_dir, a.work / name, end, rows)

    def one(name: str) -> tuple[str, float]:
        return name, study.run(str(DSM2_BIN / "qual"), "qual_ec.inp", a.work / name)

    with ThreadPoolExecutor(3) as ex:
        secs = dict(ex.map(one, folders))
    res["qual_s"] = {k: round(v) for k, v in secs.items()}
    res["mass_balance"] = {k: mass_balance(a.work / k) for k in folders}
    for k in folders:
        print(f"QUAL {k}: {secs[k]:.0f} s; {res['mass_balance'][k]}", flush=True)

    # EC at DWR's output stations over the window, 15-minute values.
    tool = str(DSM2_BIN / "dsstool")
    output_a = tomllib.loads((REGION / "dsm2.toml").read_text(encoding="utf-8"))["output_a"]  # HYDRO's A part
    n = steps * dt // 900
    rows = []
    for st in ec_stations(a.work / "base"):
        got = {}
        for k in folders:
            v = output.station_series(a.work / k, tool, output_a, "ec", st, start + 900, n)
            got[k] = np.array([np.nan if x is None else x for x in v])
        base = got["base"]
        if not np.isfinite(base).any():
            continue
        row = {"station": st, "mean_ec": float(np.nanmean(base))}
        for k in ("identity", "ours"):
            diff = got[k] - base
            row[k] = {"mean": float(np.nanmean(diff)), "mean_abs": float(np.nanmean(np.abs(diff))),
                      "max_abs": float(np.nanmax(np.abs(diff)))}
        rows.append(row)
    res["stations"] = rows
    worst_same = max(r["identity"]["max_abs"] for r in rows)
    print(f"identity: {len(rows)} stations, largest difference {worst_same:.3g} uS/cm")
    print(f"{'station':10s} {'mean EC':>9s} {'mean diff':>10s} {'mean |diff|':>12s} {'max |diff|':>11s}")
    for r in sorted(rows, key=lambda r: -r["ours"]["max_abs"]):
        o = r["ours"]
        print(f"{r['station']:10s} {r['mean_ec']:9.0f} {o['mean']:10.1f} {o['mean_abs']:12.1f} {o['max_abs']:11.1f}")
    rel = np.array([r["ours"]["mean_abs"] / max(r["mean_ec"], 1.0) for r in rows])
    res["ours_summary"] = {"stations": len(rows), "mean_abs_over_mean_ec_median": float(np.median(rel)),
                           "mean_abs_over_mean_ec_p90": float(np.percentile(rel, 90)),
                           "max_abs_largest": float(max(r["ours"]["max_abs"] for r in rows))}
    print(f"ours: mean |difference| over the station's mean EC, median {np.median(rel) * 100:.1f}%, "
          f"90th percentile {np.percentile(rel, 90) * 100:.1f}%")
    if a.json:
        a.json.write_text(json.dumps(res, indent=1), encoding="utf-8")
    if not a.keep:
        for f in (same, ours):
            f.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
