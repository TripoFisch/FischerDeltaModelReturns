"""Isolate river guidance changes using station snapshots available by the nominal start."""
from collections import Counter, defaultdict
from contextlib import closing
from pathlib import Path
import argparse
import json

import numpy as np
from fdmr_runner import contest
from pairs import DAY, FORECASTS, digest, interpolate, releases
from response import strict_snapshot

PAIR_DIGEST = "40ad39b4a5861b3ea10679fddd5c839d019e6bb5f0ca07bbd524155e113fbdd4"


def earlier(starts, row, t, y):
    """Use each actual timestamp once, under an eligible earlier forecast."""
    lower, upper = row["issue"] - 7 * DAY, row["issue"]
    values = dict(zip(t, y))
    matches = {}
    for prev, times, flows in starts:
        if prev["issue"] >= upper or prev["pub"] > upper or prev["issue"] + 2 * DAY < lower:
            continue
        assert max(prev["written"], prev["issued"]) <= prev["issue"]
        for when, flow in zip(times, flows):
            if (when not in values or when < lower or when > upper or when <= prev["pub"]
                    or not DAY <= when - prev["issue"] <= 2 * DAY):
                continue
            key = prev["issued"], prev["issue"]
            if when not in matches or matches[when][0] < key:
                matches[when] = (key, float(values[when] - flow), float(values[when] - prev["held"]))
    grouped = defaultdict(list)
    for (issued, _), err, held in matches.values():
        grouped[issued].append((err, held))
    return [np.asarray(matched) for matched in grouped.values() if len(matched) >= 12]


def estimate(groups, delta):
    if len(groups) < 2:
        return 0., 1.
    offsets = np.array([np.median(m[:, 0]) for m in groups])
    shift = 0.
    if np.mean(offsets * delta > 0.) >= .75:
        shift = np.sign(delta) * min(abs(delta), abs(np.median(offsets)))
    raw, hold = np.median([np.mean(abs(m), axis=0) for m in groups], axis=0)
    return float(shift), float(hold / (raw + hold)) if raw + hold > 0 else 1.


def alternatives(row, groups, times, flows, nonnegative):
    origin = row["issue"]
    ref = row["held"]
    anchor = interpolate(times, flows, origin, -1)
    if anchor is None:
        raise ValueError("Missing provider start")
    gap = ref - anchor
    learned, w = estimate(groups, gap)
    resulting = []
    shared = {t: (model, agency) for t, model, agency in row["grid"]}
    high = 0.
    i = 0
    # Calculate the actual last provider value even if the release ledger
    # becomes sparse and misses its exact timestamp.
    issued = dict(row["long"])
    for target in sorted(set(issued) | {times[-1]}):
        model = issued.get(target)
        if target <= times[-1]:
            supplied = interpolate(times, flows, target, row["issued"])
            if supplied is None:
                raise ValueError("Unequal provider support")
            if model is not None:
                assert shared[target] == (model, supplied)
            while i < len(times) and times[i] <= target:
                if times[i] > origin:
                    high = max(high, abs(flows[i] - anchor))
                i += 1
            high = max(high, abs(supplied - anchor))
            prior = max(0., 1. - (target - origin) / DAY)
            raw_join = supplied + prior * gap
            lasting = supplied + np.sign(gap) * max(abs(gap) * prior, abs(gap) - high)
            translated = raw_join + (1. - prior) * learned
            reliable = w * raw_join + (1. - w) * ref
            results = dict(join=raw_join, history=translated, change=lasting, reliability=reliable)
            if nonnegative:
                results = {key: max(value, 0.) for key, value in results.items()}
        if model is None:
            continue
        future = dict(results)
        if target <= times[-1]:
            future["cnrfc"] = supplied
        resulting.append((target, dict(sturgeon=model, hold=ref, original_hold=row["published_hold"], **future)))
    return resulting, dict(eligible=len(groups), learning=learned, weight=w)


def generate(series, folder, tracks, db):
    assert digest(series) == PAIR_DIGEST and digest(tracks) == FORECASTS
    records = [json.loads(line) for line in series.read_text().splitlines()]
    requests = {r["site"]: (r["group"], r["point"]) for r in records}
    providers = releases(folder, requests)
    snapshot = {}
    for line in tracks.read_text().splitlines():
        row = json.loads(line)
        if row["region"] == "sf-bay-delta" and row["site"] in requests:
            snapshot[row["issue"], row["site"]] = row
    history = defaultdict(list)
    audit = Counter()
    for r in sorted(records, key=lambda x: (x["issue"], x["site"])):
        old = snapshot[r["issue"], r["site"]]
        t, y = strict_snapshot(db, old, audit)
        assert old["reach"] == r["reach"] and t[-1] <= r["issue"] and y[-1] == r["held"]
        selected = [v for v in providers[r["group"]] if v[-1] == r["sha"]]
        assert len(selected) == 1
        issued, written, data, _ = selected[0]
        assert (issued, written) == (r["issued"], r["written"]) and max(issued, written) <= r["issue"]
        times, flows = data[r["point"]]
        past = history[r["site"]]
        groups = earlier(past, r, t, y)
        candidates, fit = alternatives(r, groups, times, flows, y.min() >= 0 and min(flows) >= 0.)
        past.append((r, times, flows))
        meta = {k: r[k] for k in ("issue", "pub", "site", "source", "point", "check", "last")}
        yield dict(meta, fit=fit, limits=np.quantile(y, [.1, .9]).tolist(), values=candidates)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("pairs", "agency", "tracks", "ledger", "destination"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    args.destination.mkdir()
    out = args.destination / "offset.jsonl"
    support = defaultdict(Counter)
    with closing(contest._read_only(args.ledger.resolve())) as db, out.open("x") as f:
        for row in generate(args.pairs, args.agency, args.tracks, db):
            stats = support[row["site"]]
            stats["starts"] += 1
            for key, test in (("past", row["fit"]["eligible"] >= 2), ("history", row["fit"]["learning"] != 0),
                              ("trust", row["fit"]["weight"] < 1)):
                stats[key] += int(test)
            f.write(json.dumps(row, allow_nan=False, separators=(",", ":")) + "\n")
    receipt = dict(issued=PAIR_DIGEST, output=digest(out), support=support)
    (args.destination / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(receipt)


if __name__ == "__main__":
    main()
