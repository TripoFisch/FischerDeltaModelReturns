"""Offline issued-ledger-only candidate generator. No verification database is opened."""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
import hashlib
import json
from pathlib import Path
import zlib

import numpy as np
from fdmr_runner import contest, ledger
from memory import generate

BAY = "sf-bay-delta"
REGIONS = (BAY, "rhine-meuse", "columbia", "ny-harbor", "puget-sound")
DAY = 86400
START, END = 1796083200, 1798675200
DIRECTIONS = {"discharge": "river", "specific_conductance": "salt", "salinity": "salt"}
UNITS = {"discharge": "m3/s", "specific_conductance": "uS/cm", "salinity": "psu"}


def archive(state, issue, recorded, published):
    payload = zlib.decompress(bytes.fromhex(state["history_zlib_hex"]))
    if hashlib.sha256(payload).hexdigest() != state["history_sha256"]:
        raise ValueError("Snapshot digest mismatch")
    j = json.loads(payload)
    rows = j["rows"]
    if not (state["origin"] == min(issue, recorded) == issue and state["captured_at"] == recorded <= published):
        raise ValueError("Unexpected capture clock")
    if len(rows) != state["history_count"] or j["unit"] != state["unit"]:
        raise ValueError("Inconsistent capture")
    if any(t > issue or fetched > recorded for t, _, _, fetched in rows):
        raise ValueError("History after issue or capture")
    t = np.asarray([(x[0] - issue) / 3600 for x in rows])
    v = np.asarray([x[1] for x in rows])
    if not np.isfinite(v).all() or np.any(np.diff(t) <= 0):
        raise ValueError("Malformed observation history")
    if len(t) < 100 or t[0] > -168 or t[-1] < -6 or state["persistence"] is None:
        return None
    if float(state["persistence"]) != v[-1]:
        raise ValueError("Captured baseline differs from last available reading")
    return t, v


def reference(info):
    d = next((r for r in info["reaches"] if r["id"] == "delta"), None)
    if d and d.get("now") and d.get("flow_source"):
        return d["now"], d["flow_source"].split()[-1]
    return None


def read_cycle(db, issue, kind, points):
    values = defaultdict(dict)
    for pid, ts, value in db.execute(
            "SELECT point,t,value FROM predictions WHERE cycle=? AND kind=? ORDER BY point,t",
            (issue, kind)):
        if pid not in points or value is None or not np.isfinite(value):
            continue
        key = points[pid]
        mapping = values[key]
        mapping[ts] = (pid, value) if ts not in mapping else None
    return values


def predict(db, region, audit):
    points = {pid: (reach, source, site, param, field)
              for pid, reach, source, site, param, field in db.execute(
                  "SELECT id,reach,source,site,parameter,field FROM points")
              if param in DIRECTIONS and source != "ispra"}
    clocks = {(issue, kind): (recorded, pub, ledger._made(made)) for issue, kind, recorded, pub, made in db.execute(
        "SELECT cycle,kind,recorded,published,made FROM cycles JOIN publication_receipts USING(cycle,kind) "
        "WHERE kind IN ('live','live:ours') AND cycle >= ? AND published < ? ORDER BY published,cycle",
        (START, END)) if issue <= recorded <= pub}
    taken = set()
    for (issue, kind), (recorded, pub, info) in clocks.items():
        native = kind == "live:ours"
        if native:
            other = clocks.get((issue, "live"))
            if (not other or region != BAY or other[1] != pub or not info or info.get("version") != "ours"
                    or other[2].get("version") != "dsm2" or not reference(info)
                    or reference(info) != reference(other[2])):
                audit["incompatibleDeltaIssue"] += 1
                continue
        needed = {pid: key for pid, key in points.items() if (key[0] == "delta") == native
                  and (issue // DAY, key) not in taken}
        if not needed:
            continue
        values = read_cycle(db, issue, kind, needed)
        rival = read_cycle(db, issue, "live", needed) if native else {}
        for key, rows in values.items():
            reach, source, site, param, field = key
            if not rows.get(issue):
                audit["missingAnchor"] += 1
                continue
            pid, anchor = rows[issue]
            raw = db.execute("SELECT state FROM baseline_snapshots WHERE cycle=? AND kind=? AND point=?",
                             (issue, kind, pid)).fetchone()
            if not raw:
                audit["missingPreissueCapture"] += 1
                continue
            state = json.loads(raw[0])
            if state["unit"] != UNITS[param]:
                raise ValueError("Units mismatch")
            past = archive(state, issue, recorded, pub)
            if past is None:
                audit["inadequatePast"] += 1
                continue
            prior_t, history = past
            ts = sorted(t for t, pair in rows.items() if pair and t >= issue and pair[0] == pid
                        and t <= pub + 14 * DAY and (not native or rival.get(key, {}).get(t)))
            if not ts or ts[0] != issue or not any(t > pub for t in ts):
                audit["noCommonFuture"] += 1
                continue
            taken.add((issue // DAY, key))
            h = (np.array(ts) - issue) / 3600
            q = np.array([rows[t][1] for t in ts])
            scenario, count = generate(DIRECTIONS[param], state, prior_t, history, h, q)
            predictions = {"issued": q, "hold": np.full_like(q, history[-1])}
            if native:
                predictions["DSM2"] = np.array([rival[key][t][1] for t in ts])
            predictions.update(scenario)
            if not all(np.isfinite(v).all() for v in predictions.values()):
                raise ValueError("Nonfinite prediction")
            targets = np.array(ts) > pub
            audit["accepted"] += 1
            if count:
                audit["analogsFound"] += 1
            yield dict(region=region, issue=issue, pub=pub, reach=reach, source=source, site=site, param=param,
                       field=field, frozen=state["history_sha256"], release=info.get("release"), analogs=count,
                       limits=np.quantile(history, [0.10, 0.90]).tolist(), targets=np.array(ts)[targets].tolist(),
                       forecast={k: v[targets].tolist() for k, v in predictions.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    audits = {}
    with args.output.open("x", encoding="utf8") as f:
        for region in REGIONS:
            audits[region] = Counter()
            with closing(contest._read_only(args.ledger / (region + ".sqlite"))) as db:
                for row in predict(db, region, audits[region]):
                    f.write(json.dumps(row, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n")
            print(region, dict(audits[region]), flush=True)
    print("Frozen forecast digest", hashlib.sha256(args.output.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
