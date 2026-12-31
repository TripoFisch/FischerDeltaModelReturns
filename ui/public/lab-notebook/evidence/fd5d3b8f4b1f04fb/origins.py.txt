"""Forecast at a withheld node. The calculation has no access to verification readings."""
from collections import Counter
import gzip
import json
from pathlib import Path
import sys
import time

import numpy as np

from grid import DAY, HOUR, check, clock, cycle, db, digest, iso, save
from network import KINDS, Network, TIDE_FREQUENCIES, catalogue, measurements, tide
from seal import HIST_END, NAMES, raw_times, source
from transport import lunar


NAMES_DIRECT = ("mean", "graph", "phase", "excursion", "residence")
METHODS = ("source", *NAMES_DIRECT, *[name+"_residual" for name in NAMES_DIRECT])
START = clock("2026-12-19T00:00Z")
STOP = clock("2026-12-29T00:00Z")


def predict(net, point, fits, hydraulics, ts, repeat):
    active = np.array([row is not None for row in fits])
    support = net.transfer(point, active)
    if support is None:
        return None
    use, extend = support
    check(point not in use, "withheld node leaked")
    bg, harmonics, low, high = [np.array(col) for col in zip(*(fits[i] for i in use))]
    weights = extend[point]
    base = weights@bg
    basic = weights@harmonics
    # Complex coefficients use the exp(i omega t) convention throughout.
    sea, displacement, delay = hydraulics
    phase = np.exp(1j*(np.angle(sea[point])-np.angle(sea[use])))
    weak = (np.abs(sea[point]) < .001) | (np.abs(sea[use]) < .001)
    phase[weak] = 1.
    propagated = weights@(harmonics*phase)
    slope = net.slope@(extend@bg)
    local_change = -np.einsum("njk,nk->nj", displacement, slope)
    excursion = basic+local_change[point]-weights@local_change[use]
    transfer = np.ones_like(phase)
    eligible = np.isfinite(delay[point]) & np.isfinite(delay[use])
    if eligible.any():
        transfer[eligible] = ((1.+1j*delay[use[eligible], None]*TIDE_FREQUENCIES) /
                              (1.+1j*delay[point]*TIDE_FREQUENCIES))
    lagged = weights@(harmonics*phase*transfer)
    matrix = np.stack([np.zeros_like(basic), basic, propagated, excursion, lagged])
    y = base+np.real(np.exp(1j*ts[:, None]*TIDE_FREQUENCIES)@matrix.T)
    residual = y+(repeat[:, point]-repeat[:, use]@weights)[:, None]
    proposals = np.column_stack([y, residual])
    values = np.clip(proposals, low.min(), high.max())
    check(np.isfinite(values).all(), "invalid prediction")
    return dict(donors=use.tolist(), weights=weights.tolist(), phase_fallback=int(weak.sum()),
                storage_fallback=int((~eligible).sum()), clipped=(proposals != values).sum(0).tolist(),
                pred=np.column_stack([repeat[:, point], values]).tolist())


def record(f, row):
    f.write((json.dumps(row, separators=(",", ":"), allow_nan=False)+"\n").encode())


def generate(base, report):
    reach, meta, _ = cycle(base)
    nodes, specs = catalogue(base, reach)
    net = Network(reach, nodes)
    report.update(nodes=nodes.tolist(), stations=specs, mesh=net.report, patches=net.geometry,
                  input_cycle=meta["cycle"], support={}, methods=METHODS)
    station_nodes = {s["index"] for s in specs if not s["check"]}
    counts = report["n"] = Counter()
    check_indices = set(range(len(nodes)))-station_nodes
    conn = db(base/"mesh-history/store/fdmr.sqlite")
    try:
        for start in range(START, STOP+1, DAY):
            physical = net.physics(base, reach, start)
            quality = source(reach, raw_times(start-25*HOUR, start))[:, nodes, :]
            leads = np.arange(1, min((HIST_END-start)//HOUR, 48)+1)
            status = report["support"][iso(start)] = {
                "hours":len(leads), "residence_h":[None if not np.isfinite(f) else float(f/HOUR)
                                                   for f in physical[-1]]}
            for kind in KINDS:
                fits = [None]*len(nodes)
                cases = status[kind] = {}
                for sensor in specs:
                    if sensor["check"]:
                        continue
                    v = measurements(conn, sensor, kind, start-14*DAY, start, HOUR, before=start)
                    reason, fits[sensor["index"]] = tide(v)
                    counts[kind+"_"+reason] += 1
                    cases[sensor["id"]] = [reason, int(np.isfinite(v).sum())]
                context = lunar(quality[:, :, NAMES.index(kind)], leads)
                for target in range(len(nodes)):
                    def trial(fitted):
                        return predict(net, target, fitted, physical, leads*HOUR, context)
                    result = trial(fits)
                    # Make an unavailable gauge artificially valid or take a real donor away.
                    altered = fits.copy()
                    altered[target] = ((1.e6, np.array([9.e5j]*4), -1.e9, 1.e9)
                                       if fits[target] is None else None)
                    check(trial(altered) == result, "withheld station affected its own forecast")
                    counts["sentinels"] += 1
                    if result is None:
                        counts[kind+"_unsupported"] += 1
                        continue
                    check(not check_indices.intersection(result["donors"]), "independent station used")
                    counts[kind+"_issued"] += 1
                    yield dict(kind=kind, start=start, site=target, **result)
    finally:
        conn.close()


def seal(base, dest):
    report = {}
    file = dest/"series.jsonl.gz"
    with file.open("xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as output:
        for row in generate(base, report):
            record(output, row)
    report.update(sealed=iso(time.time()), digest=digest(file))
    save(dest/"receipt.json", report)
    return report


if __name__ == "__main__":
    summary = seal(*map(Path, sys.argv[1:3]))
    print(summary["n"], summary["digest"])
