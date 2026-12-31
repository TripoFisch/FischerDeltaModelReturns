"""Earlier issued donor histories and alternative front phase propagation."""
from collections import Counter
import gzip
import json
from pathlib import Path
import sys
import time

import numpy as np

from fdmr_plugins.salinity import from_conductance
from tools.validation.bay_quality_inheritance_20261231.inherit import unpack
from grid import DAY, HOUR, check, cycle, db, digest, iso, save
from network import KINDS, Network, TIDE_FREQUENCIES, catalogue, measurements, tide
from origins import HIST_END, METHODS, NAMES, START, STOP, lunar, predict, raw_times, record, source


ALL = METHODS+("moving", "hybrid", "moving_residual", "hybrid_residual",
               "graph_loose", "excursion_loose")


def restore(ledger, sensor, kind, start):
    histories = []
    used = []
    salt = kind == "salinity" and sensor["convert"]
    unit = "uS/cm" if salt else ("psu" if kind == "salinity" else "degC")
    for param in sensor[kind]:
        row = ledger.execute(
            "SELECT b.state,r.published,c.recorded FROM baseline_snapshots b "
            "JOIN cycles c USING(cycle,kind) JOIN publication_receipts r USING(cycle,kind) "
            "JOIN points p ON p.id=b.point WHERE p.source=? AND p.site=? AND p.parameter=? "
            "AND p.relation IS NULL AND b.kind='live' AND r.published<? "
            "ORDER BY r.published DESC,c.cycle DESC,p.id DESC LIMIT 1",
            (sensor["source"], sensor["id"], param, start)).fetchone()
        if row is None:
            continue
        encoded, release, capture = row
        obj = json.loads(encoded)
        check(obj["captured_at"] == capture and capture <= release < start, "publication timing")
        times, data = unpack(obj, release, start, unit)
        check(np.all(times < start), "future input")
        keep = times % HOUR == 0
        if not keep.any():
            continue
        trial = np.full(14*24, np.nan)
        trial[((times[keep]-start)//HOUR)+14*24] = data[keep]
        histories.append(from_conductance(trial) if salt else trial)
        used.append(dict(param=param, hours=int(keep.sum()), published=release))
    if not histories:
        return None, []
    count = np.isfinite(histories).sum(axis=0)
    avg = np.divide(np.nansum(histories, axis=0), count, out=np.full_like(histories[0], np.nan),
                    where=count > 0)
    return tide(avg)[1], used


def relative(amplitude, point, use, tolerance, fallback):
    reference = np.exp(1j*(np.angle(amplitude[point])-np.angle(amplitude[use])))
    weak = np.minimum(np.abs(amplitude[point]), np.abs(amplitude[use])) < tolerance
    return np.where(weak, fallback, reference), int(weak.sum())


def moving(net, i, fits, params, steps, repeat, salt):
    result = predict(net, i, fits, params, steps, repeat)
    if result is None:
        return None
    point = net.transfer(i, np.array([v is not None for v in fits]))
    use, extend = point
    w = extend[i]
    bg, h, low, high = [np.array(v) for v in zip(*(fits[j] for j in use))]
    z, disp, _ = params
    by_level, _ = relative(z, i, use, .001, 1.)
    grad = net.slope@(extend@bg)
    move = -np.einsum("njk,nk->nj", disp, grad)
    by_disp, count = relative(move, i, use, .001, by_level)
    result["moving_fallback"] = count
    size = np.minimum(np.abs(move[i]), np.abs(move[use]))
    alpha = np.divide(size, size+np.abs(h), out=np.zeros_like(size), where=(size+np.abs(h)) > 0)
    hybrid = alpha*by_disp+(1.-alpha)*by_level
    basis = np.stack([w@(h*by_disp), w@(h*hybrid), w@h, w@h+move[i]-w@move[use]])
    raw = w@bg+np.real(np.exp(1j*steps[:, None]*TIDE_FREQUENCIES)@basis.T)
    residual = raw+(repeat[:, i]-repeat[:, use]@w)[:, None]
    linked = np.column_stack((raw[:, :2], residual[:, :2]))
    bounded = np.clip(linked, low.min(), high.max())
    loose = np.maximum(0., residual[:, 2:]) if salt else residual[:, 2:]
    result["pred"] = np.column_stack((result["pred"], bounded, loose)).tolist()
    result["clipped"].extend((bounded != linked).sum(0).tolist())
    result["clipped"].extend((loose != residual[:, 2:]).sum(0).tolist())
    return result


def replays(base, report):
    reach, _, _ = cycle(base)
    nodes, stations = catalogue(base, reach)
    network = Network(reach, nodes)
    receipts = report["extra"] = {}
    counters = report["n"] = Counter()
    conn = db(base/"mesh-history/store/fdmr.sqlite")
    ledger = db(base.parent/"scoring219/ledger/sf-bay-delta.sqlite")
    try:
        for start in range(START, STOP+1, DAY):
            active = receipts[iso(start)] = {}
            physical = network.physics(base, reach, start)
            raw = source(reach, raw_times(start-25*HOUR, start))[:, nodes, :]
            leads = np.arange(1, min((HIST_END-start)//HOUR, 48)+1)
            for kind in KINDS:
                donor = [None]*len(nodes)
                extra = {}
                for sensor in stations:
                    if sensor["check"]:
                        continue
                    j = sensor["index"]
                    v = measurements(conn, sensor, kind, start-14*DAY, start, HOUR, before=start)
                    _, donor[j] = tide(v)
                    if donor[j] is None:
                        replacement, cols = restore(ledger, sensor, kind, start)
                        if replacement is not None:
                            extra[j] = replacement
                            active[kind+"_"+sensor["id"]] = cols
                            counters[kind+"_donors_restored"] += 1
                context = lunar(raw[:, :, NAMES.index(kind)], leads)
                for key in ("original", "recovered"):
                    fits = donor.copy()
                    if key == "recovered":
                        for j, extra_fit in extra.items():
                            fits[j] = extra_fit
                    for point in range(len(nodes)):
                        def trial(values):
                            return moving(network, point, values, physical, leads*HOUR, context,
                                          kind == "salinity")
                        first = trial(fits)
                        changed = fits.copy()
                        changed[point] = (1.e9, np.array([1.e8j]*4), -1.e7, 1.e8)
                        second = trial(changed)
                        changed[point] = None
                        check(first == second == trial(changed), "the target changed its own input")
                        counters["sentinel_pairs"] += 1
                        if first is not None:
                            counters[kind+"_"+key] += 1
                            yield dict(mode=key, kind=kind, start=start, site=point, **first)
    finally:
        ledger.close()
        conn.close()


def main(base, dest):
    original = digest(dest/"series.jsonl.gz")
    path = dest/"enriched.jsonl.gz"
    receipt = dict(original=original, methods=ALL)
    with path.open("xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as output:
        for row in replays(base, receipt):
            record(output, row)
    receipt.update(sealed=iso(time.time()), digest=digest(path))
    save(dest/"recovered.json", receipt)
    print(receipt["n"], receipt["digest"])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:3]))
