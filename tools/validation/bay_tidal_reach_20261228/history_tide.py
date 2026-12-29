"""Recreate 72 hours of matched history on the exact archived water."""

import pickle
import sqlite3
import sys
from collections import Counter
from contextlib import closing
from pathlib import Path

import numpy as np
from fdmr_plugins.dsm2 import shadow_transport
from warm import check, driver, means

from replay_tide import HERE, frozen, qd, save


def history(pkg, case):
    signature = check(pkg)
    run = pkg / ("20261119T1200Z-asof" if case == "nov19" else "run")
    main = run / "qual_ec.inp"
    st, _ = frozen(case)
    w, src, g, i, last, tr, t, given, held, prior, past = st
    with Path("bridge.cache").open("rb") as fp:
        base, joins, digest = pickle.load(fp)
    tq, zero = qd.qual_start(main)
    begin = qd.record_of(base, tq)
    first = qd.record_of(base, int(t[0]))
    dates = base.t0 + np.arange(first + 1, dtype=np.int64) * base.dt
    forc = qd.sources(main, base, dates, str(pkg / "runtime/dsstool"))
    _, _, warm, _ = qd.run(
        driver.output.tidefile(run), forc, base, begin, first, [], zero, every=first + 1
    )
    block, _ = shadow_transport.transfer(base, warm, g, w, joins)
    assert driver.state_digest(block) == digest
    matrix = np.full((865, len(g.channel_ids)), np.nan)

    def collect(j, q, *_):
        if j >= i - 864:
            matrix[j - i + 864] = means(q)

    _, _, finish, _ = qd.run(
        w, src, g, 0, i, [], every=last + 1, start=block, tally=collect
    )
    assert driver.state_digest(tr) == driver.state_digest(finish)
    np.testing.assert_array_equal(matrix[-301:], prior)
    a = driver.a
    cfg = a.settings(driver.delta.load(pkg / "region"))
    ge, he = [a.points(cfg[key], g, main)[1] for key in ["stations", "held_out"]]
    info = {}
    uri = (pkg / "gauges.sqlite").as_uri() + "?mode=ro&immutable=1"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        values = a.observed(driver.Readings(db), ge, g, last, through=int(t[i]))[
            i - 864 : i + 1
        ]
        np.testing.assert_array_equal(values[-301:], past)
        for (name, j, x), e in zip(given + held, ge + he, strict=True):
            query = """select t,value,qualifier,fetched_at from obs join series on id=series_id
            where source=? and site=? and parameter=? and t>? and t<=? order by t"""

            def rows(lo, hi, e=e, query=query):
                return db.execute(
                    query, (e["source"], e["site"], e["parameter"], int(lo), int(hi))
                ).fetchall()

            obs = rows(t[i], t[-1])
            prev = rows(t[i - 864], t[i])
            info[name] = {
                "source": e["source"],
                "site": e["site"],
                "channel": g.channel_ids[j],
                "x": x,
                "qualifiers": dict(Counter(str(v[2]) for v in obs)),
                "missing_values": sum(v[1] is None for v in obs),
                "prior_rows": len(prev),
                "archived_after_issue": sum(v[3] > t[i] for v in prev),
            }
    assert check(pkg) == signature
    save(case + "-flags.json", info)
    keys = [90, 117, 229]
    kp = [g.channel_ids.index(ch) for ch in keys]
    jp = [[s[1] for s in given].index(k) for k in kp]
    np.savez_compressed(
        HERE / (case + "-past.npz"),
        keys=keys,
        t=t[i - 864 : i + 1],
        obs=values[:, jp],
        model=matrix[:, kp],
    )
    print(case, len(info), keys, signature[:9])


if __name__ == "__main__":
    history(Path(sys.argv[1]), sys.argv[2])
