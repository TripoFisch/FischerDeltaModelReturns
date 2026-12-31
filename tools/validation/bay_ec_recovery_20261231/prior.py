"""Reconstruct the gauge forecast without opening any verification database."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
import gzip
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import sys
import time
import zlib

import numpy as np

from bounds import issue_rules, LIMIT
from contrast import stamp
from horizon import design, SPEEDS
from fdmr_runner import baseline_archive, ledger


DAY = 86400
END = int(datetime(2026, 12, 31, tzinfo=timezone.utc).timestamp())
STOP = END-14*DAY
KINDS = ("live:ours", "live")
FIELDS = ("hold", "week", "four", "recentered", "ratio", "anchored", "weighted")
P = Path(__file__).resolve().parent


def check(ok, text):
    if not ok:
        raise ValueError(text)


def database(path):
    return sqlite3.connect(Path(path).resolve().as_uri()+"?mode=ro&immutable=1", uri=True)


def encode(item):
    return (json.dumps(item, sort_keys=True, separators=(",", ":"), allow_nan=False)+"\n").encode()


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for part in iter(lambda:f.read(1048576), b""):
            h.update(part)
    return h.hexdigest()


def save(path, record):
    with path.open("x") as f:
        json.dump(record, f, indent=2, allow_nan=False)
        f.write("\n")


def state(encoded, cycle, capture, published):
    obj = json.loads(encoded)
    check(obj["schema"] == 1 and obj["unit"] == "uS/cm" and obj["relation"] is None, "quantity")
    check(0 < obj["origin"] <= cycle <= capture == obj["captured_at"] <= published, "capture")
    raw = zlib.decompress(bytes.fromhex(obj["history_zlib_hex"]))
    check(hashlib.sha256(raw).hexdigest() == obj["history_sha256"], "history mismatch")
    data = json.loads(raw)
    check(data["unit"] == "uS/cm" and obj["history_count"] == len(data["rows"]), "history shape")
    prior = 0
    readings = []
    for t, value, _, fetched in data["rows"]:
        check(prior < t <= obj["origin"] and 0 < fetched <= capture and math.isfinite(value),
              "measurement evidence")
        prior = t
        if t <= fetched:
            readings.append((t, float(value), fetched))
    return obj, readings


def merge(*histories):
    unique = {}
    for records in histories:
        for t, value, fetched in records:
            if t not in unique or fetched > unique[t][1]:
                unique[t] = value, fetched
            elif fetched == unique[t][1] and value != unique[t][0]:
                unique[t] = None, fetched
    return [(t, *unique[t]) for t in sorted(unique) if unique[t][0] is not None]


def before(rows, cycle, latest):
    return [(t, v, r) for t, v, r in rows if cycle-7*DAY <= t < cycle and t <= r <= latest]


def fit(rows, start, axis):
    """Use actual measurement times even when hourly observations fall between model steps."""
    if len(rows) < 2:
        return None, "empty"
    times = np.array([r[0] for r in rows])
    values = np.array([r[1] for r in rows])
    cadence = int(Counter(np.diff(times)).most_common(1)[0][0])
    if cadence not in (900, 3600):
        return None, "cadence"
    step = cadence//900
    if len(rows) < .70*(7*DAY//cadence):
        return None, "coverage"
    if start-times[-1] > 21600:
        return None, "stale"
    check(times.min() >= start-7*DAY and times.max() < start, "unsealed measurement")
    check(((times-start) % 900 == 0).all() and ((axis-start) % 900 == 0).all(), "grid")
    ids = ((times-start)//900)+672
    target = ((axis-start)//900)+672
    observed = np.full((672, 2), np.nan)
    observed[ids, 0] = values
    bounded, fallback, truncations, withheld = issue_rules(observed, 672, ids, target, step)
    x = design((times-start)/3600., SPEEDS["harmonics"])
    y = design((axis-start)/3600., SPEEDS["harmonics"])
    coeff = np.linalg.lstsq(x, values, rcond=None)[0]
    full = y @ coeff
    recent = times >= start-25*3600
    change = 0. if fallback else float(np.mean((values-x@coeff)[recent]))
    adjusted = full+change
    check(np.allclose(np.clip(adjusted, 0., LIMIT), bounded[:, 1], atol=1.e-8, rtol=0),
          "archived replay differs from the registered method")
    pred = np.column_stack([bounded[:, 0], np.full(len(axis), np.mean(values)),
                            full, adjusted, bounded[:, 3:6]])
    return dict(n=len(rows), cadence=cadence, fallback=bool(fallback), truncations=truncations,
                withheld=withheld, newest=rows[-1][0], receipt=max(r[2] for r in rows),
                input_sha256=hashlib.sha256(encode(rows)).hexdigest(),
                pred={s:pred[:, j].tolist() for j, s in enumerate(FIELDS)}), "ok"


def identity(made, cycle):
    index = ledger._made(made)
    check(ledger.stamp(index["now"]) == cycle, "cycle differs from release")
    delta = next(e for e in index["reaches"] if e["id"] == "delta")
    return (index["version"], index.get("publication_token"), index.get("release"),
            delta["now"], delta["flow_source"].split()[-1])


def paired(cycle, pub, versions):
    if set(versions) != set(KINDS):
        return "missing_branch"
    first, second = [versions[k] for k in KINDS]
    if not all(cycle <= record[0] <= pub for record in (first, second)):
        return "invalid_clock"
    a, b = [identity(record[1], cycle) for record in (first, second)]
    if a[0] != "ours" or b[0] != "dsm2":
        return "version"
    if not a[1] or not b[1]:
        return "missing_token"
    if a[1:] != b[1:]:
        return "source_mismatch"
    return None


def model_cases(db, site_ids, issue):
    store = defaultdict(dict)
    for point, kind, t, value in db.execute(
            "SELECT point,kind,t,value FROM predictions WHERE cycle=? AND kind IN (?,?) "
            "ORDER BY point,kind,t", (issue, *KINDS)):
        if point in site_ids and value is not None and math.isfinite(value):
            store[point].setdefault(kind, {})[t] = value
    return store


def recent(histories, t):
    for pub, rows in reversed(histories):
        if pub < t:
            return before(rows, t, t-1), pub
    return [], 0


def forecast_rows(db, audit):
    sites = dict(db.execute(
        "SELECT id,site FROM points WHERE source='cdec' AND parameter='specific_conductance' "
        "AND field='ec' AND reach='delta' AND relation IS NULL"))
    audit["point_count"] = len(sites)
    audit["station_codes"] = sorted(set(sites.values()))
    audit["velocities"] = [list(r) for r in db.execute(
        "SELECT DISTINCT source,parameter,field FROM points WHERE parameter LIKE '%current%' "
        "OR field IN ('u','v','velocity','speed','direction') OR parameter LIKE '%velocity%'")]
    releases = defaultdict(dict)
    for cycle, pub, kind, recorded, made in db.execute(
            "SELECT c.cycle,published,kind,c.recorded,c.made FROM cycles c "
            "JOIN publication_receipts USING(cycle,kind) WHERE kind IN (?,?) AND published<=? "
            "ORDER BY published,cycle", (*KINDS, STOP)):
        releases[pub, cycle][kind] = (recorded, made)
    audit["available_issues"] = len(releases)
    histories = defaultdict(list)
    keys = audit["events"] = Counter()
    for (pub, issue), branches in releases.items():
        own = {}
        if KINDS[0] in branches:
            recorded = branches[KINDS[0]][0]
            for pid, packed in db.execute(
                    "SELECT point,state FROM baseline_snapshots WHERE cycle=? AND kind=? ORDER BY point",
                    (issue, KINDS[0])):
                if pid in sites:
                    obj, rows = state(packed, issue, recorded, pub)
                    keys["verified_histories"] += 1
                    keys["clock_exclusions"] += obj["history_count"]-len(rows)
                    own[pid] = (obj, rows)
        skip = paired(issue, pub, branches)
        if skip:
            keys[skip] += 1
        else:
            keys["eligible_releases"] += 1
            pairs = model_cases(db, sites, issue)
            unique = Counter(sites[k] for k in pairs)
            for point, sources in pairs.items():
                name = sites[point]
                if unique[name] > 1:
                    keys["ambiguous_site"] += 1
                    continue
                if len(sources) != 2:
                    keys["one_branch"] += 1
                    continue
                a, b = [sources[k] for k in KINDS]
                if set(a) != set(b):
                    keys["target_mismatch"] += 1
                    continue
                times = np.array(sorted(t for t in a if pub < t <= pub+14*DAY), dtype=int)
                if not len(times):
                    keys["no_future"] += 1
                    continue
                keys["paired_site_issues"] += 1
                issued = dict(sturgeon=[a[t] for t in times], dsm2=[b[t] for t in times])
                prior, prior_pub = recent(histories[name], issue)
                if prior:
                    check(prior_pub < issue, "late publication")
                candidate, status = fit(prior, issue, times)
                keys["prior_"+status] += 1
                later = None
                if point in own:
                    obj, observed = own[point]
                    archived = list(zip(*(baseline_archive.predict(obj, int(t), pub) for t in times)))
                    for key, baseline in zip(("filed_hold", "filed_tide", "filed_residual"), archived):
                        if all(e is not None for e in baseline):
                            issued[key] = baseline
                    rows = before(observed, issue, pub)
                    later, status2 = fit(rows, issue, times)
                    keys["capture_"+status2] += 1
                else:
                    keys["no_capture"] += 1
                yield dict(station=name, point=point, issue=issue, pub=pub, prior_pub=prior_pub,
                           prior=prior, nominal=candidate, capture=later, targets=times.tolist(),
                           models=issued)
        for point, (_, rows) in own.items():
            histories[sites[point]].append((pub, rows))


def main(ledger_file, dest):
    check(not dest.exists(), "private input already exists")
    db = database(ledger_file)
    report = dict(asof=stamp(END), latest_eligible=stamp(STOP))
    try:
        with dest.open("xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as output:
            for row in forecast_rows(db, report):
                output.write(encode(row))
    finally:
        db.close()
    report.update(prediction_digest=digest(dest), frozen=stamp(time.time()))
    return report


if __name__ == "__main__":
    ledger_path, destination = map(Path, sys.argv[1:3])
    result = main(ledger_path, destination/"cases.jsonl.gz")
    save(destination/"prior.json", result)
    print(result["events"])
