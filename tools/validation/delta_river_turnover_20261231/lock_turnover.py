"""Use common upstream forecasts and original station snapshots, without outcomes."""

import argparse
import json
from contextlib import closing
from pathlib import Path

import numpy as np
from fdmr_runner import contest
from lock_salt import digest, dump
from lock_south import PAIRS, production
from salinit import history
from score_south import PIN
from south_signal import proposals
from turnover import TRIALS, changes


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("previous", "ledger", "dest"):
        p.add_argument(arg, type=Path)
    a = p.parse_args()
    assert digest(a.previous) == PIN
    assert (
        digest(a.previous.with_name("coverage.jsonl"))
        == "0469b62f8ad1462e9d1da88207e16ada4ec012f46ea2dc28b45b1e661c36643b"
    )
    rows = [json.loads(l) for l in a.previous.open()]
    audit = []
    with closing(contest._read_only(a.ledger)) as db:
        for r in rows:
            f = r["forecast"]
            if "lasting" in f:
                f.update(dict.fromkeys(TRIALS, f["envelope_steady"]))
            if r["site"] not in PAIRS or r["param"] != "specific_conductance":
                continue
            rivers, rec = production(db, r)
            record = {
                "site": r["site"],
                "issue": r["issue"],
                "block": r["block"],
                "active": False,
            }
            audit.append(record)
            if "lasting" not in f:
                continue
            [(pid,)] = db.execute(
                "SELECT id FROM points WHERE site=? AND reach='delta' AND source='cdec' "
                "AND parameter='specific_conductance' AND relation IS NULL",
                (r["site"],),
            ).fetchall()
            t, c, n = history(
                db, r["issue"], rec, (r["site"], "cdec", r["param"], pid), "uS/cm"
            )
            assert (
                len(t) == r["samples"]
                and n == r["recovered"]
                and r["issue"] - t[-1] == r["age"]
            )
            prior, report = proposals(
                r["issue"], r["pub"], np.array(r["targets"]), f, (t, c), rivers
            )
            assert all(np.array_equal(f[k], v) for k, v in prior.items())
            curves = changes(f, np.array(r["targets"]), r["pub"], t, c, report)
            f.update({k: v.tolist() for k, v in curves.items()})
            record.update(active=bool(report), **report)
    assert len(audit) == 70
    assert audit == [
        json.loads(l) for l in a.previous.with_name("coverage.jsonl").open()
    ]
    a.dest.mkdir(mode=0o700)
    dump(a.dest / "forecast.jsonl", rows)
    dump(a.dest / "coverage.jsonl", audit)
    seal = {
        "forecast": digest(a.dest / "forecast.jsonl"),
        "coverage": digest(a.dest / "coverage.jsonl"),
        "archive": PIN,
        "active": sum(r["active"] for r in audit),
    }
    (a.dest / "seal.json").write_text(json.dumps(seal, indent=2) + "\n")
    (a.dest / "coverage.json").write_text(json.dumps(audit, allow_nan=False) + "\n")
    print(seal)


if __name__ == "__main__":
    main()
