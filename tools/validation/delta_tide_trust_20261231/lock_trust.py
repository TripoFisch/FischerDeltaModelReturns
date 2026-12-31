"""Extend an existing frozen trial after verifying each issue's exact controls."""

import argparse
import json
from contextlib import closing
from pathlib import Path

import numpy as np
from fdmr_runner import contest
from lock_salt import digest, dump, select
from predict import UNITS, read_cycle
from salinit import history
from score_salt import PIN
from trust_delta import adapt


def extend(db, rows):
    recorded = {issue: rec for issue, rec, _, _, _ in select(db)}
    points = {
        pid: (reach, source, site, param, field)
        for pid, reach, source, site, param, field in db.execute(
            "SELECT id,reach,source,site,parameter,field FROM points WHERE reach='delta' AND relation IS NULL"
        )
    }
    last = None
    for r in rows:
        issue = r["issue"]
        if issue != last:
            cycle = read_cycle(db, issue, "live:ours", points)
            last = issue
        source, site, param, field = (
            r[col] for col in ("source", "site", "param", "field")
        )
        issued = cycle["delta", source, site, param, field]
        pid = issued[issue][0]
        assert all(issued[t][0] == pid for t in r["targets"])
        ts, x, n = history(
            db, issue, recorded[issue], (site, source, param, pid), UNITS[param]
        )
        assert n == r["recovered"] and len(ts) == r["samples"]
        assert (issue - int(ts[-1]) if len(ts) else None) == r["age"]
        h = (np.asarray(r["targets"]) - issue) / 3600.0
        model = np.array([issued[t][1] for t in r["targets"]])
        np.testing.assert_array_equal(model, r["forecast"]["issued"])
        status, control, curves, diagnostic = adapt(ts, x, issue, h, model)
        assert status == r["status"] and set(control) == set(r["forecast"]) - {
            "DSM2",
            "issued",
        }
        for m, v in control.items():
            np.testing.assert_array_equal(v, r["forecast"][m])
        r["forecast"].update({m: v.tolist() for m, v in curves.items()})
        r.update(diagnostic)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("ledger", type=Path)
    cli.add_argument("frozen", type=Path)
    cli.add_argument("dest", type=Path)
    opt = cli.parse_args()
    assert digest(opt.frozen) == PIN
    rows = [json.loads(line) for line in opt.frozen.open()]
    with closing(contest._read_only(opt.ledger)) as db:
        extend(db, rows)
    audit = [
        {k: v for k, v in r.items() if k not in ("targets", "forecast")} for r in rows
    ]
    opt.dest.mkdir()
    dump(opt.dest / "forecast.jsonl", rows)
    dump(opt.dest / "coverage.jsonl", audit)
    (opt.dest / "coverage.json").write_text(json.dumps(audit, allow_nan=False) + "\n")
    seal = {
        "forecast": digest(opt.dest / "forecast.jsonl"),
        "coverage": digest(opt.dest / "coverage.jsonl"),
        "reference": PIN,
        "starts": len(rows),
    }
    (opt.dest / "seal.json").write_text(json.dumps(seal, indent=2) + "\n")
    print(seal)


if __name__ == "__main__":
    main()
