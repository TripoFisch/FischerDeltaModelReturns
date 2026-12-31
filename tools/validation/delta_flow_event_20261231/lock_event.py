"""Select from two previously sealed responses with no new measurements."""

import argparse
import json
from collections import defaultdict
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import lock_regime
from event_rules import apply, flags
from fdmr_runner import contest
from lock_salt import digest, dump
from score_regime import PIN


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("prior", "ledger", "dest"):
        p.add_argument(k, type=Path)
    a = p.parse_args()
    assert digest(a.prior) == PIN
    rows = [json.loads(l) for l in a.prior.open()]
    launches = defaultdict(dict)
    for r in rows:
        if r["site"] in lock_regime.STATIONS:
            launches[r["issue"]][r["site"]] = r
        elif "lasting" in r["forecast"]:
            apply(r["forecast"], None)
    assert len(launches) == 35
    audit = []
    with (
        closing(contest._read_only(a.ledger)) as db,
        patch.object(lock_regime, "source", flags),
    ):
        for issue, points in launches.items():
            assert set(points) == set(lock_regime.STATIONS)
            parent = points["SDC"]
            gate = lock_regime.hydrograph(db, parent)
            audit.append({"issue": issue, "block": parent["block"], "applied": gate})
            for r in points.values():
                assert r["targets"] == parent["targets"] and r["pub"] == parent["pub"]
                f = r["forecast"]
                if "lasting" in f:
                    apply(f, gate)
    a.dest.mkdir(mode=0o700)
    dump(a.dest / "forecast.jsonl", rows)
    dump(a.dest / "coverage.jsonl", audit)
    seal = {
        "forecast": digest(a.dest / "forecast.jsonl"),
        "coverage": digest(a.dest / "coverage.jsonl"),
        "archive": PIN,
        "eligible": sum(r["applied"] is not None for r in audit),
    }
    (a.dest / "seal.json").write_text(json.dumps(seal, indent=2) + "\n")
    (a.dest / "coverage.json").write_text(json.dumps(audit, allow_nan=False) + "\n")
    print(seal)


if __name__ == "__main__":
    main()
