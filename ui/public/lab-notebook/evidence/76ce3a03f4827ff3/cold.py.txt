"""Recreate the hidden start on identical archived forcing, then own water."""

import pickle
import sqlite3
from contextlib import closing
from pathlib import Path

import numpy as np
from fdmr_plugins.dsm2 import shadow_transport
from warm import driver, means, qd

from seed import install, tidal_mean


def anchors(pkg, g, p, tq):
    a = driver.a
    cfg = a.settings(driver.delta.load(pkg / "region"))
    given, chosen, _ = a.points(cfg["stations"], g, p)
    hold, safe, missing = a.points(cfg["held_out"], g, p)
    a.check_apart(given, chosen, hold, safe)
    assert len(hold) == 8 and not missing
    rows = []
    uri = (pkg / "gauges.sqlite").as_uri() + "?mode=ro&immutable=1"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        store = driver.Readings(db)
        for (name, k, x), e in zip(given, chosen, strict=True):
            assert e["parameter"] == "specific_conductance"
            readings = store.values(
                e["source"], e["site"], e["parameter"], tq - 90000, tq + 1
            )
            t = np.array([r.t for r in readings], dtype=int)
            y = np.array([r.value for r in readings], dtype=float)
            val = tidal_mean(t, y, tq)
            if val is not None:
                rows.append((name, k, x, val, int(t.max())))
    return rows


def load_seed(case, pkg, st, kind):
    directory = pkg / ("20261119T1200Z-asof" if case == "nov19" else "run")
    tf = driver.output.tidefile(directory)
    main = directory / "qual_ec.inp"
    water, src, g, issue, last, tr, clock, given, held, prior, obs = st
    with Path("bridge.cache").open("rb") as fp:
        base, joins, _ = pickle.load(fp)
    tq, zero = qd.qual_start(main)
    begin = qd.record_of(base, tq)
    first = qd.record_of(base, int(clock[0]))
    assert first > begin and clock[0] == base.t0 + first * base.dt
    records = anchors(pkg, base, main, tq)
    log = {"cold_at": tq, "zero": zero, "gauges": records, "first_own": int(clock[0])}
    if len(records) < 3 or zero != 0:
        log["skip"] = "insufficient cold-start support"
        return st, log
    dates = base.t0 + np.arange(first + 1, dtype=np.int64) * base.dt
    inputs = qd.sources(main, base, dates, str(pkg / "runtime/dsstool"))
    _, _, cold, _ = qd.run(tf, inputs, base, begin, begin, [], zero)
    log["isolated"] = install(cold, [(k, x, v) for name, k, x, v, _ in records], kind)
    log["initial_mass"] = cold.mass()
    _, _, warm, b = qd.run(
        tf, inputs, base, begin, first, [], every=first + 1, start=cold
    )
    log["warm_residual"] = abs(b["unaccounted"]) / max(b["mass_start"], b["in"])

    block, transfer = shadow_transport.transfer(base, warm, g, water, joins)
    log["transfer"] = transfer
    prior = np.full_like(prior, np.nan)

    def observe(i, q, *_):
        if i >= issue - 300:
            prior[i - issue + 300] = means(q)

    _, _, tr, b = qd.run(
        water, src, g, 0, issue, [], every=last + 1, start=block, tally=observe
    )
    log["issue_residual"] = abs(b["unaccounted"]) / b["mass_start"]
    assert np.isfinite(prior).all()
    assert (
        max(
            log["issue_residual"],
            log["warm_residual"],
            abs(transfer["unaccounted"]) / transfer["mass_start"],
        )
        < 1e-6
    )
    log["issue_mass"] = tr.mass()
    return (water, src, g, issue, last, tr, clock, given, held, prior, obs), log
