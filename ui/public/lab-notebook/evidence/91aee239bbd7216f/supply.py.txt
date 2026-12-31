"""Prepublished station anchors and physically distinct tests of missing forcing."""
from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np

from grid import DAY, HOUR, check, clock, cycle, db, digest, save
from seal import HIST_END, NAMES, earlier, extract, payload, raw_times, source, stations, support
from transport import advance, exchange, lunar
from tools.validation.bay_quality_inheritance_20261231.inherit import unpack


TEMP = ("hold", "repeat", "projected", "prior_mean", "last", "anchored_hold",
        "anchored_repeat", "supply", "heat")
SALT = (*TEMP[:-1], "dilution")
HEAT = 4.18e6
MAX_FLUX = 1.e3


def station_history(conn, station, origin, tracer, field):
    name, spec = station
    param, unit = (("water_temperature", "degC"), ("salinity", "psu"))[field]
    record = conn.execute(
        "SELECT b.state,r.published FROM baseline_snapshots b JOIN publication_receipts r "
        "USING(cycle,kind) JOIN points p ON p.id=b.point WHERE b.kind='live' AND p.reach='bay' "
        "AND p.source=? AND p.site=? AND p.parameter=? AND p.relation IS NULL AND r.published<? "
        "AND r.published>=? ORDER BY r.published DESC,b.cycle DESC,p.id DESC LIMIT 1",
        (spec["source"], name, param, origin, origin-DAY)).fetchone()
    if record is None:
        return None, "absent"
    packed, published = record
    times, values = unpack(json.loads(packed), published, origin, unit)
    keep = times >= origin-25*HOUR
    times, values = times[keep], values[keep]
    indices = np.unique(times//HOUR, return_index=True)[1]
    times, values = times[indices], values[indices]
    if len(times) < 12 or times[-1]-times[0] < 16*HOUR:
        return None, "coverage"
    if origin-times[-1] > 6*HOUR:
        return None, "age"
    check(times[-1] <= published < origin, "late station report")
    earlier_box = np.interp((times-origin)/HOUR, np.arange(-25., 1.), tracer)
    predicted, actual = earlier_box.mean(), values.mean()
    if field == 1 and min(predicted, actual) <= 0:
        return None, "nonpositive"
    return dict(n=len(times), latest=float(values[-1]), mean=float(actual), prior=float(predicted),
                published=published, t=int(times[-1])), "ok"


def heat_residual(seq, area):
    """Find the signed energy missing from the prior 24 hourly advection budgets."""
    v = seq["volume"]
    inward, outward, _ = exchange(v, seq["section"], seq["transport"])
    a, b = inward[:, 2, :], outward[:, 2, :]
    temp = seq["box"][:, :, 0]
    outside = seq["donor"][:, :, 0]
    donor = .5*(outside[1:]+outside[:-1])
    check(np.isfinite(donor).all(), "empty heat section")
    need = np.diff(v*temp, axis=0) - a[:, 1:]*donor + b[:, 1:]*temp[1:]
    internal = a[:, 0]*temp[1:, 1]-b[:, 0]*temp[1:, 0]
    need[:, 0] -= internal
    need[:, 1] += internal
    rate = need[-24:]*HEAT/(HOUR*area)
    daily = rate-rate.mean(axis=0)
    audit = dict(rate_mean=rate.mean(axis=0).tolist(),
                 excessive=int(np.sum(np.abs(daily) > MAX_FLUX)),
                 peak=float(np.max(np.abs(daily))))
    heat = np.clip(daily, -MAX_FLUX, MAX_FLUX)*(HOUR*area)/HEAT
    return heat, audit


def stepper(initial, volume, inward, outward, donor, heat, limits):
    """Run source, heat, and the unmodified exchange, closing the residual energy term."""
    state = initial[:, :1].copy()
    low, high = limits
    result = []
    limits_used = 0
    relative = 0.
    correction = 0.
    for i in range(len(inward)):
        result_step, check_step = advance(state, volume[i:i+2], inward[i:i+1, 2:],
                                         outward[i:i+1, 2:], donor[i:i+1, :, :1])
        hydro = result_step[0, 0]
        requested = heat[i % 24]
        change = np.clip(requested, (low-hydro[:, 0])*volume[i+1],
                         (high-hydro[:, 0])*volume[i+1])
        next_state = hydro+change[:, None]/volume[i+1, :, None]
        check(np.min(next_state) >= low-1.e-9 and np.max(next_state) <= high+1.e-9, "thermal cap")
        discrepancy = np.max(np.abs(volume[i+1]*(next_state[:, 0]-hydro[:, 0])-change)
                             / np.maximum(1., volume[i+1]*np.abs(next_state[:, 0])))
        relative = max(relative, float(discrepancy), check_step["content_error"])
        limits_used += int((change != requested).sum())
        correction += float(change.sum())*HEAT
        state = next_state
        result.append(next_state[:, 0].copy())
    check(relative < 1.e-9, "heat closure")
    return np.stack(result), dict(energy_residual=relative, heat_bound=limits_used,
                                  energy_j=correction, heat_steps=2*len(result))


def alternatives(anchor, seq, n, info, patch):
    box = patch.gauge
    phase = np.arange(n+1)
    volume = lunar(seq["volume"], phase)
    a, b, budget = exchange(volume, lunar(seq["section"], phase), lunar(seq["transport"], phase))
    incoming = lunar(seq["donor"], phase)
    external = .5*(incoming[1:]+incoming[:-1])
    initial = seq["box"][-1]
    raw, evidence = advance(initial, volume, a[:, 2:], b[:, 2:], external)
    audits = {"raw":evidence, "water":budget["water_error"]}
    offset = np.zeros(2)
    fraction = np.ones(2)
    if "temperature" in info:
        x = info["temperature"]
        offset[0] = x["mean"]-x["prior"]
    if "salinity" in info:
        x = info["salinity"]
        fraction[1] = x["mean"]/x["prior"]
    corrected, audits["corrected"] = advance(initial*fraction+offset, volume, a[:, 2:], b[:, 2:],
                                               external*fraction+offset)
    extra = {}
    if "temperature" in info:
        area = np.bincount(patch.box, weights=patch.area)
        heat, flux = heat_residual(seq, area)
        envelope = np.concatenate([seq["box"][:, :, 0], seq["donor"][:, :, 0]])+offset[0]
        thermal, closure = stepper(initial+offset, volume, a, b, external+offset, heat,
                                   (envelope.min(), envelope.max()))
        audits["heat"] = dict(**flux, **closure)
        extra["temperature"] = thermal[:, box]
    if "salinity" in info:
        prior_a, prior_b, _ = exchange(seq["volume"], seq["section"], seq["transport"])
        through = prior_a[:, 2, 0] if box == 0 else prior_b[:, 2, 0]
        rate = (through+prior_a[:, 2, box+1]).mean()*max(0., 1/fraction[1]-1)
        inbound, outbound = a[:, 2:].copy(), b[:, 2:].copy()
        inbound[:, 0, box+1] += rate
        outbound[:, 0, box+1] += rate
        revised = external.copy()
        water = np.array([info.get("temperature", {}).get("mean", initial[box, 0]), 0.])
        adjusted_mass = external[:, box]*a[:, 2, box+1, None] + water*rate
        np.divide(adjusted_mass, inbound[:, 0, box+1, None], out=revised[:, box],
                  where=inbound[:, 0, box+1, None] > 0)
        diluted, audits["diluted"] = advance(initial, volume, inbound, outbound, revised)
        audits["fresh_m3s"] = float(rate/HOUR)
        audits["fresh_m3"] = float(rate*n)
        extra["salinity"] = diluted[:, 0, box, 1]
    out = {}
    for j, field in enumerate(NAMES):
        if field not in info:
            continue
        repeat = lunar(seq["node"], phase[1:])[:, j]
        held = np.full(n, seq["node"][-1, j])
        measures = info[field]
        out[field] = np.column_stack([held, repeat, raw[:, 0, box, j], np.full(n, measures["mean"]),
                                      np.full(n, measures["latest"]), held*fraction[j]+offset[j],
                                      repeat*fraction[j]+offset[j], corrected[:, 0, box, j],
                                      extra[field]]).tolist()
        count = len(TEMP) if j == 0 else len(SALT)
        check(np.shape(out[field]) == (n, count), "candidate width")
    return dict(anchor=anchor, steps=n, input=info, audit=audits, forecast=out)


def replays(base, reach, gauges, report):
    stations_used = [(k, p) for k, p in support(reach, gauges) if p.radius == 5000]
    counts = report["counts"] = Counter()
    ledger = db(base.parent/"scoring219/ledger/sf-bay-delta.sqlite")
    try:
        for anchor in range(clock("2026-12-19T00:00Z"), clock("2026-12-29T00:00Z")+1, DAY):
            flow = earlier(base, reach, anchor-26*HOUR, anchor)[1:]
            temp = source(reach, raw_times(anchor-25*HOUR, anchor))
            n = (HIST_END-anchor)//HOUR
            for name, patch in stations_used:
                window = extract(patch, flow, temp)
                info = {}
                for field in gauges[name]["fields"]:
                    series = window["box"][:, patch.gauge, NAMES.index(field)]
                    history, status = station_history(ledger, (name, gauges[name]), anchor,
                                                      series, NAMES.index(field))
                    counts[field+"_"+status] += 1
                    if history is not None:
                        info[field] = history
                if info:
                    trial = alternatives(anchor, window, n, info, patch)
                    yield dict(case="supply", site=name, radius=patch.radius, **trial)
    finally:
        ledger.close()


def main(base, dest):
    reach, meta, _ = cycle(base)
    gauges = stations(base, clock(meta["cycle"]))
    report = dict(temperature=TEMP, salinity=SALT, original=digest(dest/"history.jsonl.gz"))
    payload(replays(base, reach, gauges, report), dest/"supply.jsonl.gz", report)
    save(dest/"supply.json", report)
    print(report["counts"], report["sha256"])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:3]))
