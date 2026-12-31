"""Measure how depth relates to SCQC1 water errors, never use it to predict retrospectively."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.validation.bay_water_windows_20261231 import paired  # noqa: E402

score = paired.score


def parse(data):
    lines = data.decode("ascii").splitlines()
    assert lines[0].split()[5:9] == ["DEPTH", "OTMP", "COND", "SAL"]
    assert lines[1].split()[5:9] == ["m", "degC", "mS/cm", "psu"]
    rows = {}
    for row in lines[2:]:
        parts = row.split()
        t = int(datetime(*map(int, parts[:5]), tzinfo=timezone.utc).timestamp())
        if t in rows:
            raise ValueError("Duplicate sample")
        rows[t] = tuple(None if parts[i] == "MM" else float(parts[i]) for i in [5, 6, 8])
    return rows


def match(data, temp, salt):
    if temp.t != salt.t or temp.t not in data:
        return "missing", None
    d, water, psu = data[temp.t]
    if water is None or psu is None or d is None or not math.isfinite(d):
        return "missing", None
    if water != temp.observed or psu != salt.observed:
        return "revised", None
    if d <= 0:
        return "nonpositive", d
    before = data.get(temp.t - 1800, (None,))[0]
    if before is None or before <= 0:
        return "unknown", d
    if before == d:
        return "flat", d
    return ("rising" if d > before else "falling"), d


def stats(rows, total):
    n = len(rows)
    thermal = sum(r[0].error**2 for r in rows)
    salt = sum(r[1].error**2 for r in rows)
    states = Counter(row[4] for row in rows)
    return dict(n=n, readings=len({r[0].t for r in rows}),
                thermalSSE=thermal, fraction=thermal / total if total > 0 else None,
                thermalRMSE=math.sqrt(thermal / n) if n else None,
                thermalBias=sum(r[0].error for r in rows) / n if n else None,
                salinityRMSE=math.sqrt(salt / n) if n else None,
                misses=states["miss"], extra=states["false"])


def report(rows, q1, q3):
    total = sum(r[0].error**2 for r in rows)
    positive = [r for r in rows if r[3] is not None and r[3] > 0]
    groups = dict(all=rows, positive=positive,
                  low=[r for r in positive if r[3] <= q1],
                  middle=[r for r in positive if q1 < r[3] < q3],
                  high=[r for r in positive if r[3] >= q3],
                  aboveLow=[r for r in positive if r[3] > q1],
                  excludingNonpositive=[r for r in rows if r[2] != "nonpositive"])
    for direction in ("missing", "revised", "nonpositive", "rising", "falling", "flat", "unknown"):
        groups[direction] = [r for r in rows if r[2] == direction]
    for layer in ("low", "middle", "high"):
        for direction in ("rising", "falling"):
            groups[layer + "_" + direction] = [r for r in groups[layer] if r[2] == direction]
    assert len(groups["low"]) + len(groups["middle"]) + len(groups["high"]) == len(positive)
    return {key: stats(group, total) for key, group in groups.items()}


def main(store, ocean, output):
    raw = ocean.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    if sha != "5be2a81a97efc99146f2aadd0040d34b101ca146a92509a5d365be58df742977":
        raise ValueError("The NOAA source does not match the archived sample")
    data = parse(raw)
    as_of = "2026-12-31T00:00:00Z"
    end = int(datetime.fromisoformat(as_of).timestamp())
    limits = paired.read_limits()
    rows, earliest = [], {}
    offers = score.entries(store, score.BAY, end - 30 * score.DAY, end, set(), Counter())
    for full, source, site, reach, pub, cycle, version, temp, salt in paired.paired_offers(offers, end):
        if not full or (source, site, reach) != ("ndbc", "SCQC1", "bay"):
            continue
        direction, depth = match(data, temp, salt)
        row = temp, salt, direction, depth, paired.classify(temp, salt, limits)[0]["temperature"]
        rows.append(row)
        if temp.t not in earliest or pub < earliest[temp.t][0].issued:
            earliest[temp.t] = row
    observed = list(earliest.values())
    depths = [r[3] for r in observed if r[3] is not None and r[3] > 0]
    q1, q3 = np.quantile(depths, [0.25, 0.75])
    assert 0 < q1 < q3
    result = dict(asOf=as_of, sha256=sha, depthM=[min(depths), q1, q3, max(depths)])
    for name, group in [("overall", rows), ("earliest", observed),
                        ("firstTwo", [r for r in rows if r[0].day <= 2]),
                        ("later", [r for r in rows if r[0].day > 2])]:
        result[name] = report(group, q1, q3)
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(result["depthM"], result["overall"]["all"], result["overall"]["low"])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
