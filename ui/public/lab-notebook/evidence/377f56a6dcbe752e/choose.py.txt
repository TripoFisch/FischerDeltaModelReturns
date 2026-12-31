"""Select a point forecast exclusively from errors available before its issue."""
from collections import Counter, defaultdict
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import sys

import numpy as np

from issued import DAY, FIRST, HOUR, sha, strict, unpack
from prospective import CACHE

OPTIONS = ("hold", "issued", "one_dry_gate", "two_dry_gate", "one_change")


def exact(histories, issue, source):
    """Return actual, timely gauge readings only, with no gap filling."""
    seen = {}
    for rows in histories:
        for t, q, flag, fetched in rows:
            if not issue-4*DAY <= t <= issue or fetched > issue:
                continue
            ok = ((source == "usgs" and flag in ("Approved","Provisional")) or
                  (source == "cdec" and flag in (None,"")))
            value = q if ok and q is not None and np.isfinite(q) and q>=0 else None
            if t not in seen or seen[t][0] < fetched:
                seen[t] = (fetched, value)
            elif seen[t][0] == fetched and seen[t][1] != value:
                seen[t] = (fetched, None)
    return {t:v for t, (_,v) in seen.items() if v is not None}


def matched(history, issue, measurements):
    """Deduplicate by the latest eligible earlier publication per measurement."""
    best = {}
    for r in history:
        if not issue-5*DAY <= r["pub"] <= issue or r["issue"] >= issue:
            continue
        for i, t in enumerate(r["targets"]):
            if t not in measurements or not r["pub"] < t <= min(issue, r["pub"]+DAY) or t < issue-4*DAY:
                continue
            stamp = r["pub"], r["issue"]
            if t in best and stamp <= best[t][0]:
                continue
            error = np.array([r["forecast"][k][i]-measurements[t] for k in OPTIONS])
            best[t] = stamp, error
    if not best:
        return np.empty((0, len(OPTIONS)))
    return np.stack([best[t][1] for t in sorted(best)])


def select(errors):
    if len(errors) < 6:
        return "issued", np.array([float(k=="issued") for k in OPTIONS])
    sse = (errors**2).sum(axis=0)
    if sse.min() == 0:
        weights = (sse == 0).astype(float)
    else:
        weights = sse.min()/sse
    return OPTIONS[int(np.argmin(sse))], weights/weights.sum()


def trigger(up, ratio):
    cutoff = -13*ratio
    hours = np.arange(FIRST, 1)
    traveling, earlier = up[hours>cutoff], up[hours<=cutoff]
    if len(earlier) <= 6 or len(traveling) < 1:
        raise ValueError("Wave interval outside history")
    diff = earlier[6:]-earlier[:-6]
    noise = 1.4826*np.median(abs(diff-np.median(diff)))
    excess = np.max(traveling)-np.max(earlier)
    return bool(excess > 0), bool(excess > 3*noise)


def estimate(row, up, ratio, errors):
    forecast = row["forecast"]
    winner, weights = select(errors)
    pulse, high = trigger(up, ratio)
    dry = row["weights"]["one"]["dry"]
    first = np.array(row["targets"]) <= row["pub"]+DAY
    original = np.array(forecast["issued"])
    chosen = np.array(forecast[winner])
    mixed = weights @ np.array([forecast[k] for k in OPTIONS])
    gate = np.array(forecast["one_dry_gate"])
    change = np.array(forecast["one_change"])
    zero = np.zeros_like(gate)
    edits = dict(winner=chosen, pool=mixed, wave=mixed, robust=mixed, robustWinner=chosen, surge=mixed)
    if dry:
        edits["wave"] = gate if pulse else zero
        edits["robust"] = edits["robustWinner"] = gate if high else zero
        edits["surge"] = change if high else zero
    for k, values in edits.items():
        adjusted = np.where(first, values, original)
        assert np.array_equal(adjusted[~first], original[~first])
        forecast[k] = adjusted.tolist()
    return dict(matched=len(errors), winner=winner, dry=dry,
                wave=dry and pulse, robust=dry and high)


def prior_rows(db, launch, station, cache):
    """Recreate both the public snapshot hash and its nominal pre-issue trajectory."""
    data = launch["points"][station]
    origin = launch["issue"]
    encoded, = db.execute("SELECT state FROM baseline_snapshots WHERE kind='live' AND cycle=? AND point=?",
                          (origin, data["pid"])).fetchone()
    readings, digest = unpack(encoded, origin, launch["recorded"])
    if digest != data["frozen"]:
        raise ValueError("Changed evidence")
    histories = [readings]+[cache[k] for k in data["earlier"]]
    past, _ = strict(origin, data["source"], histories)
    if past is None or any(past[k]!=data[k] for k in past):
        raise ValueError("Pre-issue input changed")
    cache[digest] = [r for r in readings if r[0] >= origin+(FIRST-2)*HOUR]
    return exact(histories, origin, data["source"])


def freeze(dbfile, inputs, previous, dest):
    v = Path(__file__).resolve().parents[1]
    receipt = json.loads((v/"cache_signal_20261231/freeze.json").read_bytes())
    inv = json.loads((v/"cache_issues_20261231/inventory.json").read_bytes())
    if sha(dbfile) != inv["ledgerSHA256"] or sha(inputs) != inv["clocksSHA256"]:
        raise ValueError("Ledger or inputs changed")
    if sha(previous) != receipt["estimateSHA256"]:
        raise ValueError("Forecast file changed")
    past, archives = defaultdict(list), defaultdict(dict)
    details = defaultdict(Counter)
    dest.mkdir(mode=0o700)
    file = dest/"estimates.jsonl"
    with closing(sqlite3.connect(dbfile.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        with inputs.open() as launches, previous.open() as estimates, file.open("x") as out:
            for line in launches:
                launch = json.loads(line)
                for k in launch["pairs"]:
                    row = json.loads(next(estimates))
                    pair = inv["map"][k]
                    if (row["pair"],row["issue"],row["pub"]) != (k,launch["issue"],launch["pub"]):
                        raise ValueError("Mismatched public launch")
                    data = prior_rows(db, launch, pair["downstream"], archives[k])
                    errors = matched(past[k], launch["issue"], data)
                    past[k].append(row)
                    info = estimate(row, np.array(launch["points"][pair["upstream"]]["history"]),
                                    pair["metres"]/inv["map"][CACHE]["metres"], errors)
                    ctr = details[k]
                    ctr.update({m:int(info[m]) for m in ("dry","wave","robust")})
                    ctr["starts"] += 1
                    ctr["readings"] += len(errors)
                    ctr["empty"] += int(len(errors) < 6)
                    if len(errors) >= 6:
                        ctr[info["winner"]] += 1
                    row["selection"] = info
                    out.write(json.dumps(row, separators=(",", ":"), allow_nan=False)+"\n")
            if next(estimates, ""):
                raise ValueError("Extra earlier forecasts")
    file.chmod(0o400)
    counts = {k:v["starts"] for k,v in details.items()}
    if counts!=receipt["counts"]:
        raise ValueError("Incomplete forecasts")
    with (dest/"selection.json").open("x") as f:
        json.dump(dict(counts=counts, support=details, estimateSHA256=sha(file),
                       prior=receipt["estimateSHA256"]), f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    freeze(*(Path(p) for p in sys.argv[1:]))
