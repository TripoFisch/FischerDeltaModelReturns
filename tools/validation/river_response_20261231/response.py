"""Generate point-flow response experiments solely from pre-issue station ledgers."""

import argparse
from collections import Counter, defaultdict
from contextlib import ExitStack, closing
import hashlib
import json
from pathlib import Path
import zlib

import numpy as np
from fdmr_runner import contest, ledger
from memory import smooth
from predict import DAY, REGIONS, archive
from vintage import vintage

DIGEST = "c4a2dba607ca8515fef0d55f95a5d048ff200666969f9ac1281781bd75c58f66"
MODES = ("family", "release")


def strict_snapshot(db, row, audit):
    issue = row["issue"]
    candidates = db.execute(
        "SELECT state,recorded,published FROM baseline_snapshots b JOIN cycles USING(cycle,kind) "
        "JOIN publication_receipts USING(cycle,kind) JOIN points p ON b.point=p.id "
        "WHERE kind=? AND cycle=? AND source=? AND site=? AND parameter=? AND reach=? AND field=?",
        tuple(row[k] for k in ("kind", "issue", "source", "site", "param", "reach", "field")),
    ).fetchall()
    if len(candidates) != 1:
        raise ValueError("Ambiguous station snapshot")
    raw, recorded, published = candidates[0]
    state = json.loads(raw)
    if (state["unit"] != "m3/s" or state["history_sha256"] != row["frozen"]
            or published != row["pub"] or archive(state, issue, recorded, published) is None):
        raise ValueError("Cannot reproduce original station history")
    data = json.loads(zlib.decompress(bytes.fromhex(state["history_zlib_hex"])))
    t, obs = vintage(db, row, data["rows"], audit)
    if len(t) < 100 or t[0] > issue - 7 * DAY or t[-1] < issue - 21600:
        return None
    if t[-1] > issue or not np.isfinite(obs).all():
        raise ValueError("Future or invalid observation")
    return t, obs


def eligible_tracks(history, row, times, values, mode):
    issue = row["issue"]
    chosen = {}
    for prev in history:
        if not issue - 8 * DAY < prev["pub"] <= issue or prev["issue"] >= issue:
            continue
        if mode == "release" and (not prev["release"] or prev["release"] != row["release"]):
            continue
        for t, q in zip(prev["targets"], prev["forecast"]["issued"]):
            if not max(prev["pub"], issue - 7 * DAY) < t <= min(issue, prev["pub"] + DAY):
                continue
            i = ledger._nearest(times, t)
            if i is None:
                continue
            measured = int(times[i])
            if not max(prev["pub"], issue - 7 * DAY) < measured <= issue:
                continue
            pair = (abs(t - measured), -prev["issue"], t, q, float(values[i]))
            chosen[measured] = min(pair, chosen.get(measured, pair))
    groups = defaultdict(list)
    for _, neg_issue, _, q, value in chosen.values():
        groups[-neg_issue].append((q, value))
    return list(groups.values())


def response(groups):
    if len(groups) < 2 or sum(map(len, groups)) < 36:
        return None
    tracks = [np.asarray(pairs) for pairs in groups]
    means = np.array([x.mean(axis=0) for x in tracks])
    du, dv = np.concatenate([x - m for x, m in zip(tracks, means)]).T
    energy = du @ du
    offset = float(np.median(means[:, 1] - means[:, 0]))
    # A flat prior trajectory gives no way to identify a change in amplitude.
    ratio = min(1., np.sqrt((dv @ dv) / energy)) if energy > 1e-12 else 1.
    slope = np.clip((du @ dv) / energy, 0., 1.) if energy > 1e-12 else 1.
    return offset, float(ratio), float(slope)


def candidate(row, t, obs, groups):
    base = row["forecast"]
    q = np.asarray(base["issued"])
    forecast = {k: base[k] for k in ("issued", "hold", "DSM2") if k in base}
    forecast["strict"] = [float(obs[-1])] * len(q)
    fit = response(groups)
    offset, ratio, slope = fit if fit else (0., 1., 1.)
    h = (np.asarray(row["targets"]) - row["issue"]) / 3600
    fast = q - smooth(h, q)
    for key, correction in (("translate", offset), ("swing", (ratio - 1.) * fast),
                            ("response", offset + (slope - 1.) * fast)):
        proposed = q + correction
        if obs.min() >= 0 and q.min() >= 0:
            proposed = np.maximum(0., proposed)
        forecast[key] = proposed.tolist()
    return dict(row, forecast=forecast, limits=np.quantile(obs, [.1, .9]).tolist(),
                last=int(t[-1]), earlier=len(groups), matches=sum(map(len, groups)), fit=fit)


def generate(path, folder, outputs):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected issued forecast tracks")
    inputs = defaultdict(list)
    for line in path.read_text().splitlines():
        row = json.loads(line)
        if row["param"] != "discharge":
            continue
        row["kind"] = "live:ours" if row["reach"] == "delta" else "live"
        inputs[row["region"]].append(row)
    records = {}
    for region in REGIONS:
        prior = defaultdict(list)
        audit = Counter()
        with closing(contest._read_only(folder / (region + ".sqlite"))) as db:
            for row in sorted(inputs[region], key=lambda r: r["issue"]):
                key = tuple(row[k] for k in ("kind", "source", "site", "reach", "field"))
                past = strict_snapshot(db, row, audit)
                if past:
                    t, obs = past
                    for mode in MODES:
                        groups = eligible_tracks(prior[key], row, t, obs, mode)
                        record = candidate(row, t, obs, groups)
                        outputs[mode].write(json.dumps(record, allow_nan=False, separators=(",", ":")) + "\n")
                        audit[mode + "_fit"] += int(record["fit"] is not None)
                    audit["kept"] += 1
                else:
                    audit["noHistory"] += 1
                prior[key].append(row)
        records[region] = dict(audit)
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("tracks", "ledger", "output"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    args.output.mkdir()
    paths = {mode: args.output / (mode + ".jsonl") for mode in MODES}
    with ExitStack() as stack:
        outputs = {mode: stack.enter_context(path.open("x")) for mode, path in paths.items()}
        audit = generate(args.tracks, args.ledger, outputs)
    receipt = dict(issued=DIGEST, history=audit, files={
        mode: hashlib.sha256(path.read_bytes()).hexdigest() for mode, path in paths.items()})
    (args.output / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(receipt)


if __name__ == "__main__":
    main()
