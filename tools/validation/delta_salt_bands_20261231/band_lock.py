"""Build uncertainty ranges for the fixed salt candidate using issue history only."""

from __future__ import annotations

import argparse
import json
from contextlib import closing
from pathlib import Path

import numpy as np
from fdmr_runner import baselines, contest
from lock_salt import UNITS, digest, dump, select
from salinit import history

PIN = "e8db0e7d3c1d180b71b20ee7c3630db597c991934c6f70b161b5c7472c6e1db1"
NAMES = ("static", "change", "residual")
H = 3600


def bins(t, x):
    """Nearest hour relative to the latest reading. Halfway goes to older hour."""
    if (
        not len(t)
        or len(t) != len(x)
        or np.any(np.diff(t) <= 0)
        or not np.isfinite(x).all()
    ):
        raise ValueError("invalid signal")
    at = (t[-1] - t + H // 2) // H
    # Do not pair through filled or interpolated values.
    out = np.full(int(at[0]) + 1, np.nan)
    indexes, starts, lengths = np.unique(
        at[::-1], return_index=True, return_counts=True
    )
    data = x[::-1]
    for n in np.unique(lengths):
        sel = lengths == n
        out[indexes[sel]] = np.median(data[starts[sel, None] + np.arange(n)], axis=1)
    return out


def deviations(h, lag):
    if lag <= 0:
        raise ValueError("lag must be positive")
    return np.abs(h[:-lag] - h[lag:])


def estimate(t, x, issue, targets):
    if t[-1] > issue or not np.all(np.diff(targets) > 0) or targets[0] != issue:
        raise ValueError("invalid clock")
    coeff = baselines.fit_tide(t, x, issue)
    if coeff is None or len(t) < 100:
        return {}
    y = x - baselines.harmonics(t - issue)[:, 1:] @ coeff[0][1:]
    raw = bins(t, x)
    clean = bins(t, y)
    fixed = float(np.nanquantile(np.abs(raw - np.nanmedian(raw)), 0.9))
    lags = (targets - t[-1] + H // 2) // H
    known = {}
    # Each pair is separated by the actual lag in integer hours.
    for lag in np.unique(lags[lags > 0]):
        p = deviations(raw, lag)
        q = deviations(clean, lag)
        good = np.isfinite(p) & np.isfinite(q)
        n = int(good.sum())
        if n < 100:
            continue
        a, b = np.quantile(np.stack((p[good], q[good])), 0.9, axis=1)
        assert np.isfinite([fixed, a, b]).all() and min(fixed, a, b) >= 0
        known[lag] = [fixed, float(a), float(b), n]
    return {
        int(tgt): known[lag]
        for tgt, lag in zip(targets, lags, strict=True)
        if lag in known and tgt > issue
    }


def lock(db, prior, estimator=estimate):
    receipts = {
        issue: (rec, pub, release, block)
        for issue, rec, pub, release, block in select(db)
    }
    for line in prior.open():
        r = json.loads(line)
        f = r["forecast"]
        if "hold" not in f or "excess" not in f:
            continue
        s, u, k, issue = (r[n] for n in ("site", "source", "param", "issue"))
        rec, pub, rel, block = receipts[issue]
        assert (r["pub"], r["release"], r["block"]) == (pub, rel, block)
        # Some gauges moved between point identifiers. Require the exact
        # point attached to the original forecast, never the last mapping.
        [(pid, value)] = db.execute(
            "SELECT p.id,z.value FROM points p JOIN predictions z ON z.point=p.id "
            "WHERE p.reach='delta' AND p.site=? AND p.source=? AND p.parameter=? "
            "AND p.field=? AND p.relation IS NULL AND z.kind='live:ours' "
            "AND z.cycle=? AND z.t=? AND z.value IS NOT NULL",
            (s, u, k, r["field"], issue, issue),
        ).fetchall()
        assert value == f["issued"][0]
        t, x, recov = history(db, issue, rec, (s, u, k, pid), UNITS[k])
        assert (
            len(t) == r["samples"]
            and recov == r["recovered"]
            and issue - t[-1] == r["age"]
        )
        assert x[-1] == f["hold"][0]
        result = estimator(t, x, issue, np.array(r["targets"]))
        yield {"issue": issue, "site": s, "quantity": k, "widths": result}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("ledger", "forecasts", "folder"):
        p.add_argument(key, type=Path)
    a = p.parse_args()
    assert digest(a.forecasts) == PIN
    a.folder.mkdir(mode=0o700)
    with closing(contest._read_only(a.ledger)) as db:
        rows = list(lock(db, a.forecasts))
    dump(a.folder / "widths.jsonl", rows)
    receipt = {
        "prior": PIN,
        "widths": digest(a.folder / "widths.jsonl"),
        "series": len(rows),
        "targets": sum(len(r["widths"]) for r in rows),
    }
    dump(a.folder / "bands.json", [receipt])
    print(receipt)


if __name__ == "__main__":
    main()
