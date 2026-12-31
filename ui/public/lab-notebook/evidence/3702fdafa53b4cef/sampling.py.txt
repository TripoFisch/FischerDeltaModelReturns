"""Measure the influence of day 14 sampling on fully supported day 1 errors."""

import argparse
import math
from collections import Counter, defaultdict
from pathlib import Path

from compare import recover, write

DAY = 86400


def mask(samples):
    first = sorted((t, a, b) for _, lead, t, pub, a, b in samples if lead == 1)
    last = sorted(
        (t - 13 * DAY, a, b) for _, lead, t, pub, a, b in samples if lead == 14
    )
    if len(first) != 24 or any(
        t != first[0][0] + 3600 * i for i, (t, _, _) in enumerate(first)
    ):
        return "not_hourly", None
    if len(last) < 2:
        return "sparse", None
    index = {t: i for i, (t, _, _) in enumerate(first)}
    if any(t not in index for t, _, _ in last) or len({t for t, _, _ in last}) != len(
        last
    ):
        return "clock", None
    return "matched", (first, last, [index[t] for t, _, _ in last])


def stats(groups):
    count = sum(map(len, groups))
    out = {"pairs": count}
    for j, who in enumerate(("ours", "DSM2"), 1):
        values = [row[j] for group in groups for row in group]
        squares = math.fsum(x * x for x in values)
        if not squares:
            raise ValueError("Cannot separate a zero total error")
        daily = math.fsum(math.fsum(row[j] for row in g) ** 2 / len(g) for g in groups)
        out[who + "_level"] = daily / squares
        out[who + "_rmse"] = math.sqrt(squares / count)
    out["winner"] = winner(out["ours_rmse"], out["DSM2_rmse"])
    return out


def winner(a, b):
    return "ours" if a < b else "DSM2" if a > b else "tie"


def subset(matched, shift):
    return [
        [first[(i + shift) % 24] for i in indices] for first, last, indices in matched
    ]


def classify(values, starts):
    if starts < 10:
        return "too_few"
    if min(values) > 0.5:
        return "level"
    if max(values) < 0.5:
        return "variation"
    return "mixed"


def evaluate(data):
    by_start = defaultdict(list)
    for row in data:
        by_start[row[0]].append(row)
    reasons = Counter()
    matched = []
    for rows in by_start.values():
        reason, group = mask(rows)
        reasons[reason] += 1
        if group is not None:
            matched.append(group)
    support = {k: reasons[k] for k in ("matched", "not_hourly", "sparse", "clock")}
    if not matched:
        return support, [], None
    control = stats([first for first, last, indices in matched])
    late = stats([last for first, last, indices in matched])
    masks = [stats(subset(matched, shift)) for shift in range(24)]
    direct = masks[0]
    assert all(r["pairs"] == late["pairs"] for r in masks)
    detail = [
        {"window": k, **r}
        for k, r in [("full", control), ("late", late), *enumerate(masks)]
    ]
    full = control["ours_level"]
    actual = late["ours_level"]
    levels = [r["ours_level"] for r in masks]
    verdict = {
        "starts": len(matched),
        "hourly": full,
        "direct": direct["ours_level"],
        "minimum": min(levels),
        "maximum": max(levels),
        "late": actual,
        "above": int(actual > max(levels)),
        "classification": classify([full, actual, *levels], len(matched)),
        "winner_changes": sum(r["winner"] != control["winner"] for r in masks),
        "reversals": sum((x - 0.5) * (full - 0.5) < 0 for x in levels),
        "hourly_winner": control["winner"],
        "late_winner": late["winner"],
    }
    return support, detail, verdict


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("store", type=Path)
    p.add_argument("dest", type=Path)
    args = p.parse_args()
    audit, rotations, result = [], [], []
    for (parameter, unit, site, name), data in recover(args.store).items():
        info = {"parameter": parameter, "unit": unit, "site": site, "name": name}
        support, detail, verdict = evaluate(data)
        assert sum(support.values()) == 24
        audit.append({**info, **support})
        if verdict:
            result.append({**info, **verdict})
            rotations.extend({**info, **row} for row in detail)
    args.dest.mkdir()
    write(args.dest / "counts.csv", audit)
    write(args.dest / "rotation.csv", rotations)
    write(args.dest / "classification.csv", result)
    print(len(audit), len(rotations), len(result))


if __name__ == "__main__":
    main()
