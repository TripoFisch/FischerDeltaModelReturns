"""Flooded ground in the Delta's network, February and March 2024 (#125): our
solver on DWR's historical inputs, once without the ground beside the water
and once with it (regions/sf-bay-delta/ground.toml), and what changes
downstream.

The period. DWR's historical inputs (ref:dwr2026dsm2input) run from September
2014 to December 2024, so February 2025's flood, which check.py drives the
tract through on the measured stage, is past them. A run on them stopped at
once, on a daily island diversion that held no values (29 Nov 2026). This
run is the flood of 2024 instead, the latest inside the inputs and the
nearest in size to February 2025's. Benson's Ferry rose over the tract's weir
three times: to 2.5 m on 7 February, 2.8 m on 21 February and 3.3 m on
4 March (February 2025: 3.7 m). It is before the radar's maps begin (August
2024), so the network run is not scored against them; check.py is.

1. A run folder of DWR's historical study for 15 January to 21 March 2024,
   built as the experiments build theirs (fdmr_runner.experiment); HYDRO is
   not run.
2. Our solver from DWR's inputs through the DSM2 driver (#126), DWR's gates
   operated by DWR's rules on our own water: once as DWR's network is, once
   with each area of ground added as a flooded-area block on its banks
   (fdmr_plugins.tidal_network.add_ground), each bank face on its own node's
   level.
3. Reported: the ground's water (held, and in and out over its banks), our
   level at the weir's node against Benson's Ferry's measured stage
   (stage_ben_2024.json, written by `python network.py --fetch`), and each
   channel's daily net flow with the ground against without: the channels
   whose flow changed most.

On the runner (it needs DWR's DSM2 tools and inputs), from python/; about 30
minutes and 4 GB:

    python ../tools/validation/flooded_ground/network.py ../regions/sf-bay-delta \
        --work /srv/fdmr-data/scratch/flooded-125 --json /tmp/network_125.json
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "python"))  # this checkout's code first
sys.path.insert(0, str(HERE))

from fdmr_plugins import tidal_network  # noqa: E402
from fdmr_plugins.dsm2 import driver, study  # noqa: E402
from fdmr_plugins.dsm2.fields import interval_s as step_of  # noqa: E402
from fdmr_plugins.flooded.ground import load as load_ground  # noqa: E402
from fdmr_runner import experiment  # noqa: E402

import check  # noqa: E402  (this folder's)

DAY = 86_400
START, END = "2024-01-15", "2024-03-22"  # the run, [START, END), whole PST days
INPUTS_END = "2025-01-01"  # DWR's historical inputs run to the end of 2024 (ref:dwr2026dsm2input)
STAGE = HERE / "stage_ben_2024.json"  # Benson's Ferry over the run (check.fetch)
WEIR_NODE = 257  # the Mokelumne below the Cosumnes, where Benson's Ferry stands


def settings(region: Path) -> study.RunSettings:
    cfg = experiment.load_dsm2(region)
    surveys = cfg.get("reservoir_surveys")
    if surveys:
        from fdmr_plugins import flooded

        cfg = {**cfg, "reservoir_tables": flooded.load_surveys(region / surveys)}
    return experiment.settings_for(cfg)


def daily_net(q: np.ndarray, t0: int, dt: float) -> dict:
    """Each channel's daily mean flow (its two ends' mean), m3/s, by PST day."""
    steps = q.shape[0]
    t = t0 + dt * np.arange(1, steps + 1) - 8 * 3600
    day = np.floor(t / DAY).astype(int)
    out = {}
    for d in np.unique(day):
        sel = day == d
        if sel.sum() * dt >= 0.75 * DAY:
            out[datetime.fromtimestamp(int(d) * DAY, timezone.utc).strftime("%Y-%m-%d")] = q[sel].mean(axis=(0, 2))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    if (sys.argv[1:] if argv is None else argv)[:1] == ["--fetch"]:
        check.fetch(START, END, STAGE)
        return 0
    ap.add_argument("region", type=Path)
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--json", type=Path, required=True)
    a = ap.parse_args(argv)
    if END >= INPUTS_END:  # study.build reads a day past the run's end too
        sys.exit(f"the run ends {END}, past DWR's historical inputs (to {INPUTS_END})")
    clock = {}
    t = time.time()
    s = settings(a.region)
    start, end = experiment.midnight(START), experiment.midnight(END)
    run_dir = a.work / "run"
    a.work.mkdir(parents=True, exist_ok=True)
    study.build(s, run_dir, start, end, [])
    inputs = driver.read(run_dir / "hydro.inp")
    dt = step_of(inputs.scalar("hydro_time_step"))
    steps = (end - start) // dt
    clock["build"] = round(time.time() - t)

    runs = {}
    ground = load_ground(a.region)
    for label in ("without", "with"):
        t = time.time()
        d = driver.drive(inputs, start, steps, s.tool)
        notes = []
        if label == "with":
            for name, block in ground:
                notes += tidal_network.add_ground(d.net_op, d.run_op, block, name)
        z, q, e = driver.run(d)
        runs[label] = {"z": z, "q": q, "e": e, "net": d.net_op, "notes": notes}
        clock[label] = round(time.time() - t)
        print(f"{label}: {clock[label]} s", flush=True)

    net = runs["with"]["net"]
    chan_ids = list(net.channel_ids)
    without, with_ = daily_net(runs["without"]["q"], start, dt), daily_net(runs["with"]["q"], start, dt)
    days = sorted(set(without) & set(with_))
    diff = np.array([with_[d] - without[d] for d in days])
    worst = np.argsort(-np.abs(diff).max(axis=0))[:12]
    changed = [{"channel": int(chan_ids[c]), "largest_daily_change_m3s": round(float(diff[np.abs(diff[:, c]).argmax(), c]), 2),
                "on": days[int(np.abs(diff[:, c]).argmax())],
                "mean_without_m3s": round(float(np.mean([without[d][c] for d in days])), 2)} for c in worst]

    # The ground's water, per area: the last elements, each its breach flows then the water held.
    e1 = runs["with"]["e"]
    areas, off = [], e1.shape[1]
    for name, block in reversed(ground):
        k = len(block.breaches)
        off -= k + 1
        held = e1[:, off + k]
        inflow = e1[:, off:off + k].sum(axis=1)
        hourly = slice(int(3600 // dt) - 1, None, int(3600 // dt))
        times = start + dt * np.arange(1, steps + 1)
        hours = []
        bed = np.array(block.bed, float)
        for tt, v in zip(times[hourly], held[hourly]):
            lev, wet = check.flooded_cells(bed, block.dx, float(v))
            hours.append({"t": int(tt), "stage_m": None, "volume_m3": round(float(v)), "level_m": round(lev, 3),
                          "wet_km2": round(wet.sum() * block.dx ** 2 / 1e6, 3), "wet": wet})
        rec = {"name": name, "peak_m3": round(float(held.max())), "peak_on": datetime.fromtimestamp(int(times[held.argmax()]), timezone.utc).isoformat(),
               "inflow_peak_m3s": round(float(inflow.max()), 1), "outflow_peak_m3s": round(float(-inflow.min()), 1),
               "budget_m3": round(float(held[-1] - held[0] - dt * inflow[1:].sum())),
               # At each PST day's end, by the day it ends.
               "daily": {datetime.fromtimestamp(h["t"] - 8 * 3600 - 1, timezone.utc).strftime("%Y-%m-%d"):
                         {"volume_m3": h["volume_m3"], "wet_km2": h["wet_km2"]} for h in hours[23::24]}}
        areas.append(rec)

    # Our level at the weir's node against Benson's Ferry's measured stage.
    node = list(net.node_ids).index(WEIR_NODE)
    st = json.loads(STAGE.read_text(encoding="utf-8"))["values"]
    ts, zs = np.array([v[0] for v in st], float), np.array([v[1] for v in st], float)
    times = start + dt * np.arange(1, steps + 1)
    sel = (times >= ts[0]) & (times <= ts[-1])
    level = {}
    for label in ("without", "with"):
        m = runs[label]["z"][sel, node]
        o = np.interp(times[sel], ts, zs)
        level[label] = {"bias_m": round(float(np.mean(m - o)), 3), "rmse_m": round(float(np.sqrt(np.mean((m - o) ** 2))), 3),
                        "peak_model_m": round(float(m.max()), 3), "peak_measured_m": round(float(o.max()), 3)}

    out = {"run": [START, END], "step_s": dt, "seconds": clock, "ground": areas, "notes": runs["with"]["notes"],
           "level_at_weir_node": level, "channels_changed_most": changed}
    a.json.write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "ground"}, indent=1, default=float))
    for r in areas:
        print({k: v for k, v in r.items() if k != "daily"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
