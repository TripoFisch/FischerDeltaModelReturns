"""#124's baseline: DWR's QUAL as it runs today, scored before any of its
transport is moved onto our own blocks.

1. **The experiments** (regions/<region>/experiments.toml, fdmr_runner.experiment):
   each scenario's daily means (WORK/<experiment>/<scenario>/daily.json, as
   the experiments last ran) against the measured daily means
   (regions/<region>/experiments/<name>/measured.csv), over the judged days
   and the days the intervention was in place.
2. **The live station checks** (dsm2.toml's ec_checks) on a finished live
   run: QUAL's EC every 15 minutes against the gauges, from 7 days after the
   run's start to the cycle's time, as the cycle checks them
   (fdmr_runner.delta.check).

Each with bias, RMSE, correlation and Kling-Gupta efficiency
(fdmr_plugins.measures, ref:gupta2009), and the mean absolute difference the
experiments page publishes. Reads only.

usage (on the runner, from python/):
  python ../tools/validation/transport/baseline_124.py ../regions/sf-bay-delta \
      --work /srv/fdmr-data/scratch/experiments \
      --run /srv/fdmr-data/delta/sf-bay-delta/runs/<latest> --store /srv/fdmr-data/store/fdmr.sqlite \
      --json baseline_124.json
"""

from __future__ import annotations

import argparse
import sys
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

# This checkout's own code first, whatever else the interpreter has installed.
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "python"))

from fdmr_runner import experiment
from fdmr_plugins.measures import pairs, standard

DAY = 86_400
STEP = 900


def scores(model, measured) -> dict:
    """The standard measures (fdmr_plugins.measures, #103: bias, RMSE,
    correlation, Kling-Gupta efficiency, ref:gupta2009, and the rest) of a
    model series against the measured, and the mean absolute difference the
    cycle and the experiments page publish."""
    s = standard(measured, model)
    o, m = pairs(measured, model)
    s["mae"] = round(float(np.abs(m - o).mean()), 3) if o.size else None
    return s


def experiments(region: Path, work: Path) -> list[dict]:
    rows = []
    for exp in experiment.load(region):
        measured = experiment.read_table(region / "experiments" / exp["name"] / "measured.csv", "quantity")
        windows = {"judged": (exp["judge_from"], exp["judge_to"]), "in_place": (exp["effect_from"], exp["effect_to"])}
        for sc in exp["scenario"]:
            f = work / exp["name"] / sc["name"] / "daily.json"
            if not f.exists():
                rows.append({"experiment": exp["name"], "scenario": sc["name"], "error": f"no {f}"})
                continue
            series = json.loads(f.read_text())
            for st in exp["station"]:
                key = f"{st['name']}/{st['quantity']}"
                model, meas = series.get(key), measured.get((st["name"], st["quantity"]), {})
                if not model:
                    continue
                row = {"experiment": exp["name"], "scenario": sc["name"], "as_built": not sc.get("without"),
                       "station": st["name"], "quantity": st["quantity"]}
                for per, (lo, hi) in windows.items():
                    days = [d for d in sorted(meas) if lo <= d < hi and d in model]
                    row[per] = {"days": len(days), **scores([model[d] for d in days], [meas[d] for d in days])}
                rows.append(row)
    return rows


def live(region: Path, run: Path, store_path: Path) -> list[dict]:
    from fdmr_plugins.dsm2 import output
    from fdmr_plugins.dsm2.fields import interval_s, tidefile_start
    from fdmr_runner import delta
    from fdmr_store import Store

    import h5py

    cfg = delta.load(region) or {}
    with h5py.File(output.tidefile(run), "r") as f:
        d = f["hydro/data/channel flow"]
        t0 = tidefile_start(d.attrs["start_time"][0])
        assert interval_s(d.attrs["interval"][0]) > 0
    now = int(datetime.strptime(run.name[:14], "%Y%m%dT%H%MZ").replace(tzinfo=timezone.utc).timestamp())
    start, end = t0 + 7 * DAY, now // STEP * STEP
    first, n = start + STEP, (end - start) // STEP
    store = Store(store_path)
    tool = str(delta.DSM2_ROOT / "bin" / "dsstool")
    rows = []
    for c in cfg.get("ec_checks", []):
        row = {"name": c["name"], "output": c["output"], "site": f"{c['source']} {c['site']}"}
        try:
            model = np.array([np.nan if v is None else v for v in
                              output.station_series(run, tool, cfg["output_a"], "ec", c["output"], first, n)])
            meas = np.array([np.nan if v is None else v for v in delta.grid(store, c, first, n)])
            row.update(scores(model, meas))
        except Exception as e:  # one check's failure does not stop the rest
            row["error"] = str(e)[:300]
        rows.append(row)
    store.close()
    return rows


def table(rows: list[dict], cols: list[str]) -> str:
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        out.append("| " + " | ".join("" if r.get(c) is None else str(r.get(c)) for c in cols) + " |")
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region", type=Path)
    ap.add_argument("--work", type=Path, help="the experiments' WORK folder")
    ap.add_argument("--run", type=Path, help="a finished live run's folder")
    ap.add_argument("--store", type=Path)
    ap.add_argument("--json", type=Path)
    a = ap.parse_args()
    res: dict = {}
    if a.work:
        res["experiments"] = experiments(a.region, a.work)
        flat = [{"experiment": r["experiment"], "scenario": r["scenario"], "station": r["station"], "quantity": r["quantity"],
                 **{k: r.get("judged", {}).get(k) for k in ("days", "observed_mean", "modelled_mean", "bias", "rmse", "mae", "correlation", "kge")}}
                for r in res["experiments"] if "error" not in r and r["as_built"]]
        print(table(flat, ["experiment", "scenario", "station", "quantity", "days", "observed_mean", "modelled_mean", "bias",
                           "rmse", "mae", "correlation", "kge"]))
    if a.run and a.store:
        res["live"] = {"run": a.run.name, "checks": live(a.region, a.run, a.store)}
        print(table(res["live"]["checks"], ["name", "output", "n", "observed_mean", "modelled_mean", "bias", "rmse", "mae", "correlation", "kge"]))
    if a.json:
        a.json.write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
