"""Check short-memory interval methods against both fixed controls."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path
from unittest.mock import patch

import score_salt
from band_lock import PIN, digest
from band_score import report
from relax_widths import METHODS, PRIOR

LOCK = "079927533fad6c4654eb5515c2bea079379396cd450ef2288a7aaac6a72834db"
HERE = Path(__file__).resolve().parent


def add_checks(summary, detail):
    previous = HERE.parent / "delta_salt_bands_20261231/station.csv"
    with previous.open() as f:
        old = list(csv.DictReader(f))
    controls = [x for x in detail if x["method"] in METHODS[:3]]
    assert len(old) == len(controls) == 2550
    lookup = {}
    for v, c in zip(controls, old, strict=True):
        assert all(c[k] == ("" if x is None else str(x)) for k, x in v.items())
        if v["method"] == "residual":
            lookup[tuple(v[k] for k in ("quantity", "window", "weight", "station"))] = (
                v["score"]
            )
    wins = Counter()
    for r in detail:
        key = tuple(r[k] for k in ("quantity", "window", "weight"))
        ref = lookup[(*key, r["station"])]
        assert (r["score"] is None) == (ref is None)
        r["beats_residual"] = None if ref is None else r["score"] < ref
        if r["beats_residual"] and r["beats_static"]:
            wins[(*key, r["method"])] += 1
    for row in summary:
        key = tuple(row[k] for k in ("quantity", "window", "weight", "method"))
        row["beats_both"] = wins[key]
        row["passed"] = row["passed"] and 2 * wins[key] > row["stations"]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("store", "prior", "root"):
        p.add_argument(k, type=Path)
    a = p.parse_args()
    f = a.root / "widths.jsonl"
    rec = json.loads((a.root / "receipt.json").read_bytes())
    assert digest(f) == rec["widths"] == LOCK
    assert digest(a.root / "controls.jsonl") == rec["prior"] == PRIOR
    assert digest(a.root / "scales.jsonl") == rec["scales"]
    forecasts = {}
    for line in f.open():
        r = json.loads(line)
        key = r["issue"], r["site"], r["quantity"]
        assert key not in forecasts
        forecasts[key] = r["widths"]
    with patch.object(score_salt, "PIN", PIN):
        sample = score_salt.recover(a.store, a.prior)
    assert score_salt.reproduce(sample) == 56418
    summary, detail = report(sample, forecasts, methods=METHODS)
    add_checks(summary, detail)
    for name, table in (("station", detail), ("summary", summary)):
        score_salt.save(a.root / (name + ".csv"), table)
    for q in ("specific_conductance", "salinity"):
        for m in METHODS[3:]:
            tests = [
                s
                for s in summary
                if s["method"] == m
                and s["quantity"] == q
                and s["window"] in {"d01", "d14", "full", "late", "latest"}
            ]
            assert len(tests) == 10
            print(q, m, sum(t["passed"] for t in tests), "/", len(tests))


if __name__ == "__main__":
    main()
