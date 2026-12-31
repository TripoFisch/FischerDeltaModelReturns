"""Predeclared development windows and independent mesh checks."""
from collections import Counter
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3
import sys

import numpy as np

import floods as f
import routing as old
from waves import METHODS, candidates


def versus(rows, name, reference):
    """Reuse the same paired-clock and event gates with another reference."""
    paired = [dict(methods={name: r["methods"][name], "fixed": r["methods"][reference]}) for r in rows]
    return f.compare(paired)[name]


def report(rows):
    if not rows:
        return {}
    scores = f.compare(rows)
    for name in METHODS:
        scores[name]["againstCascade"] = versus(rows, name, "cascade")
        sample = [r["methods"][name] for r in rows]
        for flag in ("aboveRange", "belowRange"):
            scores[name][flag] = sum(s[flag] for s in sample)
        scores[name]["absOffsetVolume"] = float(np.mean([abs(s["outletOffsetVolume"]) for s in sample]))
    return scores


def passages(dbfile, baseline):
    with closing(sqlite3.connect(dbfile.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        if old.study(db) != baseline:
            raise ValueError("Earlier work was not reproduced")
        series = [old.hourly(db, site) for site in f.SITES]
    return [(entry["date"], [s[t-48:t+72] for s in series])
            for t, entry in zip(old.eligible(*series, Counter()), baseline["events"], strict=True)]


def test_rows(events, m, model):
    return [f.event(date, *pair, m, model) for date, pair in events]


def archive(root, part, receipt):
    series, hourly, audit = f.read(root, part)
    counts = Counter()
    starts = list(old.eligible(*hourly, counts))
    runs = {}
    for m, arrays in ((1, hourly), (4, series)):
        rows = []
        for t in starts:
            pair = [v[(t-48)*m:(t+72)*m] for v in arrays]
            if not all(np.isfinite(a).all() for a in pair):
                counts["missingNative"] += 1
                continue
            time = f.start(f.RANGES[part][0])+3600*t
            stamp = f.datetime.fromtimestamp(time, f.timezone.utc).isoformat()
            rows.append((stamp, pair))
        runs[m] = rows
        if receipt:
            recorded = receipt["hourly" if m == 1 else "native"]["events"]
            if test_rows(rows, m, None) != recorded:
                raise ValueError("Control events changed")
    return runs, dict(selection=counts, coverage=audit)


def screen(runs, geometry, label):
    out = {}
    for n, m in ((16, 1), (32, 1), (64, 1), (32, 4)):
        if m not in runs:
            continue
        rows = test_rows(runs[m], m, candidates(geometry, n))
        key = f"{label}_{n}_{m}"
        out[key] = report(rows)
        if n == 32:
            for row in rows:
                # Keep the earlier held and one-store scores. Skip their duplicated event rows.
                del row["methods"]["hold"], row["methods"]["store"]
            out[key+"_events"] = rows
    return out


def main(private, db, dest):
    validation = Path(__file__).resolve().parents[1]
    shape = validation/"cache_geometry_20261231/geometry.json"
    geom = json.loads(shape.read_bytes())
    earlier = json.loads((validation/"cache_archive_20261231/early.json").read_bytes())
    passage = json.loads((validation/"cache_passage_20261231/result.json").read_bytes())
    runs, receipt = archive(private/"records", "early", earlier)
    q = passages(db, passage)
    receipt.update(geometrySHA256=hashlib.sha256(shape.read_bytes()).hexdigest())
    results = dict(receipt=receipt, **screen(runs, geom, "early"), **screen({1:q}, geom, "prior"))
    f.write(dest, results)


if __name__ == "__main__":
    main(*(Path(v) for v in sys.argv[1:]))
