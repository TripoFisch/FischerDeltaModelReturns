"""Measurement and time-block influence for paired errors at one sensor."""

from collections import defaultdict
from datetime import UTC, datetime
from math import fsum, isclose, sqrt

DAY = 86400


def omission(keys, delta, length=1):
    # Calendar blocks may begin before the first measurement. Blocks with
    # no measurements cannot affect the result and are ignored.
    index = defaultdict(list)
    for key, d in zip(keys, delta, strict=True):
        for off in range(length):
            index[key - off].append(d)
    size = len(keys)
    total = fsum(delta)
    choices = [
        ((total - fsum(part)) / (size - len(part)), k)
        for k, part in index.items()
        if len(part) < size
    ]
    if choices:
        low, when = min(choices)
    else:
        low = when = None
    return low, when, len(index) - len(choices)


def assess(rows):
    """Inputs are publication, observation time, value, candidate and control errors."""
    n = len(rows)
    if not n:
        raise ValueError("empty station")
    values = {}
    launch = defaultdict(list)
    repeated = defaultdict(list)
    differences = defaultdict(list)
    obs = []
    candidate = []
    reference = []
    change = []
    pubs = []
    for pub, o, y, a, b in rows:
        if not isclose(y, values.setdefault(o, y), abs_tol=1e-7, rel_tol=1e-10):
            raise ValueError("conflicting value for one reading")
        d = (b - a) * (b + a)
        candidate.append(a * a)
        reference.append(b * b)
        change.append(d)
        obs.append(o)
        pubs.append(pub // DAY)
        repeated[o].append(d)
        launch[pub // DAY].append(d)
        differences[o].append(b - a)

    gap = fsum(change)
    equal = fsum(fsum(d) / len(d) for d in repeated.values()) / len(repeated)
    wins = sum(fsum(d) > 0 for d in launch.values())
    # Both errors change by minus the same correction, cancelling its square.
    weights = {o: 2 * fsum(s) for o, s in differences.items()}
    constant = fsum(weights.values())
    amount = fsum(map(abs, weights.values()))
    factor = fsum(abs(w * values[o]) for o, w in weights.items())
    out = {
        "pairs": n,
        "readings": len(repeated),
        "publication_dates": len(launch),
        "winning_dates": wins,
        "candidate_rmse": sqrt(fsum(candidate) / n),
        "reference_rmse": sqrt(fsum(reference) / n),
        "mse_gain": gap / n,
        "distinct_gain": equal,
        "tie_offset": gap / constant if constant else None,
        "tie_absolute": abs(gap) / amount if amount else None,
        "tie_percent": 100 * abs(gap) / factor if factor else None,
    }
    for p in (1, 2, 5):
        # Cross-check the limiting signed correction by applying it to every
        # prediction, with a single shift shared by all repeats of a reading.
        bias = {
            o: (1 if w > 0 else -1 if w < 0 else 0) * abs(values[o]) * p / 100
            for o, w in weights.items()
        }
        realized = fsum(
            ((b - bias[o]) ** 2 - (a - bias[o]) ** 2) for _, o, _, a, b in rows
        )
        bound = gap - p * factor / 100
        assert isclose(realized, bound, abs_tol=1e-7 * n, rel_tol=1e-9)
        out[f"win_{p}pct"] = bound > 0
    intact = True
    for name, keys, length in (
        ("reading", obs, 1),
        ("launch", pubs, 1),
        ("date", [t // DAY for t in obs], 1),
        ("three_dates", [t // DAY for t in obs], 3),
    ):
        low, key, empty = omission(keys, change, length)
        out[name + "_min_gain"] = low
        out[name + "_empty"] = empty
        if key is None:
            out[name + "_most_influential"] = None
        else:
            instant = datetime.fromtimestamp(
                key if name == "reading" else key * DAY, UTC
            )
            out[name + "_most_influential"] = (
                instant.isoformat() if name == "reading" else instant.date().isoformat()
            )
        intact = intact and not empty and low is not None and low > 0
    out["stable"] = bool(
        gap > 0 and equal > 0 and 2 * wins > len(launch) and intact and out["win_2pct"]
    )
    return out
