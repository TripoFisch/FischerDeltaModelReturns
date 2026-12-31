"""Only archived measurements known at the start and the original paired flow issue."""

import argparse
import json
from contextlib import closing
from pathlib import Path

import numpy as np
from fdmr_runner import contest, ledger
from flow_memory import NAMES, predict
from lock_salt import digest, dump
from predict import UNITS
from salinit import history
from score_context import PIN


def assess(db, r):
    issue = r["issue"]
    pub = r["pub"]
    label = r["site"]
    [(rec, p, raw)] = db.execute(
        "SELECT recorded,published,made FROM cycles JOIN publication_receipts USING(cycle,kind) "
        "WHERE cycle=? AND kind='live:ours'",
        (issue,),
    ).fetchall()
    assert issue <= rec <= pub == p and ledger._made(raw)["release"] == r["release"]
    points = {
        param: pid
        for pid, param in db.execute(
            "SELECT id,parameter FROM points WHERE source='cdec' AND site=? AND reach='delta' "
            "AND relation IS NULL AND parameter IN ('discharge','specific_conductance')",
            (label,),
        )
    }
    if "discharge" not in points or r["source"] != "cdec":
        return None
    pid = points["discharge"]
    flows = db.execute(
        "SELECT t,value FROM predictions WHERE cycle=? AND point=? AND kind='live:ours' ORDER BY t",
        (issue, pid),
    ).fetchall()
    if not flows:
        return None
    # Some flow records carry additional values after the last salt target.
    # Stop at the common end. Missing or different clocks inside it are errors.
    flows = [(t, v) for t, v in flows if t <= r["targets"][-1]]
    assert r["targets"] == [t for t, _ in flows]
    result = {
        "site": label,
        "issue": issue,
        "block": r["block"],
        "eligible": "lasting" in r["forecast"],
    }
    f = r["forecast"]
    if "lasting" not in f:
        return result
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
    curves, diag = predict(
        tq,
        q,
        tc,
        c,
        issue,
        pub,
        np.array(r["targets"]),
        np.array([v for _, v in flows]),
        np.array(f["lasting"]),
    )
    f.update({k: v.tolist() for k, v in curves.items()})
    result.update(diag)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("previous", "ledger", "dest"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    assert digest(a.previous) == PIN
    rows = [json.loads(line) for line in a.previous.open()]
    audit = []
    with closing(contest._read_only(a.ledger)) as db:
        for r in rows:
            f = r["forecast"]
            if "lasting" in f:
                f.update(dict.fromkeys(NAMES, f["lasting"]))
            if r["param"] == "specific_conductance":
                result = assess(db, r)
                if result:
                    audit.append(result)
    assert len(audit) == 105 and {r["site"] for r in audit} == {"DLC", "GSS", "SDC"}
    a.dest.mkdir(mode=0o700)
    dump(a.dest / "forecast.jsonl", rows)
    dump(a.dest / "coverage.jsonl", audit)
    seal = {
        "forecast": digest(a.dest / "forecast.jsonl"),
        "coverage": digest(a.dest / "coverage.jsonl"),
        "archive": PIN,
        "eligible": sum(r["eligible"] for r in audit),
        "active": sum(r.get("support", 0) > 0 for r in audit),
    }
    (a.dest / "seal.json").write_text(json.dumps(seal, indent=2) + "\n")
    (a.dest / "coverage.json").write_text(json.dumps(audit, allow_nan=False) + "\n")
    print(seal)


if __name__ == "__main__":
    main()
