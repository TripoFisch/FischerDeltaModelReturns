"""Reproduce the four previously examined 72-hour events and trace rising crossings."""
from collections import Counter
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3
import sys

import numpy as np

from acquire import SITES
import floods as f
import routing as old


def rise(y, base):
    half = (np.max(y)+base)/2
    counts = np.flatnonzero((y[1:] >= half) & (y[:-1] < half))+1
    return [int(k) for k in counts]


def study(dbpath, baseline):
    with closing(sqlite3.connect(dbpath.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        archive = old.study(db)
        if archive != json.loads(baseline.read_bytes()):
            raise ValueError("Earlier results have changed")
        series = [old.hourly(db, site) for site in SITES]
    rows = []
    for t, prior in zip(old.eligible(*series, Counter()), archive["events"], strict=True):
        x, y = [a[t-48:t+72] for a in series]
        row = f.event(prior["date"], x, y, 1)
        u, b = (float(np.median(q[24:48])) for q in (x, y))
        row["observedCrossings"] = rise(y[48:], b)
        for name, pred, *_ in f.controls(x, u, b, 1):
            actual = row["methods"][name]
            previous = prior["methods"][name]
            for key in ("mae", "rmse", "balance", "clipVolume", "volumeError"):
                assert actual[key] == previous[key]
            actual["risingCrossings"] = rise(pred, b)
            for key, oldkey in (("first", "Rise"), ("peak", "Peak")):
                for mode in ("actual", "estimated"):
                    assert actual[mode][key] == previous[mode+oldkey]
            actual["errors"] = {k: actual["estimated"][k]-actual["actual"][k]
                                if None not in (actual["estimated"][k], actual["actual"][k]) else None
                                for k in f.CLOCKS}
        rows.append(row)
    for name in old.METHODS:
        data = [r["methods"][name] for r in rows]
        total = sum(abs(x["errors"]["first"] or 0) for x in data)
        for x in data:
            first = x["errors"]["first"]
            x["share"] = abs(first)/total if first is not None and total else None
    return dict(earlierSHA256=hashlib.sha256(baseline.read_bytes()).hexdigest(),
                scores=f.compare(rows), events=rows)


if __name__ == "__main__":
    f.write(Path(sys.argv[3]), study(Path(sys.argv[1]), Path(sys.argv[2])))
