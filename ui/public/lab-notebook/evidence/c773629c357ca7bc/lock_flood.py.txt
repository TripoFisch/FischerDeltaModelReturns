"""Lock a corridor supplement without changing either existing forecast."""

import argparse
import json
import os
import time
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import lock_lasting
import numpy as np
from event_rules import flags
from fdmr_runner import contest
from flow_memory import train
from lock_regime import STATIONS
from regime import adjust, source, verify_path
from salinit import history
from seal_outlook import NOON, ORIGIN, PUB, SHA, STOP, UNITS, H, blob, need, prior, sha

HERE = Path(__file__).resolve().parent
PREVIOUS = "ed8a1e332feff9d451514ae600998064edea1b4c33b188d717a4311201f8c1bc"
EXTRA = ("steady", "memory", "envelope_steady", "envelope_memory")


def background(db, geom, original, supplement):
    full = []
    fn = lock_lasting.lasting

    def record(h, model, combined, joint):
        prediction = fn(h, model, combined, joint)
        full.append((np.rint(h * H).astype(np.int64) + ORIGIN, prediction))
        return prediction

    with patch.object(lock_lasting, "lasting", record):
        rows, _ = lock_lasting.extend(db, geom, original)
    need(
        supplement.read_bytes()
        == blob(
            {
                "issue": ORIGIN,
                "published": PUB,
                "after": NOON,
                "through": STOP,
                "rows": rows,
            }
        ),
        "previous supplement mismatch",
    )
    assets = {}
    for row, (ts, curve) in zip(rows, full, strict=True):
        site = row["site"]
        if site in STATIONS:
            need(
                geom["elements"][row["element"]]["id"] == STATIONS[site],
                "wrong channel",
            )
            need(np.array_equal(ts[ts > NOON], row["targets"]), "wrong clock")
            need(
                np.array_equal(curve[ts > NOON], row["forecasts"]["lasting"]),
                "wrong series",
            )
            assets[site] = row, ts, curve
    need(set(assets) == set(STATIONS), "missing forecast")
    return assets


def inputs(db, at, main):
    values = {}
    for param, field in (("discharge", "flow"), ("specific_conductance", "ec")):
        [(pid, element)] = db.execute(
            "SELECT id,element FROM points WHERE reach='delta' AND site='SDC' AND source='cdec' "
            "AND parameter=? AND field=? AND relation IS NULL",
            (param, field),
        ).fetchall()
        need(element == main["element"], "different flow and salt location")
        need(
            prior(db, "SDC", "cdec", param, field, element) is None,
            "no verified station history",
        )
        ts, x, n = history(
            db, ORIGIN, ORIGIN, ("SDC", "cdec", param, pid), UNITS[param]
        )
        need(n == len(ts) > 0 and max(ts) <= ORIGIN, "history after launch")
        values[param] = ts, x
        if param == "discharge":
            issued = db.execute(
                "SELECT t,value FROM predictions WHERE cycle=? AND kind='live:ours' AND point=? AND t BETWEEN ? AND ? ORDER BY t",
                (ORIGIN, pid, ORIGIN, int(at[-1])),
            ).fetchall()
            need(np.array_equal(at, [t for t, v in issued]), "incomplete flow support")
            q = np.asarray([v for t, v in issued])
    blocks, sign = train(*values["discharge"], *values["specific_conductance"], ORIGIN)
    h = (at - ORIGIN) / H
    signal = source(h, q, blocks, sign)
    rule = flags(h, q, blocks, sign)
    need(signal is not None and rule is not None, "invalid discharge signal")
    return signal, rule["envelope"], len(blocks)


def construct(db, geom, original, supplement):
    verify_path(geom)
    series = background(db, geom, original, supplement)
    main, clock, _ = series["SDC"]
    signal, guard, n = inputs(db, clock, main)
    report = []
    output = []
    for site, (row, t, baseline) in series.items():
        need(np.array_equal(t, clock), "different time axis")
        curves, _ = adjust((t - ORIGIN) / H, (PUB - ORIGIN) / H, baseline, signal, None)
        early = t <= PUB + 24 * H
        future = t > NOON
        f = row["forecasts"]
        for k in ("steady", "memory"):
            need(
                np.array_equal(curves[k][early], baseline[early]), "modified first day"
            )
            f[k] = curves[k][future].tolist()
            f["envelope_" + k] = f[k] if guard else f["lasting"]
        report.append(
            {
                "site": site,
                "targets": len(row["targets"]),
                "changes": {
                    k: int(
                        np.count_nonzero(np.abs(np.array(f[k]) - f["lasting"]) > 1.0e-8)
                    )
                    for k in EXTRA
                },
            }
        )
        output.append(row)
    return output, report, guard, n


def prepare(ledger, geometry, original, supplement, dest):
    need(PUB < int(time.time()) < NOON, "outside registration window")
    need(sha(ledger) == SHA and sha(geometry) == lock_lasting.GEOMETRY, "wrong inputs")
    need(
        sha(original) == lock_lasting.PRIOR and sha(supplement) == PREVIOUS,
        "wrong earlier forecast",
    )
    rec = json.loads((lock_lasting.HERE / "supplement.json").read_bytes())
    need(rec["forecast"] == PREVIOUS and PUB < rec["locked"] < NOON, "prior seal")
    with closing(contest._read_only(ledger)) as db:
        rows, sites, guard, n = construct(
            db, json.loads(geometry.read_bytes()), original, supplement
        )
    need(
        sha(ledger) == SHA
        and sha(supplement) == PREVIOUS
        and sha(original) == lock_lasting.PRIOR,
        "archive changed",
    )
    dest.mkdir(mode=0o700)
    p = dest / "predictions.json"
    with p.open("xb") as f:
        f.write(
            blob(
                {
                    "issue": ORIGIN,
                    "published": PUB,
                    "after": NOON,
                    "through": STOP,
                    "rows": rows,
                }
            )
        )
        f.flush()
        os.fsync(f.fileno())
    p.chmod(0o400)
    now = int(time.time())
    need(rec["locked"] < now < NOON, "late lock")
    seal = {
        "forecast": sha(p),
        "previous": PREVIOUS,
        "ledger": SHA,
        "geometry": lock_lasting.GEOMETRY,
        "locked": now,
        "issue": ORIGIN,
        "published": PUB,
        "after": NOON,
        "through": STOP,
        "within": guard,
        "blocks": n,
        "stations": sites,
        "sources": {
            k: sha(HERE / k) for k in ("lock_flood.py", "score_flood.py", "plan.md")
        },
    }
    with (dest / "flood.json").open("xb") as stream:
        stream.write(blob(seal))
    print(now, guard, n, sites, seal["forecast"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("ledger", "geometry", "original", "supplement", "dest"):
        p.add_argument(k, type=Path)
    a = p.parse_args()
    prepare(a.ledger, a.geometry, a.original, a.supplement, a.dest)
