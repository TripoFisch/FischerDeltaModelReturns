"""Reconstruct day-one thermal errors exclusively from already sealed issues."""
from collections import Counter, defaultdict
from contextlib import closing
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
import sys
import zlib

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.validation.bay_thermal_memory_20261231 import memory  # noqa: E402

score, paired, DAY = memory.score, memory.paired, memory.DAY


def observations(state, pub, cutoff):
    """Decode the exact history available then. Reject late captures and hash failures."""
    if not (state["schema"] == 1 and state["unit"] == "degC" and state["relation"] is None
            and 0 < state["origin"] <= state["captured_at"] <= pub < cutoff):
        raise ValueError("Invalid history clock or quantity")
    raw = zlib.decompress(bytes.fromhex(state["history_zlib_hex"]))
    if hashlib.sha256(raw).hexdigest() != state["history_sha256"]:
        raise ValueError("History digest mismatch")
    decoded = json.loads(raw)
    if decoded["unit"] != "degC" or len(decoded["rows"]) != state["history_count"]:
        raise ValueError("Invalid observation inventory")
    times, values = [], []
    previous = 0
    for t, val, _, received in decoded["rows"]:
        if not (previous < t <= state["origin"] and 0 < received <= state["captured_at"]
                and math.isfinite(val)):
            raise ValueError("Invalid sealed observation")
        previous = t
        if t >= cutoff - 7 * DAY and received >= t:
            times.append(t)
            values.append(val)
    return np.asarray(times, dtype=np.int64), values


def earlier(db, key, cutoff):
    """Latest sealed thermometer history, then most recent prediction per reading."""
    snapshots = db.execute(
        "SELECT b.state, p.id, b.kind, r.published, b.cycle FROM baseline_snapshots b "
        "JOIN publication_receipts r USING (cycle,kind) JOIN points p ON p.id=b.point "
        "WHERE p.source=? AND p.site=? AND p.parameter=? AND p.relation IS NULL "
        "AND r.published<? AND r.published>=? AND b.kind='live' AND p.reach!='delta' "
        "ORDER BY r.published DESC,b.cycle DESC,p.id DESC LIMIT 1",
        (key.source, key.id, paired.T, cutoff, cutoff - 7 * DAY)).fetchone()
    if not snapshots:
        return []
    state, point, kind, published, cycle = snapshots
    state = json.loads(state)
    assert state["origin"] <= cycle <= published
    times, values = observations(state, published, cutoff)
    if not len(times):
        return []
    history = {}
    for pub, old, target, forecast in db.execute(
            "SELECT r.published, p.cycle, p.t, p.value FROM publication_receipts r "
            "JOIN predictions p USING (cycle,kind) JOIN cycles c USING (cycle,kind) "
            "WHERE r.published<? AND r.published>=? AND p.point=? AND p.kind=? "
            "AND p.cycle<=r.published AND c.recorded BETWEEN 1 AND r.published "
            "AND p.t>r.published AND p.t<=r.published+? AND p.t<? "
            "ORDER BY r.published,p.cycle,p.t",
            (cutoff, cutoff - 9 * DAY, point, kind, DAY, cutoff)):
        idx = score.ledger._nearest(times, target)
        if idx is None or times[idx] <= pub or not math.isfinite(forecast):
            continue
        t = int(times[idx])
        rank = pub, old, -abs(target - t), -target
        if t not in history or rank > history[t][0]:
            history[t] = rank, score.Sample(pub, 1, target, t, forecast - values[idx], values[idx])
    return [history[t][1] for t in sorted(history)]


def samples(store, end):
    inventory = set()
    raw = list(score.entries(store, score.BAY, end - 30 * DAY, end, inventory, Counter()))
    with closing(score.contest._read_only(store / "ledger" / "sf-bay-delta.sqlite")) as db:
        for key, offer in score.unique_checks(inventory, raw)[1]:
            if key.parameter != paired.T or key.role != "gauge":
                continue
            if offer.pub + 14 * DAY > end or {s.day for s in offer.samples} != paired.DAYS:
                continue
            if "delta" in key.reach.split("/"):
                raise ValueError("No cross-reach transfer")
            history = earlier(db, key, offer.cycle)
            shift = memory.adjustments(history, offer.cycle, [s.target for s in offer.samples])
            for i, s in enumerate(offer.samples):
                yield key, s, shift is not None, s.error - (shift[i] if shift is not None else np.zeros(4))


def main(store, output):
    as_of = "2026-12-31T00:00:00Z"
    bounds = paired.read_limits()[paired.T]
    rows = list(samples(store, int(datetime.fromisoformat(as_of).timestamp())))
    summary = dict(asOf=as_of, bounds=bounds)
    for name, subset in [("fallback", rows), ("common", [r for r in rows if r[2]])]:
        result = summary[name] = memory.groups(subset, bounds)
        china = defaultdict(list)
        for row in subset:
            if row[0].id == "SCQC1":
                china[row[1].issued].append(row)
        result["chinaByIssue"] = {score.stamp(pub): memory.stats(v, bounds) for pub, v in sorted(china.items())}
        print(name, result["total"]["count"], len(result["sites"]), len(china))
    output.write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
