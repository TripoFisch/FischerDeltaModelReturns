"""How much water would a uniform rise over the sensor move across the modeled shoal?"""
from pathlib import Path
import sys

import numpy as np

from grid import RADII, HOUR, Patch, check, clock, cycle, save
from seal import HIST_END, earlier
from transport import lunar
from verification import observed_depth, sealed, sensors


def metrics(observed, predicted, low, high):
    check((low <= observed).all() and (high >= observed).all(), "invalid volume interval")
    fixed = (low > 0.) | (high < 0.)
    same = observed*predicted > 0.
    return dict(rmse_m3=float(np.sqrt(np.mean((predicted-observed)**2))),
                corr=float(np.corrcoef(observed, predicted)[0, 1]),
                within=int(np.sum((predicted >= low) & (predicted <= high))),
                nonzero=int(np.sum(observed != 0.)), same_sign=int(same.sum()),
                unambiguous=int(fixed.sum()), same_unambiguous=int((fixed & same).sum()))


def analysis(base, dest):
    historic, groups = sealed(dest, "history")
    reach, _, _ = cycle(base)
    t0 = clock("2026-12-19T00:00Z")
    gauge = historic["stations"]["SCQC1"]
    support = {}
    # Finish the volume trajectories first. No depth measurement enters them.
    for radius in RADII:
        patch = Patch.connected(reach.mesh, gauge["node"], radius)
        wet = {}
        for row in sorted(groups["archive", "SCQC1", radius], key=lambda r:r["anchor"]):
            anchor = row["anchor"]
            level = earlier(base, reach, anchor-26*HOUR, anchor)[1:, :, 0]
            volume = patch.volumes(patch.depth+level)[0][:, 0]
            hours = np.arange(1, row["steps"]+1)
            trial = lunar(volume, hours)
            check(np.allclose(row["forecast"]["level"],
                              lunar(patch.depth[patch.node]+level[:, patch.node], hours)),
                  "changed stage replay")
            for end, shift in zip(anchor+hours[1:]*HOUR, np.diff(trial)):
                wet.setdefault(end, shift)
        support[radius] = (patch, wet)
    level = earlier(base, reach, t0, HIST_END)[:, :, 0]
    records = sensors(base, {"SCQC1":gauge}, t0, HIST_END)
    depth, _ = observed_depth(base/"china219/SCQC1.ocean", records["SCQC1"])
    result = dict(sha256=historic["sha256"])
    for radius, (patch, shifts) in support.items():
        time = sorted(t for t in shifts if t in depth and t-HOUR in depth)
        j = (np.array(time)-t0)//HOUR
        change = np.round([depth[t]-depth[t-HOUR] for t in time], 1)
        starting = patch.depth+level[j-1]

        def volume(h):
            return patch.volumes(h)[0][:, 0]

        start = volume(starting)
        after = volume(patch.depth+level[j])
        inferred = [volume(starting+np.round(change+offset, 1)[:, None])-start
                    for offset in (-.1, 0., .1)]
        low, middle, high = inferred
        projected = np.array([shifts[t] for t in time])
        result[radius] = dict(n=len(j), mean_abs_m3=float(np.mean(abs(middle))),
                              static_rmse_m3=float(np.sqrt(np.mean(middle**2))),
                              repeated=metrics(middle, projected, low, high),
                              contemporary=metrics(middle, after-start, low, high))
    return result


if __name__ == "__main__":
    root, private = map(Path, sys.argv[1:3])
    result = analysis(root, private)
    save(private/"volume.json", result)
    print(result[5000])
