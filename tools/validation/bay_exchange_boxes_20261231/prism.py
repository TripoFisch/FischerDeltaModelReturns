"""Limiting reversible storage in the previously projected local balance."""
from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np

from grid import DAY, HOUR, check, clock, cycle, db, save
from seal import (HIST_END, HIST_START, NAMES, earlier, extract, payload, raw_times, source,
                  stations, support)
from supply import station_history, unpack
from transport import advance, exchange, lunar


METHODS = ("hold", "repeat", "projected", "prior_mean", "last", "anchored_hold",
           "anchored_repeat", "supply", "recent_first", "net_return",
           "adjusted_recent", "adjusted_net")


def integrate(initial, volume, inflow, outflow, donor, net=False):
    """A mixed inner pool plus ordered parcels stored on the tidal flat."""
    a, b = inflow.copy(), outflow.copy()
    if net:
        cancellation = np.minimum(a[:, 0], b[:, 0])
        a[:, 0] -= cancellation
        b[:, 0] -= cancellation
    core, deep = initial.copy()
    core_size = volume[0, 0]
    stack, stored = [], 0.
    inventory = np.zeros_like(core)
    low = np.minimum(initial.min(axis=0), donor.min(axis=(0, 1)))
    high = np.maximum(initial.max(axis=0), donor.max(axis=(0, 1)))
    result = []
    retained = budget = returned = 0.
    for i, ((into, outer, import_c), (away, drain, export_c)) in enumerate(zip(a, b)):
        left, right = volume[i], volume[i+1]
        start = inventory+core_size*core+left[1]*deep
        change = right[0]-left[0]
        coast, sea = donor[i]
        deposit = max(change, 0.)
        share = deposit/(into+outer) if deposit else 0.
        check(share <= 1.+1.e-9, "insufficient gain")
        # Recede from the most recent deposit first. No future low-water mark is needed.
        need = max(-change, 0.)
        release = np.zeros_like(core)
        removed = 0.
        while need > 0 and stack:
            available, quality = stack.pop()
            piece = min(available, need)
            release += piece*quality
            removed += piece
            need -= piece
            if available > piece:
                stack.append((available-piece, quality))
        returned += removed
        stored -= removed
        inventory -= release
        if not stack:
            check(abs(stored) < 1.e-6 and np.max(np.abs(inventory)) < 1.e-4, "lost parcel")
            stored, inventory = 0., np.zeros_like(core)
        capacity = core_size-need
        check(capacity > 0, "empty core")
        from_core = 1.-removed/(away+drain) if removed else 1.
        to_core = 1.-share
        ratio = away/(away+drain) if removed else 0.
        # Channel outflow includes water deposited in the storage stack.
        m = capacity+(away+drain)*from_core
        n = right[1]+into+export_c
        p, q = to_core*into, from_core*away
        x = core*core_size + to_core*outer*coast
        y = deep*left[1] + import_c*sea + ratio*release
        denom = m*n-p*q
        check(denom > 0, "balance singularity")
        core, deep = (n*x+p*y)/denom, (q*x+m*y)/denom
        core_size = capacity
        if deposit:
            cargo = (into*deep+outer*coast)/(into+outer)
            stack.append((deposit, cargo))
            stored += deposit
            inventory += deposit*cargo
        retained = max(retained, stored/right[0])
        finish = inventory+core_size*core+right[1]*deep
        external = import_c*sea + outer*coast - export_c*deep - drain*from_core*core
        external -= (1.-ratio)*release
        residual = np.max(np.abs(finish-start-external)/np.maximum(1., abs(start)+abs(finish)))
        water = abs(right[0]-core_size-stored)/right[0]
        budget = max(budget, float(residual), float(water))
        check(budget < 1.e-9, "reversible budget")
        result.append(np.stack([(inventory+core_size*core)/right[0], deep]))
    output = np.stack(result)
    check(np.isfinite(output).all() and (output >= low-1.e-9).all() and
          (output <= high+1.e-9).all(), "reversible bound")
    return output, dict(error=budget, peak_store=float(retained), return_m3=float(returned))


def lagged(conn, name, spec, anchor, values, t0, j):
    param, unit = (("water_temperature", "degC"), ("salinity", "psu"))[j]
    row = conn.execute(
        "SELECT b.state,r.published FROM baseline_snapshots b JOIN publication_receipts r "
        "USING(cycle,kind) JOIN points p ON p.id=b.point WHERE b.kind='live' AND p.reach='bay' "
        "AND p.source=? AND p.site=? AND p.parameter=? AND p.relation IS NULL AND r.published<? "
        "AND r.published>=? ORDER BY r.published DESC,b.cycle DESC,p.id DESC LIMIT 1",
        (spec["source"], name, param, anchor, anchor-DAY)).fetchone()
    if row is None:
        return None, "absent"
    times, obs = unpack(json.loads(row[0]), row[1], anchor, unit)
    _, ix = np.unique(times//HOUR, return_index=True)
    if not len(ix):
        return None, "no_data"
    last = times[ix[-1]]//HOUR
    selected = ix[times[ix]//HOUR >= last-24]
    t, observations = times[selected], obs[selected]
    if len(t) < 12 or t[-1]-t[0] < 16*HOUR:
        return None, "short"
    if anchor-t[-1] > 72*HOUR or t[0] < t0:
        return None, "lag"
    check(t[-1] <= row[1] < anchor and t[-1] <= t0+HOUR*(len(values)-1), "bad clock")
    earlier = np.interp(t, t0+HOUR*np.arange(len(values)), values)
    if j == 1 and min(earlier.mean(), observations.mean()) <= 0:
        return None, "nonpositive"
    return dict(n=len(t), latest=float(observations[-1]), mean=float(observations.mean()),
                prior=float(earlier.mean()), published=row[1], t=int(t[-1])), "ok"


def run(archive, n):
    phase = np.arange(n+1)
    size = lunar(archive["volume"], phase)
    a, b, _ = exchange(size, lunar(archive["section"], phase), lunar(archive["transport"], phase))
    origin = archive["box"][-1]
    edge = lunar(archive["donor"], phase)
    donor = .5*(edge[1:]+edge[:-1])
    reference, _ = advance(origin, size, a[:, 2:], b[:, 2:], donor)
    ordinary, stored = integrate(origin, size, a[:, 2], b[:, 2], donor)
    net, reduced = integrate(origin, size, a[:, 2], b[:, 2], donor, True)
    return reference[:, 0], ordinary, net, dict(stored=stored, reduced=reduced)


def simulations(base, reach, links, report):
    gauges = [(s, p) for s, p in support(reach, links) if p.radius == 5000]
    counters = report["input_status"] = Counter()
    ledger = db(base.parent/"scoring219/ledger/sf-bay-delta.sqlite")
    try:
        for t in range(clock("2026-12-19T00:00Z"), clock("2026-12-29T00:00Z")+1, DAY):
            t0 = max(HIST_START, t-98*HOUR)
            motion = earlier(base, reach, t0, t)
            quality = source(reach, raw_times(t0, t))
            n = (HIST_END-t)//HOUR
            for site, patch in gauges:
                seq = extract(patch, motion, quality)
                past = {k:v[-26:] for k, v in seq.items()}
                raw, stored, net, audit = run(past, n)
                for mode in ("fresh", "delayed"):
                    inputs, forecast = {}, {}
                    for name in links[site]["fields"]:
                        j = NAMES.index(name)
                        trace = seq["box"][:, patch.gauge, j]
                        if mode == "fresh":
                            data, state = station_history(ledger, (site, links[site]), t, trace[-26:], j)
                        else:
                            data, state = lagged(ledger, site, links[site], t, trace, t0, j)
                        counters[f"{mode}_{name}_{state}"] += 1
                        if not data:
                            continue
                        inputs[name] = data
                        delta = data["mean"]-data["prior"] if j == 0 else 0.
                        scale = data["mean"]/data["prior"] if j == 1 else 1.
                        # Constant affine transforms commute with a conservative linear tracer step.
                        hold = np.full(n, past["node"][-1, j])
                        repeat = lunar(past["node"][:, j], np.arange(1, n+1))
                        ref = raw[:, patch.gauge, j]
                        x, y = stored[:, patch.gauge, j], net[:, patch.gauge, j]
                        preds = np.column_stack([hold, repeat, ref, np.full(n, data["mean"]),
                                                 np.full(n, data["latest"]), delta+scale*hold,
                                                 delta+scale*repeat, delta+scale*ref, x, y,
                                                 delta+scale*x, delta+scale*y])
                        check(preds.shape == (n, len(METHODS)), "method count")
                        forecast[name] = preds.tolist()
                    if inputs:
                        yield dict(case=mode, anchor=t, site=site, radius=5000, steps=n, input=inputs,
                                   forecast=forecast, audit=audit)
    finally:
        ledger.close()


def main(base, dest):
    reach, meta, _ = cycle(base)
    links = stations(base, clock(meta["cycle"]))
    record = dict(methods=METHODS)
    payload(simulations(base, reach, links, record), dest/"prism.jsonl.gz", record)
    save(dest/"prism.json", record)
    print(record)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:3]))
