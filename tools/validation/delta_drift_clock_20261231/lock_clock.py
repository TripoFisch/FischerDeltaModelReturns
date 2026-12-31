"""Rebuild each earlier study record and align only admissible observations."""

import argparse
import json
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import lock_context
import numpy as np
from fdmr_runner import contest, ledger
from gauge_clock import H, align, propose
from lock_salt import digest, dump
from score_context import PIN

COVERAGE = "a8fa3a2bf2e1269d7ecd2526e5afa516cb91cdc1f8001364c85de78000d6a8fd"


def key(r):
    return r["source"], r["site"], r["field"], r["param"]


def check(db, row, expected, meta, older):
    data = {}
    original = lock_context.recent

    def capture(offers, known, start):
        seq = list(offers)
        data.update(seq=seq, known=known)
        return original(seq, known, start)

    f = row["forecast"]
    earlier = {name: f[name] for name in ("lasting", "magnitude", "signed", "phase")}
    with patch.object(lock_context, "recent", capture):
        result = lock_context.archived(db, row, meta)
    assert result == expected and all(f[k] == v for k, v in earlier.items())
    t = row["issue"]
    known = data["known"]
    history = align(((c, p, u, x, x) for c, p, u, x, _ in data["seq"]), known, t)
    assert len(history) >= result["history"]
    prior = (
        (s["issue"], s["pub"], target, base, alt)
        for s in older
        if s["release"]
        and s["release"] == row["release"]
        and t - 120 * H <= s["issue"] < t
        and s["pub"] <= t
        for target, base, alt in zip(
            s["targets"], s["forecast"]["issued"], s["forecast"]["lasting"], strict=True
        )
    )
    paired = align(prior, known, t)
    curves, active, gain = propose(
        t,
        np.array(row["targets"]),
        np.array(f["issued"]),
        np.array(f["lasting"]),
        history,
        paired,
    )
    f.update({k: v.tolist() for k, v in curves.items()})
    result.update(
        {
            "aligned": len(history),
            "direct": sum(r[4] for r in history),
            "aligned_active": active,
            "paired": len(paired),
            "paired_exact": sum(r[4] for r in paired),
            "paired_issues": len({r[1] for r in paired}),
            "gain": gain,
        }
    )
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("previous", "ledger", "dest"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    forecast = a.previous / "forecast.jsonl"
    history = a.previous / "coverage.jsonl"
    assert digest(forecast) == PIN and digest(history) == COVERAGE
    rows = [json.loads(line) for line in forecast.open()]
    controls = [json.loads(line) for line in history.open()]
    assert len(rows) == 875 and len(controls) == 790
    lookup = {(r["site"], r["param"], r["issue"]): r for r in controls}
    assert len(lookup) == len(controls)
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
            prior = older.setdefault(key(r), [])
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
        "prior": sum(r["active"] for r in audit),
        "aligned": sum(r["aligned_active"] for r in audit),
        "gain": sum(r["gain"] is not None for r in audit),
    }
    (a.dest / "seal.json").write_text(json.dumps(seal, indent=2) + "\n")
    (a.dest / "coverage.json").write_text(json.dumps(audit, allow_nan=False) + "\n")
    print(seal)


if __name__ == "__main__":
    main()
