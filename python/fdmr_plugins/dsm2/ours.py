"""A run folder's flows from our own solver in place of HYDRO's (#126).

The Delta's flows come from fdmr_math::saint_venant, run from DWR's own
inputs through the DSM2 driver (`driver`): the run folder's hydro.inp, its
live DSS files and DWR's tables, DWR's gates operated by DWR's rules on our
own water from the run's start. Its records are written as a tidefile at
the place HYDRO's would be (`output.tidefile`), so QUAL, GTM and the
published fields read them as they read HYDRO's.

HYDRO is not run at all (#144). The tidefile's layout, the input tables and
geometry QUAL and GTM build their grids from (the computational points, the
virtual cross-sections, the flows' order), is written from the same inputs
as HYDRO writes it (`layout`). Until 1 Dec 2026 HYDRO ran over the run's
first day for that layout only.

Off until its checks allow it (the region's dsm2.toml `flows`). On the live
run 20261129T1825Z (29 Nov 2026, tools/validation/solver/driver_126.py), of
the cycle's 24 flow, net-flow and EC checks 22 were HYDRO's to within 5%,
Middle River's net flow was 7% better and Old River at Bacon Island's 5.6%
worse.
"""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path

from . import driver, inp, layout, operate, output, study, tidefile
from .dss import PST
from .fields import interval_s

DAY = 86_400
MARK = "flows.json"  # in the run folder: which model made its flows


def _when(date: str, hhmm: str) -> int:
    d = datetime.strptime(date, "%d%b%Y").replace(tzinfo=timezone.utc)
    return int(d.timestamp()) + PST + 3600 * int(hhmm[:2]) + 60 * int(hhmm[2:])


def run(settings: study.RunSettings, run_dir: Path) -> dict:
    """Our solver's flows for a built run folder (`study.build`); returns what
    it took, and marks the folder (`made_by`)."""
    t_all = time.time()
    config = run_dir / "config.inp"
    text = config.read_text(encoding="utf-8")
    env = inp.envvars(text)
    start = _when(inp.expand(env["START_DATE"], env), inp.expand(env.get("START_TIME", "0000"), env))
    end = _when(inp.expand(env["END_DATE"], env), inp.expand(env.get("END_TIME", "0000"), env))

    t = time.time()
    tf = output.tidefile(run_dir)
    inputs = driver.read(run_dir / "hydro.inp")
    dt = interval_s(inputs.scalar("hydro_time_step"))
    steps = (end - start) // dt
    d = driver.drive(inputs, start, steps, settings.tool)
    secs = {"inputs": round(time.time() - t)}
    t = time.time()
    lay = layout.Layout.from_inputs(inputs, start)  # the tidefile's layout, as HYDRO writes it (#144)
    secs["layout"] = round(time.time() - t)
    t = time.time()
    _, _, e, pts = driver.run(d, points=True)
    secs["solver"] = round(time.time() - t)
    t = time.time()
    rec = tidefile.from_solver(lay, d.net_op, d.run_op, e, pts, operate.pool_sizes(d.net_op, d.specs))
    del pts, e
    tidefile.write(lay, tf, 0, rec, "fdmr_math::saint_venant from DWR's inputs through the DSM2 driver "
                   "(fdmr_plugins.dsm2.ours, #126); its layout from the same inputs, no HYDRO run "
                   "(fdmr_plugins.dsm2.layout, #144)")
    del rec
    secs["tidefile"] = round(time.time() - t)
    secs["total"] = round(time.time() - t_all)
    made = {"model": "fdmr_math::saint_venant", "inputs": "DWR's DSM2 inputs through fdmr_plugins.dsm2.driver",
            "steps": int(steps), "step_s": int(dt), "seconds": secs, "notes": d.notes}
    (run_dir / MARK).write_text(json.dumps(made, indent=1), encoding="utf-8")
    return made


def made_by(run_dir: Path) -> str:
    """Which model made a run folder's flows: "ours" or "hydro"."""
    return "ours" if (Path(run_dir) / MARK).exists() else "hydro"
