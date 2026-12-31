"""An older background when tide timing still comes from fresh Bay donors."""
from contextlib import closing
import gzip
import json
from pathlib import Path
import sys
import time

import numpy as np

from coupled import Joined, TEST, earlier_sites, history
from grid import DAY, HOUR, check, cycle, db, digest, iso, save
from network import Network, TIDE_FREQUENCIES, catalogue, measurements, tide
from origins import START, STOP, NAMES, raw_times, record, source
from recovery import relative, restore
from transport import PERIOD

LATER = TEST+("slow", "shoal", "decay", "renew")


def lunar_mean(values):
    check(len(values) == 26 and np.isfinite(values).all(), "past lunar samples")
    times = np.arange(-25, 1, dtype=float)
    times[0] = -PERIOD
    z = values.copy()
    z[0] += (25-PERIOD)*(z[1]-z[0])
    return np.diff(times) @ (z[:-1]+z[1:]) / (2*PERIOD)


def tide_and_memory(net, model, point, fits, fields, local, leads):
    active = np.array([v is not None for v in fits])
    near, plain = net.transfer(point, active[:len(net.nodes)])
    ids, matrix = model.transfer(point, active)
    check(point not in near and point not in ids, "withheld station")
    mean, _, lo, hi = [np.array(v) for v in zip(*(fits[i] for i in ids))]
    weight = matrix[point]
    near_w = plain[point]
    level, _, residence = fields
    phase = relative(level, point, near, .001, 1.)[0]
    harmonic = np.stack([fits[i][1] for i in near])
    amplitude = near_w@(harmonic*phase)
    y = weight@mean + np.real(np.exp(1j*leads[:, None]*TIDE_FREQUENCIES)@amplitude)
    response = np.zeros((len(y), 4))
    shape = net.geometry[point]
    if shape["usable"] and shape["class_at_site"] == 0:
        response[:, 1] = 1.
        t = residence[point]
        if np.isfinite(t):
            response[:, 2] = np.exp(-leads/t)
            response[:, 3] = t/(t+HOUR*PERIOD)
    offset = local[point]-near_w@local[near]
    proposed = y[:, None]+offset*response
    result = np.clip(proposed, lo.min(), hi.max())
    check(np.isfinite(result).all(), "numerical error")
    return dict(pred=result.tolist(), clipped=(proposed != result).sum(0).tolist(),
                supply=float(weight[ids >= len(net.nodes)].sum()), anomaly=float(offset))


def controls(dest):
    receipt = json.loads((dest/"coupled.json").read_bytes())
    path = dest/"combined.jsonl.gz"
    check(receipt["digest"] == digest(path), "joined digest")
    with gzip.open(path) as stream:
        data = {(r["site"], r["start"]):r for r in map(json.loads, stream)}
    return data, receipt


def forecast(base, dest, status):
    known, earlier = controls(dest)
    reach, meta, _ = cycle(base)
    nodes, stations = catalogue(base, reach)
    net = Network(reach, nodes)
    status.update(parent=earlier["digest"], methods=LATER, starts={}, sentinels=0)
    with closing(db(base/"mesh-history/store/fdmr.sqlite")) as conn, closing(
            db(base.parent/"scoring219/ledger/sf-bay-delta.sqlite")) as ledger:
        model = Joined(base/"native-cycle/versions/ours", reach, nodes, meta,
                       earlier_sites(ledger, stations), .5)
        check(model.entry == earlier["geometry"]["stations"], "network changed")
        for start in range(START, STOP+1, DAY):
            fields = net.physics(base, reach, start)
            local = lunar_mean(source(reach, raw_times(start-25*HOUR, start))
                               [:, nodes, NAMES.index("salinity")])
            fits = [None]*len(nodes)
            for s in stations:
                if s["check"]:
                    continue
                v = measurements(conn, s, "salinity", start-14*DAY, start, HOUR, before=start)
                fits[s["index"]] = tide(v)[1] or restore(ledger, s, "salinity", start)[0]
            added = status["starts"][iso(start)] = []
            for entry in model.entry:
                fit = None
                if entry["connected"]:
                    name = entry["site"]
                    fit, record_used = history(ledger, name, entry["element"], start, background=True)
                    strict = earlier["starts"][iso(start)][name]
                    if record_used["reason"] == "older_mean":
                        check({**record_used, "reason":"age"} == strict and not fit[1].any(),
                              "late donor wave")
                        added.append(name)
                    else:
                        check(record_used == strict, "unexpected prior clock change")
                fits.append(fit)
            for i in range(len(nodes)):
                control = known[i, start]
                leads = np.arange(1, len(control["pred"])+1)*HOUR

                def trial(data):
                    return tide_and_memory(net, model, i, data, fields, local, leads)

                extra = trial(fits)
                changed = fits.copy()
                changed[i] = None
                check(trial(changed) == extra, "changed target status")
                changed[i] = (1.e8, np.array([1.e9j]*4), -1.e6, 1.e6)
                check(trial(changed) == extra, "changed target value")
                status["sentinels"] += 1
                if not added:
                    check(np.max(np.abs(np.array(control["pred"])[:, TEST.index("background_50")]
                                        -np.array(extra["pred"])[:, 0])) < 1.e-8, "new baseline")
                yield {**control,
                       "pred":np.column_stack([control["pred"], extra["pred"]]).tolist(),
                       "clipped":control["clipped"]+extra["clipped"],
                       "slow_supply":extra["supply"], "anomaly":extra["anomaly"]}


def seal(base, dest):
    path = dest/"slow.jsonl.gz"
    receipt = {}
    with path.open("xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as out:
        for row in forecast(base, dest, receipt):
            record(out, row)
    receipt.update(sealed=iso(time.time()), digest=digest(path))
    save(dest/"clocks.json", receipt)
    print(receipt["digest"], receipt["sentinels"])


if __name__ == "__main__":
    seal(*map(Path, sys.argv[1:3]))
