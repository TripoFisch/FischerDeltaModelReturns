"""Evaluate frozen pre-issue estimates on the original mixed-vintage windows."""

import argparse
import json
from pathlib import Path
from unittest.mock import patch

import score_salt
from lock_salt import digest
from trust_delta import LABELS

PIN = "833208ca1f8066bd00397a2abafb22f6cedc64aa9893bc1da1f2090a5e6218d9"


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("store", type=Path)
    cli.add_argument("dest", type=Path)
    opt = cli.parse_args()
    seal = json.loads((opt.dest / "seal.json").read_bytes())
    assert seal["forecast"] == digest(opt.dest / "forecast.jsonl") == PIN
    assert seal["reference"] == score_salt.PIN
    # Keep the original scorer immutable and use its verified matching,
    # differing only in the digest of the new population and trial columns.
    with (
        patch.object(score_salt, "PIN", PIN),
        patch.object(score_salt, "TRIALS", ("six", "damped", *LABELS)),
    ):
        sample = score_salt.recover(opt.store, opt.dest)
        print("Reproduced", score_salt.reproduce(sample))
        rows, summary = score_salt.score(sample)
        checks = score_salt.gates(rows, summary)
    lookup = {(r["quantity"], r["window"], r["view"], r["method"]): r for r in summary}
    checks = [r for r in checks if r["method"] in LABELS]
    for r in checks:
        for w in ("full", "d14", "late", "latest"):
            key = r["quantity"], w, "all"
            r[w + "_damped"] = all(
                lookup[(*key, r["method"])][f] <= lookup[(*key, "damped")][f]
                for f in ("rmse", "mae")
            )
            r["passes"] &= r[w + "_damped"]
    score_salt.save(opt.dest / "checks.csv", checks)
    score_salt.save(opt.dest / "summary.csv", summary)
    score_salt.save(
        opt.dest / "stations.csv",
        [
            r
            for r in rows
            if r["view"] in ("all", "eligible", "older")
            and r["window"] in ("full", "d14", "late", "latest", "d01", "full_exact")
        ],
    )
    print("Passes", sum(r["passes"] for r in checks), "of", len(checks))


if __name__ == "__main__":
    main()
