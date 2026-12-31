"""Read verification evidence only after checking both forecast seals."""
from collections import Counter, defaultdict
import gzip
import json
import math
import time

import numpy as np

from prior import DAY, END, KINDS, check, database, digest, ledger, stamp, state
from other import cases, connect, station


def forecasts(dest, report):
    record = json.loads((dest/"other.json").read_bytes())
    path = dest/"other.jsonl.gz"
    check(record["prediction_digest"] == digest(path), "altered predictions")
    release = json.loads((dest/"prior.json").read_bytes())
    report["sealed"] = [r["prediction_digest"] for r in (release, record)]
    result = []
    survey = report["forecast"] = Counter()
    with gzip.open(path) as f:
        for row, raw in zip(cases(dest), f, strict=True):
            extra = json.loads(raw)
            check(all(row[k] == extra[k] for k in ("pub", "issue", "station")), "seal mismatch")
            row.pop("prior")
            for key in ("store", "merged"):
                row[key] = extra[key]
            for m in row["models"]:
                survey[m] += 1
            result.append(row)
    check(len(result) == record["available"]["issued"], "missing sealed records")
    check(len(set((r["pub"], r["station"]) for r in result)) == len(result), "duplicate site")
    report["nominal"] = [stamp(f(r["issue"] for r in result)) for f in (min, max)]
    report["published"] = [stamp(f(r["pub"] for r in result)) for f in (min, max)]
    report["last_lead_hours"] = [round(f((r["targets"][-1]-r["pub"])/3600 for r in result), 3)
                                 for f in (min, max)]
    report["targets_per_issue_site"] = dict(Counter(len(r["targets"]) for r in result))
    report["target_separation_hours"] = dict(Counter(int(n/3600) for r in result
                                                     for n in np.diff(r["targets"])))
    report["scored_at"] = stamp(time.time())
    return result


def live_store(base, names, lower, counts):
    db = connect(base)
    strict = defaultdict(dict)
    latest = defaultdict(dict)
    try:
        for name in names:
            series = station(db, name)
            if series is None:
                counts["missing_stations"] += 1
                continue
            for t, value, receipt in db.execute(
                    "SELECT t,value,fetched_at FROM obs WHERE series_id=? AND t>? AND t<=? "
                    "AND value IS NOT NULL ORDER BY t", (series, lower, END)):
                if not (t <= receipt and math.isfinite(value)):
                    counts["unusable"] += 1
                    continue
                latest[name][t] = value
                if receipt <= END:
                    strict[name][t] = value
                else:
                    counts["late"] += 1
    finally:
        db.close()
    return strict, latest


def archive(path, names, lower, counts):
    db = database(path)
    snapshots = defaultdict(dict)
    try:
        for name, issue, recorded, public, packed in db.execute(
                "SELECT p.site,c.cycle,c.recorded,r.published,b.state FROM baseline_snapshots b "
                "JOIN cycles c USING(cycle,kind) JOIN publication_receipts r USING(cycle,kind) "
                "JOIN points p ON b.point=p.id WHERE c.kind=? AND r.published>? AND "
                "r.published<=? AND p.source='cdec' AND p.parameter='specific_conductance' "
                "AND p.field='ec' AND p.reach='delta' AND p.relation IS NULL "
                "ORDER BY r.published,b.point", (KINDS[0], lower, END)):
            if name not in names:
                continue
            obj, rows = state(packed, issue, recorded, public)
            counts["histories"] += 1
            counts["clock_exclusions"] += obj["history_count"]-len(rows)
            current = snapshots[name]
            for t, v, r in rows:
                if lower < t < public:
                    if t not in current or r > current[t][0]:
                        current[t] = r, v
                    elif r == current[t][0] and v != current[t][1]:
                        current[t] = r, None
    finally:
        db.close()
    counts["conflicting"] = sum(v is None for entries in snapshots.values()
                                for _, v in entries.values())
    return {site:{t:v for t, (_, v) in entries.items() if v is not None}
            for site, entries in snapshots.items()}


def prepare(ledger_path, data, observed, report):
    names = sorted(set(r["station"] for r in observed))
    lower = min(r["pub"] for r in observed)
    survey = report["verification"] = Counter()
    strict, latest = live_store(data, names, lower, survey)
    journal = archive(ledger_path, names, lower, survey)
    for source, library in (("store", strict), ("late_allowed", latest), ("published", journal)):
        survey[source] = sum(len(v) for v in library.values())
        survey[source+"_stations"] = sum(1 for v in library.values() if v)
    for site, records in latest.items():
        target = journal.get(site, {})
        for t in target.keys() & records.keys():
            survey["both"] += 1
            survey["revised"] += int(records[t] != target[t])
    return {"store":strict, "published":journal, "late_allowed":latest}


def match(row, observations, mt, exact):
    pub = row["pub"]
    unique = {}
    targets = [0]*14
    matched = [0]*14
    window = mt[(mt > pub) & (mt <= pub+14*DAY)]
    for i, target in enumerate(row["targets"]):
        day = (target-pub-1)//DAY
        targets[day] += 1
        j = ledger._nearest(window, target)
        if j is None:
            continue
        t = int(window[j])
        shift = target-t
        if exact and shift:
            continue
        attempt = (abs(shift), target, i, day, shift)
        if t not in unique or attempt < unique[t]:
            unique[t] = attempt
    for _, _, _, d, _ in unique.values():
        matched[d] += 1
    if len(unique) < .7*len(row["targets"]):
        return None, "coverage"
    if not all(n and 2*n >= offered for n, offered in zip(matched, targets)):
        return None, "daily"
    times = sorted(unique)
    ii = np.array([unique[t][2] for t in times])
    values = np.array([observations[t] for t in times])
    check(min(times) > pub and len(set(ii)) == len(times), "repeated measurement")
    checks = dict(times=np.array(times), day=np.array([unique[t][3]+1 for t in times]),
                  shift=np.array([unique[t][4] for t in times]), indices=ii, values=values)
    return checks, "ok"


def pairs(records, library, exact, report):
    times = {name:np.array(sorted(v)) for name, v in library.items()}
    result = []
    counts = report["matching"] = Counter()
    offsets = report["target_minus_measurement_s"] = Counter()
    for row in records:
        name = row["station"]
        if name not in times:
            counts["no_evidence"] += 1
            continue
        paired, status = match(row, library[name], times[name], exact)
        counts[status] += 1
        if paired:
            offsets.update(int(t) for t in paired["shift"])
            counts["pairs"] += len(paired["indices"])
            result.append((row, paired))
    return result
