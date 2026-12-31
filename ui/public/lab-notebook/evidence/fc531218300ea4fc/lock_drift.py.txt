"""No verification measurements are used to choose a channel or adjust a forecast."""

import argparse
import json
from collections import defaultdict
from contextlib import closing
from pathlib import Path

import numpy as np
from fdmr_runner import contest
from lock_salt import digest, dump
from motion_delta import consensus, displacement, persistence, release
from spread import channels, harmonic

PARENT = "833208ca1f8066bd00397a2abafb22f6cedc64aa9893bc1da1f2090a5e6218d9"
GEOMETRY = "c65808ddd88b848187f08294397b2fad94711f778a9eaede0eb8460f140e3eb4"


def locations(db, rows, geom):
    groups = defaultdict(dict)
    active = {}
    selection = {}
    for r in rows:
        if "hold" not in r["forecast"]:
            continue
        time = r["issue"]
        if time not in selection:
            selection[time] = defaultdict(list)
            for src, site, param, field, element, value in db.execute(
                "SELECT p.source,p.site,p.parameter,p.field,p.element,z.value"
                " FROM predictions z JOIN points p ON p.id=z.point"
                " WHERE z.kind='live:ours' AND z.cycle=? AND z.t=? AND p.reach='delta' AND p.relation IS NULL",
                (time, time),
            ):
                selection[time][src, site, param, field].append((element, value))
        site = r["site"]
        [(element, initial)] = selection[time][
            r["source"], site, r["param"], r["field"]
        ]
        assert initial == r["forecast"]["issued"][0] and element >= 0
        cid = geom["elements"][element]["id"]
        active[time, site] = cid
        tag = (time, r["pub"], r["release"], r["param"], tuple(r["targets"]))
        assert site not in groups[tag]
        groups[tag][site] = r
    return groups, active


def build(groups, active, geom):
    graph, _ = channels(geom, False)
    cache = {}
    for tag, offers in groups.items():
        time, _, _, param, targets = tag
        key = (
            tuple(sorted((s, active[time, s]) for s in offers))
            if param == "specific_conductance"
            else ()
        )
        if key not in cache:
            cache[key] = harmonic(graph, dict(key)) if key else {}
        weights = cache[key]
        hours = (np.asarray(targets) - time) / 3600.0
        motion = {
            s: displacement(hours, np.asarray(r["forecast"]["issued"]))
            for s, r in offers.items()
        }
        for s, r in offers.items():
            donors = weights.get(s, {})
            ratio = persistence(motion[s])
            agree = consensus(s, motion, donors)
            curves = release(hours, r["forecast"], r["combined"], ratio, agree)
            r["forecast"].update({k: v.tolist() for k, v in curves.items()})
            r.update(
                channel=active[time, s],
                donors=donors,
                pathEnd=float(ratio[-1]),
                agreeEnd=float(agree[-1]),
                motionEnd=float(motion[s][-1]),
            )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("archive", "ledger", "geometry", "dest"):
        p.add_argument(arg, type=Path)
    a = p.parse_args()
    assert digest(a.archive) == PARENT and digest(a.geometry) == GEOMETRY
    geom = json.loads(a.geometry.read_bytes())
    rows = [json.loads(line) for line in a.archive.open()]
    assert len(rows) == 875
    with closing(contest._read_only(a.ledger)) as db:
        groups, active = locations(db, rows, geom)
    build(groups, active, geom)
    for r in rows:
        assert ("hold" in r["forecast"]) == ("joint" in r["forecast"])
    audit = [
        {k: v for k, v in r.items() if k not in ("targets", "forecast")} for r in rows
    ]
    a.dest.mkdir()
    dump(a.dest / "forecast.jsonl", rows)
    dump(a.dest / "coverage.jsonl", audit)
    (a.dest / "coverage.json").write_text(json.dumps(audit, allow_nan=False) + "\n")
    seal = {
        "forecast": digest(a.dest / "forecast.jsonl"),
        "coverage": digest(a.dest / "coverage.jsonl"),
        "archive": PARENT,
        "geometry": GEOMETRY,
        "covered": len(active),
        "connected": sum(len(r.get("donors", {})) >= 2 for r in rows),
    }
    (a.dest / "seal.json").write_text(json.dumps(seal, indent=2) + "\n")
    print(seal)


if __name__ == "__main__":
    main()
