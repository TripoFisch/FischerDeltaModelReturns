"""Freeze candidate forecasts using the verified issue and co-located inputs only."""

import argparse
import json
from collections import defaultdict
from contextlib import closing
from pathlib import Path

import numpy as np
from fdmr_runner import contest, ledger
from flow_memory import H, train
from lock_drift import GEOMETRY
from lock_salt import digest, dump
from predict import UNITS
from regime import NAMES, adjust, source, verify_path
from salinit import history
from score_flow import PIN

STATIONS = {"FPT": 414, "SRH": 417, "SDC": 421, "GSS": 366}


def hydrograph(db, r):
    if r is None or "lasting" not in r["forecast"]:
        return None
    issue = r["issue"]
    label = r["site"]
    [(rec, p, raw)] = db.execute(
        "SELECT recorded,published,made FROM cycles JOIN publication_receipts USING(cycle,kind) "
        "WHERE cycle=? AND kind='live:ours'",
        (issue,),
    ).fetchall()
    assert (
        issue <= rec <= r["pub"] == p and ledger._made(raw)["release"] == r["release"]
    )
    points = {
        p: pid
        for pid, p in db.execute(
            "SELECT id,parameter FROM points WHERE site=? AND source='cdec' "
            "AND relation IS NULL AND reach='delta' AND parameter IN ('discharge','specific_conductance')",
            (label,),
        )
    }
    pid = points["discharge"]
    tq, q, _ = history(db, issue, rec, (label, r["source"], "discharge", pid), "m3/s")
    tc, c, n = history(
        db,
        issue,
        rec,
        (label, r["source"], r["param"], points[r["param"]]),
        UNITS[r["param"]],
    )
    assert (
        len(tc) == r["samples"] and n == r["recovered"] and issue - tc[-1] == r["age"]
    )
    data = db.execute(
        "SELECT t,value FROM predictions WHERE cycle=? AND kind='live:ours' AND point=? AND t<=? ORDER BY t",
        (issue, pid, r["targets"][-1]),
    ).fetchall()
    assert r["targets"] == [t for t, _ in data]
    records, sign = train(tq, q, tc, c, issue)
    return source(
        (np.array(r["targets"]) - issue) / H,
        np.array([x for t, x in data]),
        records,
        sign,
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("prior", "geometry", "ledger", "dest"):
        p.add_argument(k, type=Path)
    a = p.parse_args()
    assert digest(a.prior) == PIN and digest(a.geometry) == GEOMETRY
    route = verify_path(json.loads(a.geometry.read_bytes()))
    rows = [json.loads(l) for l in a.prior.open()]
    launches = defaultdict(dict)
    for r in rows:
        if r["site"] in STATIONS:
            launches[r["issue"]][r["site"]] = r
        f = r["forecast"]
        if "lasting" in f:
            f.update(dict.fromkeys(NAMES, f["lasting"]))
    assert len(launches) == 35
    audit = []
    with closing(contest._read_only(a.ledger)) as db:
        for issue, points in launches.items():
            assert set(points) == set(STATIONS)
            parent = points["SDC"]
            signal = hydrograph(db, parent)
            branch = hydrograph(db, points["GSS"])
            for site, r in points.items():
                assert (
                    parent["targets"] == r["targets"]
                    and parent["pub"] == r["pub"]
                    and parent["release"] == r["release"]
                )
                f = r["forecast"]
                if "lasting" not in f:
                    continue
                assert r["channel"] == STATIONS[site]
                h = (np.array(r["targets"]) - issue) / H
                curves, report = adjust(
                    h,
                    (r["pub"] - issue) / H,
                    np.array(f["lasting"]),
                    signal,
                    branch if site == "GSS" else None,
                )
                f.update({k: v.tolist() for k, v in curves.items()})
                audit.append(
                    {
                        "site": site,
                        "issue": issue,
                        "block": r["block"],
                        "branch": branch is not None,
                        **report,
                    }
                )
    a.dest.mkdir(mode=0o700)
    dump(a.dest / "forecast.jsonl", rows)
    dump(a.dest / "coverage.jsonl", audit)
    seal = {
        "forecast": digest(a.dest / "forecast.jsonl"),
        "coverage": digest(a.dest / "coverage.jsonl"),
        "archive": PIN,
        "geometry": GEOMETRY,
        "path": route,
        "eligible": len(audit),
        "active": sum(r.get("support", 0) > 0 for r in audit),
    }
    (a.dest / "seal.json").write_text(json.dumps(seal, indent=2) + "\n")
    (a.dest / "coverage.json").write_text(json.dumps(audit, allow_nan=False) + "\n")
    print(seal)


if __name__ == "__main__":
    main()
