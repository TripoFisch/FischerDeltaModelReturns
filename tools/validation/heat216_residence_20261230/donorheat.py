"""Carry an independent measurement update on its own physical water volume."""

import os
from contextlib import closing
from functools import lru_cache
from pathlib import Path

import numpy as np
from fdmr_plugins.river_routing import heat
from memory import oq
from pondchannels import (
    ARCHIVE,
    THERMAL,
    assess,
    connect,
    digest,
    get,
    points,
    stations,
)

MODES = ("donorheat", "uniformreach", "nearpoint")


@lru_cache(maxsize=1)
def geometry(source):
    lines, _ = points(source)
    return lines, stations()[0]


def registry(cfg, g):
    probes = [s for s in cfg["assimilation"]["stations"] if s["source"] == "cdec"]
    ids = [s["channel"] for s in probes]
    cols = {
        "names": [s["site"] for s in probes],
        "channel_ids": ids,
        "length_m": [float(g.net.length[g.channel_ids.index(i)]) for i in ids],
        "position_m": [s["distance"] * 0.3048 for s in probes],
    }
    locations = assess(cols, *geometry(Path(os.environ["OPTICS_MAP"])))
    targets = {s["channel"] for s in cfg["temp_checks"]}
    return {
        s["site"]: s
        for s in probes
        if locations[s["site"]]["eligible"] and s["channel"] not in targets
    }, sorted(targets)


def measurements(probes, issue, delay=0, hourly=False):
    gauge = Path(os.environ["REF"])
    assert digest(gauge) == ARCHIVE
    source = {}
    log = {}
    with closing(connect(gauge)) as db:
        for s, spec in probes.items():
            records, _ = get(db, s, THERMAL, issue - 90000 + 900, issue - delay)
            latest = None if not records else int(issue - max(records))
            span = 0 if not records else int(max(records) - min(records))
            log[s] = {
                "n": len(records),
                "span": span,
                "lag": latest,
                "channel": spec["channel"],
            }
            bins = {(issue - t) // 3600 for t in records}
            log[s]["hours"] = len(bins)
            enough = len(bins) >= 20 if hourly else len(records) >= 48
            if enough and span >= 16 * 3600 and 0 <= latest <= 4 * 3600:
                assert max(records) <= issue - delay and all(
                    int(t) % 900 == 0 for t in records
                )
                source[s] = records
    return source, log


def stats(data):
    mean = float(np.mean(data))
    ms = float(np.mean(np.square(data)))
    weight = min(1.0, mean * mean / ms) if ms else 0.0
    return mean, weight


def aggregate(series, issue, values):
    assert len(values) == len(series)
    hours = (issue - np.array(sorted(series))) // 3600
    return np.array([np.mean(np.asarray(values)[hours == h]) for h in np.unique(hours)])


def innovation(values, mode):
    mean, q = stats(values)
    return mean if mode == "uniformreach" else mean * q


def openings(cfg, g, clock, at, delay=0, hourly=False):
    probes, original = registry(cfg, g)
    source, log = measurements(probes, int(clock[at]), delay, hourly)
    cells, missing = oq.sensors(g, [probes[s] for s in source], [], np.nan)
    assert not missing and len(cells) == len(source)
    spots = dict(zip(source, cells, strict=True))
    return log, original, source, spots


def prepare(air, cfg, g, w, sections, clock, at, mode, hourly=False, delay=0):
    assert mode in MODES
    log, original, source, spots = openings(cfg, g, clock, at, delay, hourly)
    ch = g.net.channel_of
    columns = {s: g.channel_ids.index(log[s]["channel"]) for s in source}
    observations = {s: [] for s in source}
    previous = air.step
    ledger = {}

    def apply(i, tr, geometry, flow, dt):
        previous(i, tr, geometry, flow, dt)
        if i <= at:
            if clock[at] - clock[i] >= 90000 or clock[i] % 900:
                return
            model = np.bincount(ch, tr.c * tr.v) / np.bincount(ch, tr.v)
            for s, record in source.items():
                if clock[i] in record:
                    observations[s].append(record[clock[i]] - model[columns[s]])
            return
        if i != at + 1:
            return
        assert not ledger and dt == 300
        num = np.zeros_like(tr.c)
        den = np.zeros_like(tr.c)
        for s, a in observations.items():
            assert len(a) == log[s]["n"]
            if hourly:
                a = aggregate(source[s], clock[at], a)
                assert len(a) == log[s]["hours"]
            delta = innovation(a, mode)
            if mode == "nearpoint":
                where = np.unique([spots[s].left, spots[s].right])
            else:
                where = np.flatnonzero(ch == columns[s])
            assert np.all(ch[where] == columns[s])
            num[where] += delta
            den[where] += 1
            log[s]["delta"] = delta
            log[s]["cells"] = len(where)
            log[s]["mean"], log[s]["consistency"] = stats(a)
        locations = np.flatnonzero(den > 0)
        assert bool(len(locations)) == bool(source) and not np.any(
            np.isin(ch[locations], [g.channel_ids.index(q) for q in original])
        )
        update = num[locations] / den[locations]
        volume = tr.v[locations]
        before = tr.c[locations]
        tr.c[locations] += update
        net = float(volume @ update)
        added = float(volume @ (tr.c[locations] - before))
        absolute = float(volume @ np.abs(update))
        air.transferred += added
        bounds = None
        if len(locations):
            lower = float(np.min(tr.c[locations]))
            upper = float(np.max(tr.c[locations]))
            assert -2 <= lower <= upper <= 45.0
            bounds = [lower, upper]
        ledger.update(
            steps=len(clock) - at - 1,
            original=original,
            registered=log,
            start_lag_s=int(clock[i] - clock[at]),
            cells=len(locations),
            volume=float(volume.sum()),
            source_J=net * heat.RHO_CP,
            inventory_J=added * heat.RHO_CP,
            gross_J=absolute * heat.RHO_CP,
            closure=abs(added - net) / max(1.0, absolute),
            bounds_C=bounds,
        )

    air.step = apply

    def summary():
        assert ledger["closure"] < 1e-7
        return ledger

    return air, summary
