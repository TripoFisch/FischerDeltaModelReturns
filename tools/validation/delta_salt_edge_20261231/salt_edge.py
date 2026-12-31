"""Short-lived changes in measured level using only pre-issue station histories."""

import argparse
import json
import math
from contextlib import closing
from pathlib import Path

import band_lock as b
import numpy as np
from fdmr_runner import baselines, contest
from lock_salt import digest, dump

METHODS = ("recent", "motion", "three", "prior_phase")


def same_step(changes):
    if min(changes) > 0:
        return min(changes)
    if max(changes) < 0:
        return max(changes)
    return 0.0


def recent(h):
    """The newest hour is first. Do not turn missing values into changes."""
    if len(h) < 25:
        return None
    parts = h[:24].reshape(4, 6)
    if np.min(np.isfinite(parts).sum(axis=1)) < 5:
        return None
    levels = np.nanmedian(parts, axis=1)
    shift = levels[0] - np.nanmedian(h[:25])
    diff = -np.diff(levels)
    phase = 0.0
    if len(h) >= 31:
        prior = h[:6] - h[25:31]
        if np.isfinite(prior).sum() >= 5:
            phase = float(np.nanmedian(prior)) / 2
    return shift, same_step(diff[:2]), same_step(diff), phase


def changes(t, x, issue, targets):
    coeff = baselines.fit_tide(t, x, issue)
    if coeff is None:
        return {}
    h = b.bins(t, x - baselines.harmonics(t - issue)[:, 1:] @ coeff[0][1:])
    terms = recent(h)
    if not terms:
        return {}
    return {int(ts): adjust((ts - t[-1]) / b.H, terms) for ts in targets if ts > issue}


def adjust(hours, terms):
    level, motion, third, phase = terms
    move = -math.expm1(-hours / 6)
    fade = max(0, min(1, (50 - hours) / 25))
    return [
        float(fade * v)
        for v in (level, level + move * motion, level + move * third, phase)
    ]


def apply(r, proposed, methods=METHODS):
    base = r["forecast"].get("excess", r["forecast"]["issued"])
    changed = {}
    for j, name in enumerate(methods):
        values = []
        for i, ts in enumerate(r["targets"]):
            v = base[i]
            if ts in proposed and ts > r["pub"]:
                step = proposed[ts][j]
                if step:
                    v = max(0.0, v + step)
            assert math.isfinite(v)
            if ts >= r["pub"] + 50 * b.H or ts <= r["pub"]:
                assert v == base[i]
            values.append(v)
        changed[name] = values
    return changed


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("ledger", "prior", "dest"):
        p.add_argument(arg, type=Path)
    a = p.parse_args()
    prior = a.prior / "forecast.jsonl"
    assert digest(prior) == b.PIN
    with closing(contest._read_only(a.ledger)) as db:
        delta = {
            (r["issue"], r["site"], r["quantity"]): r["widths"]
            for r in b.lock(db, prior, estimator=changes)
        }
    rows = []
    for line in prior.open():
        r = json.loads(line)
        proposals = delta.get((r["issue"], r["site"], r["param"]), {})
        assert not set(METHODS).intersection(r["forecast"])
        rows.append(
            {
                "issue": r["issue"],
                "site": r["site"],
                "param": r["param"],
                "changes": apply(r, proposals),
            }
        )
    assert len(rows) == 875
    a.dest.mkdir(mode=0o700)
    dump(a.dest / "edge.jsonl", rows)
    receipt = {
        "prior": b.PIN,
        "sha256": digest(a.dest / "edge.jsonl"),
        "starts": len(rows),
        "proposals": sum(bool(x) for x in delta.values()),
    }
    dump(a.dest / "edge.json", [receipt])
    print(receipt)


if __name__ == "__main__":
    main()
