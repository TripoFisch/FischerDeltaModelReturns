"""Reconstruct earlier clock records before locking new alternatives."""

import argparse
import json
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import lock_clock
import lock_context
import numpy as np
from fdmr_runner import contest, ledger
from gauge_clock import TRIALS as OLD
from lock_salt import digest, dump
from rehearse import H, combine, rehearsal
from score_clock import PIN

COVERAGE = "5b99b17e1978cc384fa58976a3da4a91f145e61580cbc4a401128be5e99d9517"


def check(db, row, expected, meta, prior):
    extra = {
        "aligned",
        "direct",
        "aligned_active",
        "paired",
        "paired_exact",
        "paired_issues",
        "gain",
    }
    previous = {k: v for k, v in expected.items() if k not in extra}
    captured = {}
    original = lock_context.history
    proposal = lock_clock.propose

    def keep(*args):
        ts, x, n = original(*args)
        captured.update(ts=ts, x=x)
        return ts, x, n

    def replay(start, targets, base, background, history, paired):
        captured["residuals"] = history
        return proposal(start, targets, base, background, history, paired)

    f = row["forecast"]
    curves = {k: f[k] for k in OLD}
    with (
        patch.object(lock_context, "history", keep),
        patch.object(lock_clock, "propose", replay),
    ):
        result = lock_clock.check(db, row, previous, meta, prior)
    assert result == expected and all(f[k] == v for k, v in curves.items())
    issue = row["issue"]
    trials = rehearsal(captured["ts"], captured["x"], issue, captured["residuals"])
    h = (np.asarray(row["targets"]) - issue) / H
    choices, factors = combine(
        h, np.asarray(f["issued"]), np.asarray(f["lasting"]), trials
    )
    f.update({k: v.tolist() for k, v in choices.items()})
    return {
        "site": row["site"],
        "param": row["param"],
        "issue": issue,
        "block": row["block"],
        "trials": trials,
        "factors": factors,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("previous", "ledger", "dest"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    forecast = a.previous / "forecast.jsonl"
    history = a.previous / "coverage.jsonl"
    assert digest(forecast) == PIN and digest(history) == COVERAGE
    rows = [json.loads(line) for line in forecast.open()]
    lookup = {}
    for line in history.open():
        r = json.loads(line)
        lookup[r["site"], r["param"], r["issue"]] = r
    assert len(lookup) == 790 and len(rows) == 875
    with closing(contest._read_only(a.ledger)) as db:
        lo = min(r["issue"] for r in rows) - 120 * H
        hi = max(r["issue"] for r in rows)
        meta = {
            c: (rec, pub, (ledger._made(raw) or {}).get("release"))
            for c, rec, pub, raw in db.execute(
                "SELECT cycle,recorded,published,made FROM cycles JOIN publication_receipts USING(cycle,kind)"
                " WHERE kind='live:ours' AND cycle BETWEEN ? AND ?",
                (lo, hi),
            )
        }
        audit = []
        older = {}
        for r in sorted(rows, key=lambda r: r["issue"]):
            if "hold" not in r["forecast"]:
                continue
            prior = older.setdefault(lock_clock.key(r), [])
            evidence = lookup[r["site"], r["param"], r["issue"]]
            assert meta[r["issue"]][0] <= r["pub"]
            audit.append(check(db, r, evidence, meta, prior))
            prior.append(r)
    assert len(audit) == 790
    a.dest.mkdir(mode=0o700)
    dump(a.dest / "forecast.jsonl", rows)
    dump(a.dest / "coverage.jsonl", audit)
    seal = {
        "forecast": digest(a.dest / "forecast.jsonl"),
        "coverage": digest(a.dest / "coverage.jsonl"),
        "archive": PIN,
        "eligible": len(audit),
        "active": sum(r["factors"] is not None for r in audit),
    }
    (a.dest / "seal.json").write_text(json.dumps(seal, indent=2) + "\n")
    (a.dest / "coverage.json").write_text(json.dumps(audit, allow_nan=False) + "\n")
    print(seal)


if __name__ == "__main__":
    main()
