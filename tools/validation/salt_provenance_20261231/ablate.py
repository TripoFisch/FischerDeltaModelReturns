"""Predict the registered salt ablations before opening a verification database."""
from collections import Counter
from contextlib import closing
from pathlib import Path
import argparse
import hashlib
import json
import sqlite3
import zlib

import numpy as np
from fdmr_runner import baselines, contest, ledger
from memory import generate, smooth, tidal
import predict
from predict import BAY, DAY, END, START


def location(row):
    return row["issue"], row["source"], row["site"], row["param"], row["reach"]


def replay(path, frozen, audit):
    """Future perturbation and truncation checks. Original databases are read only."""
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("PRAGMA temp_store=MEMORY")
        db.execute("CREATE TEMP TABLE obs(t,value)")
        db.execute("INSERT INTO obs VALUES (?,?)", (END, 1e12))

        def authorize(action, table, column, database, view):
            if action == sqlite3.SQLITE_READ and table == "obs":
                return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK

        db.set_authorizer(authorize)
        for until in (END, START + 16 * DAY - 1):
            db.execute("DROP VIEW IF EXISTS temp.cycles")
            db.execute(f"CREATE TEMP VIEW cycles AS SELECT * FROM main.cycles WHERE cycle<={until}")
            count = 0
            for row in predict.predict(db, BAY, Counter()):
                if row["param"] == "discharge":
                    continue
                if frozen[location(row)] != row:
                    raise ValueError("Changed forecast on restricted archive")
                count += 1
            assert count == sum(issue <= until for issue, *_ in frozen)
            audit["verified_before_" + str(until)] = count


def tamper(state, issue, recorded, pub):
    """Even if the block is rehashed, future or late-acquired observations must be rejected."""
    history = json.loads(zlib.decompress(bytes.fromhex(state["history_zlib_hex"])))
    last = history["rows"][-1][:]
    for index, invalid in ((0, issue + 1), (3, recorded + 1)):
        history["rows"][-1] = last[:]
        history["rows"][-1][index] = invalid
        raw = json.dumps(history).encode()
        fake = dict(state, history_zlib_hex=zlib.compress(raw).hex(), history_sha256=hashlib.sha256(raw).hexdigest())
        try:
            predict.archive(fake, issue, recorded, pub)
        except ValueError as exc:
            assert str(exc) == "History after issue or capture"
        else:
            raise AssertionError("Accepted late history row")


def cases(path, by_release, audit, all_issues, reference=None):
    with closing(contest._read_only(path)) as db:
        for issue, kind, recorded, pub, made in db.execute(
                "SELECT cycle,kind,recorded,published,made FROM cycles JOIN publication_receipts USING(cycle,kind) "
                "WHERE cycle>=? AND published<? AND kind IN ('live','live:ours') ORDER BY published, cycle",
                (START, END)):
            if all_issues and issue < START + 27 * DAY:
                continue
            index = ledger._made(made)
            assert index["timezone"] == "America/Los_Angeles" and ledger.stamp(index["now"]) == issue
            for pid, encoded, reach, source, site, param in db.execute(
                    "SELECT point,state,reach,source,site,parameter FROM baseline_snapshots b JOIN points p ON b.point=p.id "
                    "WHERE cycle=? AND kind=? AND parameter IN ('salinity','specific_conductance')", (issue, kind)):
                key = issue, source, site, param, reach
                if key not in by_release or (kind == "live:ours") != (reach == "delta"):
                    continue
                state = json.loads(encoded)
                row = by_release.pop(key)
                assert state["history_sha256"] == row["frozen"] and pub == row["pub"]
                t, y = predict.archive(state, issue, recorded, pub)
                if not audit["adversarial_rows_rejected"]:
                    tamper(state, issue, recorded, pub)
                    audit["adversarial_rows_rejected"] = 2
                raw = json.loads(zlib.decompress(bytes.fromhex(state["history_zlib_hex"])))["rows"]
                ts = np.array([r[0] for r in raw])
                got = np.array([r[-1] for r in raw])
                assert np.all(got <= recorded) and np.all(ts <= issue)
                nominal = got <= issue
                audit["captures"] += 1
                audit["history_rows_with_repeats"] += len(ts)
                audit["fetched_between_issue_and_capture"] += int((~nominal).sum())
                audit["captures_with_delayed_fetch"] += int(not nominal.all())
                audit["max_delay_s"] = max(audit["max_delay_s"], pub - issue)
                audit["max_age_s"] = max(audit["max_age_s"], int(issue - ts[-1]))
                early_t, early_y = ts[nominal], y[nominal]
                if reference:
                    early_t, early_y = reference(db, row, raw, audit)
                if not len(early_t) or issue - early_t[-1] > 21600 or not state["harmonic_coefficients"]:
                    audit["excludedNoSupport"] += 1
                    continue
                fit = baselines.fit_tide(early_t, early_y, issue)
                fit0 = baselines.fit_tide(ts, y, issue)
                if not fit or not fit0:
                    audit["excludedNoFit"] += 1
                    continue
                if not np.allclose(fit0[0], state["harmonic_coefficients"], atol=1e-8, rtol=1e-8):
                    raise ValueError("Archived harmonic fit is not reproducible")
                # Recover all issued samples, including the anchor and pre-publication targets.
                p = dict(db.execute("SELECT t,value FROM predictions WHERE cycle=? AND kind=? AND point=? "
                                    "AND t>=? AND t<=? ORDER BY t", (issue, kind, pid, issue, pub + 14 * DAY)))
                times = [x for x in p if x <= pub or x in row["targets"]]
                h = (np.array(times) - issue) / 3600
                future = np.array(times) > pub
                assert list(np.array(times)[future]) == row["targets"]
                q = np.array([p[x] for x in times])
                observed = row["forecast"]
                predictions, _ = generate("salt", state, t, y, h, q)
                if not np.allclose(predictions["phase"][future], observed["phase"], rtol=0, atol=1e-10):
                    raise ValueError("Forecast controls have changed")
                strict = dict(state, harmonic_coefficients=fit[0].tolist())
                strict_predictions, _ = generate("salt", strict, (early_t - issue) / 3600, early_y, h, q)
                tide = tidal(state, h)
                level = float(np.median((y - tidal(state, t))[t >= -25]))
                harmonic = float(state["harmonic_coefficients"][0]) + tide
                # Compute the trend-only signal before clipping negative concentration.
                native = smooth(h, q)
                gain = min(1, np.ptp(np.quantile(y, [.10, .90])) / max(1e-8, np.ptp(q)))
                trend = level + gain * (native - native[0])
                observed = {k: v for k, v in observed.items() if k in ("phase", "issued", "DSM2", "hold")}
                for name, series in dict(
                        nominal=strict_predictions["phase"], nominalHold=np.full_like(h, early_y[-1]),
                        tideOnly=level+tide, trendOnly=trend, level=np.full_like(h, level),
                        harmonic=harmonic, harmonicResidual=harmonic+float(state["harmonic_residual"])).items():
                    observed[name] = np.maximum(0, series[future]).tolist()
                row.update(forecast=observed, age=int(issue - ts[-1]), delay=pub - issue, pid=pid,
                           delayed=int((~nominal).sum()), kind=kind)
                yield row
    if by_release:
        raise ValueError("Missing input capture")


def fresh(path):
    """Retain all qualifying independent publications from final three days."""
    # Reuse the original eligibility code on one nominal time at a time.
    out = {}
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("PRAGMA temp_store=MEMORY")
        starts = list(db.execute("SELECT DISTINCT cycle FROM cycles WHERE cycle>=? AND cycle<?",
                                (START+27*DAY, END)))
        for (issue,) in starts:
            db.execute("DROP VIEW IF EXISTS temp.cycles")
            db.execute(f"CREATE TEMP VIEW cycles AS SELECT * FROM main.cycles WHERE cycle={int(issue)}")
            for row in predict.predict(db, BAY, Counter()):
                if row["param"] != "discharge":
                    out[location(row)] = row
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bay_ledger", type=Path)
    parser.add_argument("first_predictions", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    frozen = {}
    for line in args.first_predictions.read_text().splitlines():
        row = json.loads(line)
        if row["param"] != "discharge" and row["region"] == BAY:
            frozen[location(row)] = row
    audit = Counter()
    replay(args.bay_ledger, frozen, audit)
    with args.destination.open("x") as f:
        for k, data in (("daily", frozen), ("all", fresh(args.bay_ledger))):
            for row in cases(args.bay_ledger, data, audit, k == "all"):
                f.write(json.dumps(dict(row, selection=k), separators=(",", ":"), allow_nan=False)+"\n")
    print(audit)
    print(hashlib.sha256(args.destination.read_bytes()).hexdigest())
