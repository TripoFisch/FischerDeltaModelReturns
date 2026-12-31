"""Freeze and assess alternate internal transports on one prospective issue."""
import argparse
import json
import os
from pathlib import Path
import time

import numpy as np

from audit import check_series, particle_velocity, verified_input
from closure import dot
from radar_proxy import predict
from shear import ARMS, Shear
from sources import carrier, digest
from trial import energy, scalar_metrics, streams


def save(path, values):
    with path.open("x", encoding="utf8") as output:
        json.dump(values, output, indent=2, sort_keys=True, allow_nan=False)
        output.write("\n")


def solve(p, source, fields, stored):
    method = Shear(p)
    psi = {name: np.zeros(fields.shape[:2]) for name in ARMS}
    metrics = {name: [] for name in ARMS}
    for k, row in enumerate(fields):
        depth = row[:, 2]
        h = depth[p.tri].mean(axis=1)
        volume = p.area*h
        salt = source["salinity"][k, p.nodes]
        s0 = (salt[p.tri]*depth[p.tri]).mean(axis=1) / h
        central = row[p.tri, :2].mean(axis=1)
        target = (stored["target"][k] - dot(central, stored["axis"]))[:, None]*stored["axis"]
        for arm, result in method.solve(depth, h[:, None]*target):
            psi[arm][k] = result
            flux, q = p.recover(result)
            budget = scalar_metrics(p, volume, flux, s0)
            mismatch = energy(target - q/h[:, None], volume, p.rest > 4.)
            metrics[arm].append(dict(**budget, **mismatch))
    return psi, metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for k in ("cycle", "shadow", "radar", "out"):
        parser.add_argument(k, type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    out = args.out
    save_input, reach, p, stored, fields = verified_input(args.cycle, args.shadow)
    times = stored["times"]
    _, _, source = carrier(args.cycle, times)
    for col, name in enumerate(("u", "v", "level")):
        baseline = source[name][:, p.nodes]
        if name == "level":
            baseline = baseline + p.bed
        np.testing.assert_array_equal(fields[:, :, col], baseline)
    psi, metrics = solve(p, source, fields, stored)
    print("Projection complete", flush=True)
    out.mkdir(parents=False, exist_ok=False)
    save(out/"hours.json", metrics)
    for name in ARMS:
        dest = out / name
        dest.mkdir()
        psi[name] = streams(p, psi[name], source, times, dest)
    preds = predict(reach, p, fields, {"original": fields[:, :, 3], **psi}, times, args.radar)
    save(out/"surface.json", preds)
    files = {path.relative_to(out).as_posix(): digest(path)
             for path in sorted(out.rglob("*")) if path.is_file()}
    code = ["audit.py", "support.py", "shear.py", "run_shear.py", "radar_proxy.py"]
    lock = dict(parent=digest(args.shadow/"receipt.json"), targets=len(times), first=int(times[0]),
                last=int(times[-1]), files=files, code={f: digest(Path(__file__).with_name(f)) for f in code},
                view_hours=len(preds["hours"]), supported=sum(h["available"] for h in preds["hours"]),
                spatial=preds["spatial"], saved_at=int(np.ceil(time.time())))
    save(out / "shear-receipt.json", lock)
    print("Saved", lock["saved_at"], "at", lock["spatial"], lock["supported"], flush=True)
    report = {}
    for arm in ARMS:
        sample = fields.copy()
        sample[:, :, 3] = psi[arm]
        result = check_series(p, sample, times)
        result["particle"] = particle_velocity(out / arm, p, times, sample)
        rows = metrics[arm]
        for key in ("relative_salt_leak", "salinity_excursion_psu", "substeps"):
            result[key] = max(x[key] for x in rows)
        for zone in ("deep", "shoal"):
            key = zone + "_mean_mismatch_m_s"
            result[key] = float(np.mean([x[zone] for x in rows]))
        report[arm] = result
        print(arm, {k: v for k, v in result.items() if k != "failure_times_utc_s"}, flush=True)
    save(out / "shear-results.json", report)


if __name__ == "__main__":
    main()
