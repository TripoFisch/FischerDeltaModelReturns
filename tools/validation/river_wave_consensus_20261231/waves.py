"""Evaluate agreement between river forecasts without consulting future readings."""
from collections import Counter
import json
from pathlib import Path
import sys

from offset import PAIR_DIGEST
from pairs import digest, interpolate, releases

OFFSET = "46bbcee8097ad3032fe155430b913944f41c0be309dc2b56f50dff02bdbdb386"
NAMES = ("minimum", "agreement", "travel")
HOUR = 3600


def shrink(signal, disagreement):
    if disagreement == 0:
        return 1.
    return signal ** 2 / (signal ** 2 + disagreement ** 2)


def weights(new, old, interval):
    """Only attenuate the departure from the latest measurement, never reverse it."""
    both = min(1., max(0., old / new)) if new else float(old == 0)
    same = shrink(new, new - old)
    tolerant = 1.
    if interval is not None:
        low, high = interval
        tolerant = shrink(new, max(0., low - old, old - high))
    return both, same, tolerant


def choose(record, issues):
    rows = [(a, b, data[record["point"]], sha) for a, b, data, sha in issues
            if record["point"] in data and max(a, b) <= record["issue"]]
    [(issued, written, current, _)] = [r for r in rows if r[3] == record["sha"]]
    assert (issued, written) == (record["issued"], record["written"])
    prior = [row for row in rows if row[0] < issued]
    if not prior:
        return current, None
    previous = max(r[0] for r in prior)
    [old] = [r for r in prior if r[0] == previous]
    return current, old


def interpolate_change(record, current, prior, when):
    if prior is None:
        return None
    issued, _, previous, _ = prior
    start = record["issue"]
    anchor = interpolate(*current, start, -1)
    before = interpolate(*previous, start, issued)
    forecast = interpolate(*current, when, record["issued"])
    earlier = interpolate(*previous, when, issued)
    if None in (anchor, before, forecast, earlier):
        return None
    # A quarter-hour release need not lie on the provider's hourly clock.
    # Never extend a trajectory beyond either issue's native support.
    edges = [interpolate(*current, when + n * 6 * HOUR, record["issued"]) for n in (-1, 1)]
    interval = None
    if when >= start + 6 * HOUR and None not in edges:
        interval = (min(edges + [forecast]) - anchor, max(edges + [forecast]) - anchor)
    return forecast - anchor, earlier - before, interval


def forecasts(row, record, issues, counts):
    current, prior = choose(record, issues)
    assert row["last"] == current[0][-1]
    counts["starts"] += 1
    if prior is not None:
        counts["with_prior"] += 1
    last = None
    for t, values in row["values"]:
        assert t > record["pub"] and values["hold"] == record["held"]
        target = min(t, row["last"])
        if t <= row["last"]:
            assert values["cnrfc"] == interpolate(*current, target, record["issued"])
        else:
            assert "cnrfc" not in values
        if target != last:
            info = interpolate_change(record, current, prior, target)
            factors = (1., 1., 1.) if info is None else weights(*info)
            assert all(0 <= w <= 1 for w in factors)
            if t <= row["last"]:
                counts["issued"] += 1
                counts["overlap"] += int(info is not None)
                counts["full_edges"] += int(info is not None and info[2] is not None)
            last = target
        for name, factor in zip(NAMES, factors):
            # Bit-for-bit fallback also avoids a subtraction/addition roundoff.
            hold, control = values["hold"], values["change"]
            values[name] = control if factor == 1 else hold + factor * (control - hold)
    row["prior"] = None if prior is None else [prior[0], prior[1], prior[3]]
    return row


def prepare(agency, paired, offset, destination):
    assert digest(paired) == PAIR_DIGEST and digest(offset) == OFFSET
    records = [json.loads(s) for s in paired.read_text().splitlines()]
    keyed = {(r["issue"], r["site"]): r for r in records}
    assert len(keyed) == len(records)
    files = releases(agency, {r["site"]: (r["group"], r["point"]) for r in records})
    destination.mkdir()
    output = destination / "predictions.jsonl"
    counts = Counter()
    with offset.open() as src, output.open("x") as out:
        for line in src:
            row = json.loads(line)
            record = keyed.pop((row["issue"], row["site"]))
            assert all(record[k] == row[k] for k in ("pub", "source", "point", "last"))
            combined = forecasts(row, record, files[record["group"]], counts)
            out.write(json.dumps(combined, separators=(",", ":"), allow_nan=False) + "\n")
    assert not keyed
    receipt = dict(offset=OFFSET, paired=PAIR_DIGEST, output=digest(output), counts=counts)
    (destination / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(receipt)


if __name__ == "__main__":
    prepare(*map(Path, sys.argv[1:]))
