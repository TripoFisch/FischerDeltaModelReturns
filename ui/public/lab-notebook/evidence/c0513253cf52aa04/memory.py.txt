"""Issue-time temperature residual experiment using the private score archive."""
from collections import Counter, defaultdict
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.validation.bay_water_windows_20261231 import paired  # noqa: E402
from tools.validation.forecast_evidence_20261231 import score  # noqa: E402

DAY = score.DAY
HOUR = DAY // 24
METHODS = ("issued", "fading", "offset", "periodic")


def design(hours):
    """Daily and principal lunar semidiurnal terms in a local time basis."""
    omega = 2 * np.pi * np.asarray(hours)
    return np.column_stack([np.ones_like(omega), np.sin(omega / 24), np.cos(omega / 24),
                            np.sin(omega / 12.4206), np.cos(omega / 12.4206)])


def eligible(offers, cutoff, receipts):
    """One previous prediction per measurement, by most recent issue known then."""
    rows = {}
    for old in sorted(offers, key=lambda o: o.pub):
        if old.pub >= cutoff:
            break
        for s in old.samples:
            if s.day != 1 or not cutoff - 7 * DAY <= s.t < cutoff or s.target >= cutoff:
                continue
            value, received = receipts.get(s.t, (None, None))
            if value != s.observed or received is None or not s.t <= received <= cutoff:
                continue
            rows[s.t] = s
    return sorted(rows.values(), key=lambda s: s.t)


def adjustments(rows, cutoff, targets):
    recent = [r.error for r in rows if r.t >= cutoff - 25 * HOUR]
    if len(recent) < 4 or len(rows) < 48 or rows[-1].t - rows[0].t < 4 * DAY:
        return None
    a = design([(r.target - cutoff) / HOUR for r in rows])
    if np.linalg.matrix_rank(a) != 5 or np.linalg.cond(a) >= 10:
        return None
    residual = np.array([r.error for r in rows])
    fit = np.linalg.lstsq(a, residual, rcond=None)[0]
    hours = (np.asarray(targets) - cutoff) / HOUR
    return np.column_stack([np.zeros_like(hours), np.mean(recent) * np.exp(-hours / 25),
                            np.full_like(hours, np.median(residual)), design(hours) @ fit])


def samples(store, end):
    inventory = set()
    raw = list(score.entries(store, score.BAY, end - 30 * DAY, end, inventory, Counter()))
    stations = defaultdict(list)
    for site, offer in score.unique_checks(inventory, raw)[1]:
        if site.parameter == paired.T and site.role == "gauge":
            stations[site].append(offer)
    with closing(score.contest._read_only(store / "fdmr.sqlite")) as db:
        for key, offers in sorted(stations.items()):
            receipts = {t: (value, received) for t, value, received in db.execute(
                "SELECT t,value,fetched_at FROM obs JOIN series ON id=series_id "
                "WHERE source=? AND site=? AND parameter=? AND t BETWEEN ? AND ?",
                (key.source, key.id, paired.T, end - 30 * DAY, end))}
            for offer in offers:
                if offer.pub + 14 * DAY > end or {s.day for s in offer.samples} != paired.DAYS:
                    continue
                history = eligible(offers, offer.cycle, receipts)
                delta = adjustments(history, offer.cycle, [s.target for s in offer.samples])
                for i, s in enumerate(offer.samples):
                    yield key, s, delta is not None, s.error - (delta[i] if delta is not None else np.zeros(4))


def stats(rows, bounds):
    low, high = bounds
    values = np.array([s.observed for _, s, *_ in rows])
    errors = np.array([err for *_, err in rows]).reshape((-1, 4))
    actual = (values >= low) & (values <= high)
    output = dict(count=len(rows), times=len({(k.source, k.id, s.t) for k, s, *_ in rows}),
                  issues=len({s.issued for _, s, *_ in rows}))
    for name, err in zip(METHODS, errors.T):
        forecast = values + err
        inside = (forecast >= low) & (forecast <= high)
        output[name] = dict(rmse=float(np.sqrt(np.mean(err**2))) if len(rows) else None,
                            bias=float(np.mean(err)) if len(rows) else None,
                            misses=int(np.sum(actual & ~inside)), extra=int(np.sum(~actual & inside)))
    return output


def groups(rows, bounds):
    def tally(values):
        return stats(values, bounds)

    sites, reaches, days, issues = (defaultdict(list) for _ in range(4))
    for row in rows:
        key, s, *_ = row
        sites[f"{key.source}/{key.id}"].append(row)
        reaches[key.reach].append(row)
        days[s.day].append(row)
        issues[s.issued].append(row)
    return dict(total=tally(rows), sites={k: tally(v) for k, v in sites.items()},
                area={k: tally(v) for k, v in reaches.items()},
                days={d: tally(days[d]) for d in sorted(paired.DAYS)},
                issues={score.stamp(i): tally(v) for i, v in sorted(issues.items())})


def main(store, path):
    as_of = "2026-12-31T00:00:00Z"
    bounds = paired.read_limits()[paired.T]
    rows = list(samples(store, int(datetime.fromisoformat(as_of).timestamp())))
    summary = dict(asOf=as_of, bounds=bounds, fallback=groups(rows, bounds),
                   common=groups([r for r in rows if r[2]], bounds))
    path.write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n")
    for scope in ("fallback", "common"):
        report = summary[scope]
        print(scope, report["total"]["count"], len(report["sites"]),
              report["sites"].get("ndbc/SCQC1", {}).get("count"))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
