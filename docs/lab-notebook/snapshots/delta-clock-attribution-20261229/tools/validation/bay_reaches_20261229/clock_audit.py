"""Check each original CDEC record and a common-mask synthetic time challenge."""

import sqlite3, json, os
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
import warm
from coupled import package, HIST
from clock_trial_bay import offset
from extract import pair_guide
from sherman import save, SCR
import replay_tide as rt
from region_review import read, csv_rows, pr, EMM, SHORT, BANDS


def audit(c):
    os.chdir(HIST / c)
    st, _ = rt.frozen(c)
    _, _, g, i, last, tr, clock, given, held, hist, values = st
    d = warm.driver
    s = d.a.settings(d.delta.load(package(c) / "region"))
    entries = s["stations"] + s["held_out"]
    assert [r["name"] for r in entries] == [q[0] for q in given + held]
    assert {r["source"] for r in entries} == {"cdec"}
    assert {r["parameter"] for r in entries} == {"specific_conductance"}
    conn = sqlite3.connect(
        (package(c) / "gauges.sqlite").as_uri() + "?mode=ro&immutable=1", uri=True
    )
    store = d.Readings(conn)
    y = d.a.observed(store, entries, g, last)
    t = clock[i]
    past = d.a.observed(store, s["stations"], g, last, through=t)
    np.testing.assert_array_equal(past[i - 300 : i + 1], values)
    assert np.isnan(past[i + 1 :]).all()
    with np.load(c + "-truth.npz") as z:
        np.testing.assert_array_equal(y, z["values"])
        np.testing.assert_array_equal(z["time"], clock)
    with np.load(rt.PRIOR / (c + "-observed.npz")) as z:
        times, names, observed, hold = (
            z["t"],
            z["names"].tolist(),
            z["actual"],
            z["hold"],
        )
    assert offset(t) == offset(times[-1])
    ids = [
        next(j for j, r in enumerate(entries) if k == r["site"] or k == r["name"])
        for k in names
    ]
    assert len(set(ids)) == 43
    records = []
    safehold = []
    for j, k in enumerate(ids):
        site = entries[k]["site"]
        obs, ref = pair_guide(clock, y[:, k], t, times)
        np.testing.assert_array_equal(obs, observed[:, j])
        np.testing.assert_equal(ref[0], hold[j])
        cut = np.where(clock <= t - 3600, y[:, k], np.nan)
        safehold.append(pair_guide(clock, cut, t, times)[1][0])
        unit = conn.execute(
            "select id,unit from series where source='cdec' and site=? and parameter='specific_conductance'",
            (site,),
        ).fetchone()
        row = dict(
            case=c,
            site=site,
            name=names[j],
            source="cdec",
            duration=entries[k]["duration"],
            unit=unit[1] if unit else None,
            excluded=k >= len(given),
            slot=k,
            n=int(np.isfinite(obs).sum()),
            hold=ref[0] if np.isfinite(ref[0]) else None,
            embargo=safehold[-1] if np.isfinite(safehold[-1]) else None,
        )
        if unit:
            count, dub, missing, bad, earliest, latest = conn.execute(
                "select count(*),count(*)-count(distinct t),count(*)-count(value),sum(t%300!=0),min(t),max(t) from obs where series_id=? and t between ? and ?",
                (unit[0], int(t - 90000), int(clock[-1])),
            ).fetchone()
            row.update(
                archived=count,
                duplicates=dub,
                missing=missing,
                off_grid=bad,
                first=earliest,
                last=latest,
            )
        else:
            row.update(
                archived=0, duplicates=0, missing=0, off_grid=0, first=None, last=None
            )
        records.append(row)
    conn.close()
    np.savez(SCR / (c + "-held-clock.npz"), hold=safehold, t=times)
    print(
        c,
        len(set(v["site"] for v in records)),
        [v["site"] for v in records if not v["unit"]],
        sum((v["off_grid"] or 0) for v in records),
        sum(v["hold"] != v["embargo"] for v in records),
    )
    return records


def shift(v, k):
    a = np.full_like(v, np.nan)
    if k == 0:
        return v.copy()
    if k > 0:
        a[k:] = v[:-k]
    else:
        a[:k] = v[-k:]
    return a


def evaluate(arms, label):
    names, pairs, proof = pr.qual.verify()
    assert len(proof) == 53
    rows = []
    for c in rt.CASES:
        with np.load(rt.PRIOR / (c + "-observed.npz")) as z:
            t, observed, sites, hold = (
                z["t"],
                z["actual"],
                z["names"].tolist(),
                z["hold"],
            )
        embargo = np.load(SCR / (c + "-held-clock.npz"))["hold"]
        if c in pairs:
            qt, qo, qd, qh, ids = pairs[c]
            np.testing.assert_array_equal(qt, t)
            np.testing.assert_array_equal(observed[:, ids], qo)
        x = {}
        for a in ["prior", *arms]:
            with read(c, a) as rec:
                np.testing.assert_array_equal(t, rec["t"])
                x[a] = rec["y"]
        hours = (t - t[0] + 900) / 3600
        move = offset(t[0]) // 900
        scenarios = {
            "json": observed,
            "earlier": shift(observed, -move),
            "later": shift(observed, move),
        }
        matched = np.all(np.isfinite(list(scenarios.values())), axis=0)
        for j, n in enumerate(sites):
            has = c in pairs and n in names
            if has:
                other = qd[:, names.index(n)]
                matched[:, j] &= np.isfinite(other)
            for band, (lo, hi) in dict(BANDS, five=(0, 120)).items():
                ok = (hours > lo) & (hours <= hi) & matched[:, j]
                cnt = int(ok.sum())
                for rule, v in scenarios.items():
                    y = v[ok, j]

                    def rm(a):
                        return (
                            np.mean((a - y) ** 2) ** 0.5
                            if cnt >= 24 and np.isfinite(a).all()
                            else None
                        )

                    r = dict(
                        case=c,
                        site=n,
                        clock=rule,
                        band=band,
                        excluded=2 <= j < 10,
                        n=cnt,
                        dropped=int(
                            (
                                np.isfinite(observed[:, j])
                                & (hours > lo)
                                & (hours <= hi)
                            ).sum()
                            - cnt
                        ),
                        qual=rm(other[ok]) if has else None,
                        hold=rm(hold[j]),
                        embargo=rm(embargo[j]),
                    )
                    for a, yy in x.items():
                        r[a] = rm(yy[ok, j])
                    rows.append(r)
    csv_rows(label + "-challenge", rows)
    stats = {}
    for band in ("whole", "five", "week2"):
        for rule in scenarios:
            sub = [
                r
                for r in rows
                if r["band"] == band and r["clock"] == rule and r["n"] >= 24
            ]
            g = stats[band + "-" + rule] = {}
            for a in x:
                col = "hold" if a == "prior" else "embargo"
                s = g[a] = dict(
                    n=len(sub),
                    avg=np.mean([r[a] for r in sub]),
                    hold_pairs=sum(r[col] is not None for r in sub),
                    hold_wins=sum(
                        int(r[a] < r[col]) for r in sub if r[col] is not None
                    ),
                )
                for n in (5, 7):
                    cases = [
                        r
                        for r in sub
                        if r["qual"] is not None
                        and r["site"] != EMM
                        and (
                            n == 7
                            or SHORT[r["site"]]
                            not in ("Port Chicago", "Prisoners Point")
                        )
                    ]
                    s[str(n)] = dict(
                        pairs=len(cases),
                        wins=sum(int(r[a] < r["qual"]) for r in cases),
                        mean=np.mean([r[a] for r in cases]),
                        qual=np.mean([r["qual"] for r in cases]),
                    )
                if band == "whole":
                    print(rule, a, s["n"], round(s["avg"], 2), s["hold_wins"], s["5"])
    save(label + "-sensitivity.json", stats)


if __name__ == "__main__":
    import sys

    if sys.argv[1] == "audit":
        csv_rows("station-clocks", [r for c in rt.CASES for r in audit(c)])
        evaluate([], "timing")
    else:
        evaluate(sys.argv[1:], "cutoff")
