"""Verify individual issued station records with no model reruns or simulated evidence."""
import argparse
from collections import Counter
from contextlib import closing
import json
import math
from pathlib import Path
import time

import numpy as np

from fdmr_runner import baseline_archive, contest, issued_hours, ledger

HOUR = 3600
START = 1798679700


class Observations(contest._Observations):
    """Recognize only known unflagged readings and USGS provisional or approved ones."""

    def __init__(self, db, approved_only):
        super().__init__(db)
        self.approved_only = approved_only

    def values(self, source, site, parameter, start, end, present=False):
        rows = super().values(source, site, parameter, start, end, present)
        counts = Counter(r.t for r in rows)
        return [r for r in rows if counts[r.t] == 1 and (
            (source != "usgs" and r.qualifier in (None, "")) or
            (source == "usgs" and (r.qualifier == "Approved" or (
                not self.approved_only and r.qualifier == "Provisional"))))]


def frozen_hold(value, issue, recorded, published, target):
    """Do not reconstruct the initial reading from today's revised station record."""
    try:
        state = json.loads(value)
        if state["origin"] != issue or state["captured_at"] != recorded or recorded > published:
            return None
        estimate = baseline_archive.predict(state, target, published)[0]
        return estimate if estimate is not None and math.isfinite(estimate) else None
    except (TypeError, ValueError, KeyError):
        return None


def errors(values):
    if not values:
        return None
    data = np.asarray(values, dtype=float)
    return {"hours": len(data), "rmse": float(np.mean(data**2)**0.5),
            "mae": float(np.mean(abs(data)))}


def blocks(issue, published, stop, hourly, ts, obs, reference, held):
    """Independent of the order of targets. A reading can enter once per issue and point."""
    result = []
    seen = set()
    for day in range(3, 15):
        hours = range((day - 1)*24 + 1, day*24 + 1)
        row = {"day": day, "available": 0, "blocks": 0, "eligibleBlocks": 0}
        full, sparse, rival, frozen, selected, selected_rival = [], [], [], [], [], []
        for h in range(hours.start, hours.stop, 6):
            if issue + (h+5)*HOUR + ledger.MATCH_S > stop:
                continue
            row["eligibleBlocks"] += 1
            pairs = []
            for hour in range(h, h+6):
                target = issue + hour * HOUR
                if target <= published or target not in hourly:
                    continue
                idx = ledger._nearest(ts, target)
                if idx is None or ts[idx] <= published or ts[idx] > stop:
                    continue
                t = int(ts[idx])
                if t in seen or not math.isfinite(obs[idx]) or not math.isfinite(hourly[target]):
                    continue
                seen.add(t)
                pairs.append((target, float(obs[idx]), hourly[target] - float(obs[idx])))
            row["available"] += len(pairs)
            if len(pairs) < 6:
                continue
            row["blocks"] += 1
            full.extend(item[2] for item in pairs)
            sparse.append(pairs[-1][2])
            for target, measured, err in pairs:
                v = reference.get(target)
                if v is not None and math.isfinite(v):
                    rival.append(v - measured)
                    selected_rival.append(err)
                baseline = held(target)
                if baseline is not None:
                    frozen.append(baseline - measured)
                    selected.append(err)
        if row["eligibleBlocks"]:
            row.update(hourly=errors(full), sparse=errors(sparse), dsm2=errors(rival),
                       matchedDsm2=errors(selected_rival), hold=errors(frozen), matchedHold=errors(selected))
            result.append(row)
    return result


def reference_id(metadata):
    delta = [r for r in metadata.get("reaches", []) if r.get("id") == "delta"]
    if len(delta) == 1 and delta[0].get("now") and (delta[0].get("flow_source") or "").strip():
        return delta[0]["now"], delta[0]["flow_source"].split()[-1]
    return None


def check(db, observations, packet, stop):
    issue = packet["issue"]
    if not START <= issue < START + 30*86400:
        raise ValueError("outside the registered cohort")
    made, recorded = {}, {}
    for kind, blob, stamp in db.execute(
            "SELECT kind,made,recorded FROM cycles WHERE cycle=? AND kind in ('live','live:ours')", (issue,)):
        made[kind], recorded[kind] = ledger._made(blob), stamp
    index = {"now": issue, "publication_token": made["live"]["publication_token"]}
    extra, published = issued_hours.confirmed(packet, db, index)
    if (published != packet["published"] or published > stop or issue > published
            or any(not 0 < v <= published for v in recorded.values())
            or made["live:ours"].get("version") != "ours" or made["live"].get("version") != "dsm2"):
        raise ValueError("ineligible receipt")
    series = {}
    for kind, rows in extra["rows"].items():
        for pid, values in rows:
            series[kind, pid] = {issue + h*HOUR: v for h, v, _ in values}
    for kind, point, target, value in db.execute(
            "SELECT kind,point,t,value FROM predictions WHERE cycle=? AND kind IN ('live','live:ours') "
            "AND t BETWEEN ? AND ?", (issue, issue, issue + 336*HOUR)):
        if target in series[kind, point]:
            raise ValueError("duplicate target")
        series[kind, point][target] = value
    hold = {(k, p): s for k, p, s in db.execute(
        "SELECT kind,point,state FROM baseline_snapshots WHERE cycle=?", (issue,))}
    origin = reference_id(made["live"])
    same_reference = (origin is not None and origin == reference_id(made["live:ours"])
                      and made["live"].get("model_version") == made["live:ours"].get("model_version"))
    audit = Counter()
    if not same_reference:
        audit["noMatchedReference"] += 1
    output = []
    for point, reach, source, site, param, relation, field in db.execute(
            "SELECT id,reach,source,site,parameter,relation,field FROM points ORDER BY id"):
        kind = "live:ours" if reach == "delta" else "live"
        forecasts = series.get((kind, point))
        if not forecasts:
            continue
        audit["stationMappings"] += 1
        if stop < issue + 54*HOUR + ledger.MATCH_S:
            continue
        what, ts, values = ledger._readings(observations, source, site, param, relation, issue, stop)
        unit = "mg/L" if relation else observations.unit(source, site, param)
        if not unit:
            audit["noUnit"] += 1
            continue
        ref = series.get(("live", point), {}) if reach == "delta" and same_reference else {}
        state = hold.get((kind, point))
        when = recorded[kind]
        days = blocks(issue, published, stop, forecasts, ts, values, ref,
                      lambda t, record=state, stamp=when: frozen_hold(record, issue, stamp, published, t))
        audit["fullBlocks"] += sum(d["blocks"] for d in days)
        audit["incompleteBlocks"] += sum(d["eligibleBlocks"] - d["blocks"] for d in days)
        output.append(dict(point=point, reach=reach, source=source, site=site, parameter=what,
                           field=field, unit=unit, proxy=bool(relation), days=days))
    return dict(issue=issue, published=published, digest=packet["sha256"], asOf=stop,
                versions={k: m.get("model_version") for k, m in made.items()},
                noProvisionalUSGS=observations.approved_only, audit=dict(audit), points=output)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("store", type=Path)
    p.add_argument("record", type=Path)
    p.add_argument("cutoff", type=int)
    p.add_argument("--exclude-provisional", action="store_true")
    args = p.parse_args()
    if args.cutoff > time.time():
        p.error("future verification cutoff")
    with closing(contest._read_only(args.store / "ledger/sf-bay-delta.sqlite")) as db, \
         closing(contest._read_only(args.store / "fdmr.sqlite")) as obs:
        verified = check(db, Observations(obs, args.exclude_provisional),
                         json.loads(args.record.read_bytes()), args.cutoff)
    print(json.dumps(verified, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
