"""#124: our own transport block (fdmr_plugins.transport) against DWR's QUAL,
on the same checks: every experiment and the live EC stations.

1. **Experiments.** Run them with our block beside QUAL, on the same HYDRO
   flows, into a WORK folder of their own (the published ones untouched):

     python -m fdmr_runner.experiment ../regions/sf-bay-delta WORK OUT --rerun \
         --transport prescribed,salt-balance

   Then this script reads each scenario's daily.json (QUAL) and
   transport_<law>.json (ours) and scores both against the measured daily
   means over the judged days, as fdmr_runner.experiment does, with bias,
   RMSE, correlation and Kling-Gupta efficiency (fdmr_plugins.measures,
   ref:gupta2009) and the mean absolute difference. A fit is better or worse
   where its mean absolute difference moves more than 5% (the experiments'
   own rule, tools/validation/experiments/compare.py).
2. **Live.** On a finished live run: our block on HYDRO's tidefile (and on
   our solver's, with --tidefile, such as driver_126.py --keep writes), with
   the run's own QUAL inputs, against QUAL's station output and the gauges,
   every 15 minutes from 7 days after the run's start to the cycle's time,
   as the cycle checks EC.

usage (on the runner, from python/):
  python ../tools/validation/transport/transport_124.py ../regions/sf-bay-delta --work WORK \
      [--run RUN_DIR --store /srv/fdmr-data/store/fdmr.sqlite [--tidefile OURS.h5]] --json transport_124.json
"""

from __future__ import annotations

import argparse
import sys
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

# This checkout's own code first, whatever else the interpreter has installed.
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "python"))

from fdmr_plugins.measures import pairs, standard
from fdmr_runner import experiment

DAY = 86_400
STEP = 900
LAWS = ("prescribed", "salt-balance", "soil-store")


def scores(model, measured) -> dict:
    """The standard measures (fdmr_plugins.measures) and the mean absolute difference."""
    s = standard(measured, model)
    o, m = pairs(measured, model)
    s["mae"] = round(float(np.abs(m - o).mean()), 3) if o.size else None
    return s


def verdict(qual: dict, ours: dict) -> str:
    a, b = qual.get("mae"), ours.get("mae")
    if a is None or b is None:
        return "-"
    return "better" if b < a * 0.95 else "worse" if b > a * 1.05 else "same"


def experiments(region: Path, work: Path) -> tuple[list[dict], dict]:
    rows, totals = [], defaultdict(Counter)  # every law's file found, the variants of #191 too
    for exp in experiment.load(region):
        measured = experiment.read_table(region / "experiments" / exp["name"] / "measured.csv", "quantity")
        lo, hi = exp["judge_from"], exp["judge_to"]
        for sc in exp["scenario"]:
            folder = work / exp["name"] / sc["name"]
            if not (folder / "daily.json").exists():
                continue
            qual = json.loads((folder / "daily.json").read_text())
            # Each land law's, and each law run with another of the block's schemes (law_scheme, #156).
            ours = {p.stem[len("transport_"):]: json.loads(p.read_text()) for p in sorted(folder.glob("transport_*.json"))}
            for st in exp["station"]:
                if st["quantity"] != "ec":
                    continue
                key = f"{st['name']}/ec"
                meas = measured.get((st["name"], "ec"), {})
                days = [d for d in sorted(meas) if lo <= d < hi and d in qual.get(key, {})]
                if not days:
                    continue
                row = {"experiment": exp["name"], "scenario": sc["name"], "as_built": not sc.get("without"),
                       "station": st["name"], "days": len(days),
                       "qual": scores([qual[key][d] for d in days], [meas[d] for d in days])}
                for law, o in ours.items():
                    ser = o["series"].get(key, {})
                    row[law] = scores([ser.get(d, np.nan) for d in days], [meas[d] for d in days])
                    row[f"{law}_verdict"] = verdict(row["qual"], row[law])
                    if row["as_built"]:
                        totals.setdefault(law, Counter())[row[f"{law}_verdict"]] += 1
                    row[f"{law}_mass_check"] = {k: v for k, v in (o.get("check") or {}).items()
                                                if k not in ("drains", "land_store_end")}
                rows.append(row)
    return rows, {k: dict(v) for k, v in totals.items()}


def live(region: Path, run: Path, store_path: Path, tidefiles: list[Path], cell_length: float = 200.0,
         lands: tuple[str, ...] = ("prescribed",), schemes: tuple[str, ...] = ("tvd-van-leer",)) -> tuple[list[dict], dict]:
    from fdmr_plugins.dsm2 import output, qual_driver
    from fdmr_plugins.transport import land as land_laws
    from fdmr_runner import delta
    from fdmr_store import Store

    cfg = delta.load(region) or {}
    tool = str(delta.DSM2_ROOT / "bin" / "dsstool")
    main = run / "qual_ec.inp"
    now = int(datetime.strptime(run.name[:14], "%Y%m%dT%H%MZ").replace(tzinfo=timezone.utc).timestamp())
    store = Store(store_path)
    checks = cfg.get("ec_checks", [])
    stores = land_laws.load_units(region) if any(land_laws.parse_law(x)[0] == "soil-store" for x in lands) else None
    own = {x: land_laws.load_sources(region, land_laws.parse_law(x)[1]) for x in lands if land_laws.parse_law(x)[1]}
    results = {}
    for label, tf in [("hydro_flows", output.tidefile(run))] + [(f"ours_{p.stem}", p) for p in tidefiles]:
        import h5py

        g = qual_driver.grid(tf, cell_length)
        with h5py.File(tf, "r") as f:
            last = f["hydro/data/channel flow"].shape[0] - 1
        times = g.t0 + g.dt * np.arange(last + 1, dtype=np.int64)
        src = qual_driver.sources(main, g, times, tool)
        sts = qual_driver.stations_from(main, g, [c["output"] for c in checks])
        t_q, c0 = qual_driver.qual_start(main)
        for law in lands:
            for scheme in schemes:
                rec, out, _, check = qual_driver.run(tf, src, g, qual_driver.record_of(g, t_q), last, sts, c0,
                                                     land=law, stores=stores, sources=own.get(law), scheme=scheme)
                key = label if law == "prescribed" else f"{label}_{law}"
                key = key if scheme == "tvd-van-leer" else f"{key}_{scheme}"
                results[key] = (g.t0 + rec * g.dt, out, [s[0] for s in sts], check)
    # The run's start, as fdmr_runner.delta checks; plain ints (the store's queries do not take numpy's).
    start = int(next(iter(results.values()))[0][0]) - DAY + 7 * DAY
    first, n = start + STEP, int((now // STEP * STEP - start) // STEP)
    grid_t = first + STEP * np.arange(n)
    rows = []
    for c in checks:
        row = {"name": c["name"], "output": c["output"]}
        try:
            meas = np.array([np.nan if v is None else v for v in delta.grid(store, c, first, n)])
            q = np.array([np.nan if v is None else v for v in
                          output.station_series(run, tool, cfg["output_a"], "ec", c["output"], first, n)])
            row["qual"] = scores(q, meas)
            for label, (t, out, names, check) in results.items():
                j = names.index(c["output"].upper())
                m = np.interp(grid_t, t, out[:, j], left=np.nan, right=np.nan)
                row[label] = scores(m, meas)
                row[f"{label}_vs_qual"] = scores(m, q)
                row[f"{label}_verdict"] = verdict(row["qual"], row[label])
        except Exception as e:  # one check's failure does not stop the rest
            row["error"] = str(e)[:300]
        rows.append(row)
    store.close()
    return rows, {label: r[3] for label, r in results.items()}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region", type=Path)
    ap.add_argument("--work", type=Path)
    ap.add_argument("--run", type=Path)
    ap.add_argument("--store", type=Path)
    ap.add_argument("--tidefile", type=Path, action="append", default=[], help="another tidefile of the run's flows (ours)")
    ap.add_argument("--cell-length", type=float, default=200.0, help="m: the block's target cell length")
    ap.add_argument("--land", default="prescribed", help="live: the land laws, comma separated: " + ", ".join(LAWS))
    ap.add_argument("--schemes", default="tvd-van-leer",
                    help="live: the block's advection schemes, comma separated (fdmr_plugins.transport.SCHEMES, #156)")
    ap.add_argument("--json", type=Path)
    a = ap.parse_args()
    res: dict = {}
    if a.work:
        rows, totals = experiments(a.region, a.work)
        res["experiments"] = {"rows": rows, "as_built_verdicts": totals}
        for r in rows:
            if r["as_built"]:
                print(r["experiment"], r["station"], "qual", r["qual"].get("mae"), r["qual"].get("kge"),
                      *[(law, r.get(law, {}).get("mae"), r.get(law, {}).get("kge"), r.get(f"{law}_verdict"))
                        for law in totals if law in r])
        print("as built, judged days:", totals)
    if a.run and a.store:
        rows, checks = live(a.region, a.run, a.store, a.tidefile, a.cell_length,
                            tuple(x.strip() for x in a.land.split(",") if x.strip()),
                            tuple(x.strip() for x in a.schemes.split(",") if x.strip()))
        res["live"] = {"run": a.run.name, "cell_length_m": a.cell_length, "checks": rows, "mass_checks": checks}
        for r in rows:
            print(json.dumps(r))
    if a.json:
        a.json.write_text(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
