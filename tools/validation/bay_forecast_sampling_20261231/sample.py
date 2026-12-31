"""Compare the score of issued hourly forecasts with the same values thinned.

Use a read-only snapshot of the ledger directory and station database.
Outputs are station and quantity aggregates, never individual measurements.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
from statistics import median
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "forecast_evidence_20261231"))
import score  # noqa: E402


CUTOFF = 1798675200
MEASURES = {"discharge", "salinity", "specific_conductance", "water_temperature"}
HOURS = tuple(range(12, 36))


def hash_file(name):
    with name.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def select(offer):
    """Keep a complete 24-pair block or reject the whole block."""
    if offer.pub >= offer.cycle + HOURS[0] * 3600:
        return None
    rows = {s.target: s for s in offer.samples}
    items = [rows.get(offer.cycle + h * 3600) for h in HOURS]
    if (not all(items) or len(rows) != len(offer.samples)
            or len({r.t for r in items}) != len(HOURS)):
        return None
    return [(r.error, r.observed, r.t) for r in items]


def station(key, windows):
    errors, actual, times = np.asarray(windows).transpose(2, 0, 1)
    rmse = float(np.mean(errors**2)**0.5)
    result = dict(site=key.id, source=key.source, parameter=key.parameter, starts=len(windows),
                  distinct=int(np.unique(times).size), hourly=rmse, spacings={})
    for step in (2, 3, 6):
        phase = []
        for offset in range(step if step == 6 else 1):
            thin = actual[:, offset::step]
            score = float(np.mean(errors[:, offset::step]**2)**0.5)
            phase.append(dict(rmse=score,
                              change_pct=100 * (score / rmse - 1) if rmse else None,
                              high_loss=float(median(actual.max(axis=1) - thin.max(axis=1))),
                              low_loss=float(median(thin.min(axis=1) - actual.min(axis=1)))))
        result["spacings"][str(step)] = phase
    return result


def overview(rows):
    result = {}
    for q in sorted(MEASURES):
        group = [r for r in rows if r["parameter"] == q and r["starts"] >= 5]
        if not group:
            result[q] = dict(stations=0, decision=None)
            continue
        report = dict(stations=len(group), starts=sum(r["starts"] for r in group),
                      zero=sum(r["hourly"] == 0 for r in group), spacings={})
        for step in ("2", "3", "6"):
            median_change = []
            for k in range(6 if step == "6" else 1):
                pct = [r["spacings"][step][k]["change_pct"] for r in group if r["hourly"]]
                if pct:
                    median_change.append(median(pct))
            controls = [r["spacings"][step][0] for r in group]
            ratios = [abs(c["change_pct"]) for c in controls if c["change_pct"] is not None]
            report["spacings"][step] = dict(
                typical_absolute_pct=median(ratios) if ratios else None, phase_pct=median_change,
                high_loss=median(c["high_loss"] for c in controls),
                low_loss=median(c["low_loss"] for c in controls))
        six = report["spacings"]["6"]
        impact = six["typical_absolute_pct"]
        report["decision"] = None if len(group) < 2 else bool(
            (len(group) - report["zero"] >= 2 and impact is not None and impact > 5)
            or (q == "water_temperature" and six["high_loss"] > 0.25))
        result[q] = report
    return result


def evaluate(store):
    inventory, audit = set(), Counter()
    first = list(score.entries(store, score.BAY, CUTOFF - 30 * score.DAY, CUTOFF, inventory, audit))
    inventory, offers = score.unique_checks(inventory, first)
    windows = defaultdict(list)
    counts = Counter()
    for key, offer in offers:
        if key.parameter not in MEASURES:
            continue
        block = select(offer)
        if block is None:
            counts["incomplete"] += 1
        else:
            counts["complete"] += 1
            windows[key].append(block)
    rows = [station(key, windows[key]) for key in sorted(windows)]
    missing = [dict(site=k.id, source=k.source, parameter=k.parameter)
               for k in sorted(inventory) if k.parameter in MEASURES and k not in windows]
    return dict(cutoff=score.stamp(CUTOFF), audit=dict(audit), counts=dict(counts), missing=missing,
                hashes={name: hash_file(store / name)
                        for name in ("fdmr.sqlite", "ledger/sf-bay-delta.sqlite")},
                summary=overview(rows), stations=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("store", type=Path)
    data = evaluate(parser.parse_args().store)
    print(json.dumps(data, allow_nan=False, sort_keys=True, indent=2))
