"""Current forcing coverage ablation on a frozen Store subset, on compute.

The forecast archive must actually have been captured before the snapshot.
This is a coverage/integration check, not an outcome-skill experiment or proof
that the web runner had received the forecast at that time.
"""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tempfile

import numpy as np

from fdmr_adapters import gefs
from fdmr_runner import rain_ensemble, virtual
from fdmr_store import Store


def run(snapshot_path, archive_path, region):
    snapshot = json.loads(snapshot_path.read_bytes())
    now, start, hours = snapshot["captured_at"], snapshot["forecast_start"], snapshot["hours"]
    areas = virtual.areas(region)
    cycle = gefs.Archive(archive_path).latest(areas, as_of=now, required_end=start + hours * 3600)
    if cycle is None:
        raise ValueError("compute did not hold an eligible full forecast at the snapshot time")
    with tempfile.TemporaryDirectory() as scratch:
        folder = Path(scratch)
        target = gefs.Archive(folder / "gefs")._directory(cycle.issue, areas, 384)
        target.mkdir(parents=True)
        for name in ("manifest.json", "precipitation.npz"):
            shutil.copyfile(cycle.directory / name, target / name)
        store = Store(folder / "snapshot.sqlite")
        try:
            store._db.executemany("INSERT INTO series VALUES (?,?,?,?,?)", snapshot["series"])
            store._db.executemany("INSERT INTO obs VALUES (?,?,?,?,?)", snapshot["obs"])
            store._db.commit()
            records = []
            for gauge in virtual.load(region):
                baseline_gauge = {k: v for k, v in gauge.items() if k != "weather_ensemble"}
                baseline, old = virtual.estimate(store, baseline_gauge, start, hours, now)
                gauge["weather_ensemble"] = {"cache": "gefs", "max_issue_age_hours": 48, "areas": areas}
                predicted, new = virtual.estimate_members(store, gauge, start, hours, now)
                base_rain, _, _ = virtual._rain_forcing(store, gauge, start, hours, now, True)
                rain, weather = rain_ensemble.fill(store, gauge, base_rain, start, now, True)
                records.append({"site": virtual.site(gauge), "baseline": old, "gefs": new,
                                "baseline_missing_by_week": [base_rain[a:a + 168].count(None) for a in (0, 168)],
                                "gefs_rain_mm_by_week": [np.quantile(rain[:, a:a + 168].sum(axis=1), [.1, .5, .9]).tolist() for a in (0, 168)],
                                "mean_runoff_peak_m3s": float(predicted.mean(axis=0).max()),
                                "baseline_runoff_peak_m3s": max(baseline), "weather_receipt": weather})
        finally:
            store.close()
    return {"schema": 1, "snapshot_sha256": hashlib.sha256(snapshot_path.read_bytes()).hexdigest(),
            "captured_at": now, "forecast_start": start, "hours": hours,
            "status": "coverage diagnostic; production forcing disabled; no skill claim",
            "availability_scope": "GEFS captured on compute; does not establish import on the live runner",
            "gefs_issue": cycle.issue, "gefs_complete_at": cycle.complete_at,
            "gefs_arrays_sha256": cycle.manifest["arrays_sha256"], "areas": records}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, required=True)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--region", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.write_text(json.dumps(run(args.snapshot, args.archive, args.region), indent=2, allow_nan=False) + "\n")
