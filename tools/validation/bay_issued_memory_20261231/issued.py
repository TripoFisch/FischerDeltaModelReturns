"""Forecast-only replay of the connected-station change experiment."""
from collections import Counter
from contextlib import closing
import json
from pathlib import Path
import sys
import tomllib

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.validation.bay_quality_inheritance_20261231 import inherit
from tools.validation.bay_supply_graph_20261231 import supply
from tools.validation.bay_water_memory_20261231 import memory

score, paired, tail = inherit.score, inherit.paired, inherit.tail
DAY, HOUR = score.DAY, 3600


def reference(ts, values, cycle):
    if len(ts) and np.max(ts) >= cycle:
        raise ValueError("No contemporaneous observations allowed")
    if not len(ts) or ts[-1] < cycle-6*HOUR:
        return None
    recent = ts >= cycle-25*HOUR
    if len(np.unique(ts[recent]//HOUR)) < 18:
        return None
    return float(values[-1]), float(np.mean(values[recent]))


def geometry(cycle):
    cfg = tomllib.loads((ROOT/"regions/sf-bay-delta/bay.toml").read_text())["quality"]
    c = supply.mesh(json.loads((cycle/"geometry/bay.json").read_bytes()))
    sites = {}
    for s in cfg["stations"]:
        if paired.T not in s.get("temperature", []):
            continue
        distance = np.hypot((c.lon-s["lon"])*np.cos(np.radians(s["lat"])), c.lat-s["lat"])*supply.fdmr_geo.M_PER_DEG
        if np.min(distance) <= cfg["near_m"]:
            sites[s["site"]] = (s["source"], int(np.argmin(distance)), bool(s.get("check_only")))
    return c, sites


def changes(db, cycle, sites):
    tracks, point = {}, {}
    for site, src, pid, t, v in db.execute(
        "SELECT site,p.source,x.point,t,value FROM predictions x JOIN points p ON p.id=x.point "
        "WHERE x.cycle=? AND x.kind='live' AND p.reach='bay' AND p.field='temperature' "
        "AND p.parameter=? AND p.relation IS NULL AND t>=? ORDER BY t", (cycle, paired.T, cycle)):
        if site not in sites or sites[site][0] != src:
            continue
        series = tracks.setdefault(site, {})
        if t in series or point.setdefault(site, pid) != pid or not np.isfinite(v):
            raise ValueError("Ambiguous release")
        series[t] = v
    use = {}
    for k, seq in tracks.items():
        times = list(seq)
        if len(times) < 25 or not np.all(np.diff(times[:25]) == HOUR):
            continue
        base = float(np.mean(list(seq.values())[:25]))
        use[k] = {t:v-base for t,v in seq.items()}
    return tracks, use


def matrices(c, sites, names):
    # Each column is the response to a unit anomaly at that donor. All points
    # must have the exact issued time. The target stays excluded at every solve.
    nodes = np.array([sites[k][1] for k in names])
    checks = np.array([sites[k][2] for k in names])
    if sum(~checks) < 2:
        return {}
    return memory.methods(c, nodes, checks, np.eye(len(names)))


def sample_rows(store, cycle, audit, adjust=None):
    c, sites = geometry(cycle)
    candidates = score.entries(store, score.BAY, tail.END-30*DAY, tail.END, set(), Counter())
    cache, weights = {}, {}
    with closing(score.contest._read_only(store/"ledger/sf-bay-delta.sqlite")) as db:
        for key, offer in candidates:
            if key.reach != "bay" or key.parameter != paired.T or key.role != "gauge":
                continue
            if offer.pub+14*DAY > tail.END or {s.day for s in offer.samples} != paired.DAYS:
                continue
            audit["mature"] += 1
            if key.id not in sites or key.source != sites[key.id][0]:
                audit["noPosition"] += 1
                continue
            earlier = reference(*inherit.history(db, key, offer.cycle), offer.cycle)
            if earlier is None:
                audit["noRecentHistory"] += 1
                continue
            if offer.cycle not in cache:
                cache[offer.cycle] = changes(db, offer.cycle, sites)
            tracks, fields = cache[offer.cycle]
            names = tuple(sorted(fields))
            if names not in weights:
                weights[names] = matrices(c, sites, names)
            if key.id not in names or not weights[names]:
                audit["noMesh"] += 1
                continue
            i = names.index(key.id)
            audit["pairedIssues"] += 1
            audit["donorsPerIssueSum"] += sum(not sites[k][2] for k in names if k != key.id)
            for s in offer.samples:
                if not all(s.target in fields[k] for k in names):
                    audit["missingClock"] += 1
                    continue
                d = np.array([fields[k][s.target] for k in names])
                y = tracks[key.id][s.target]
                if not np.isclose(y-s.observed, s.error, atol=1e-7, rtol=0.):
                    raise ValueError("Archived score does not reproduce")
                hold, mean = earlier
                pred = dict(issued=y, hold=hold, mean=mean, local=mean+d[i])
                for name, w in weights[names].items():
                    assert w[i,i] == 0 and abs(w[i].sum()-1) < 1e-8
                    pred[name] = mean+float(w[i] @ d)
                if adjust is not None:
                    # Pass only the issued water and clocks, never the scored reading.
                    trial = adjust(tracks[key.id], s.target, offer.cycle, pred.copy())
                    assert not set(pred).intersection(trial)
                    pred.update(trial)
                err = {k: float((v-s.observed)**2) for k,v in pred.items()}
                yield key.id, s.t, s.day, err, offer.pub, sites[key.id][2]


def report(rows, audit):
    if not rows:
        return dict(audit=dict(audit), stats={})
    ids = sorted(set(x[0] for x in rows))
    earliest = {}
    for row in sorted(rows, key=lambda r:r[4]):
        earliest.setdefault(row[:2], row)
    splits = dict(all=rows, unique=list(earliest.values()), independent=[r for r in rows if r[5]],
                  d1to2=[r for r in rows if r[2]<=2], d3to7=[r for r in rows if 3<=r[2]<=7],
                  d8to14=[r for r in rows if r[2]>7])
    def stats(samples):
        mapped = [(ids.index(r[0]), *r[1:4]) for r in samples]
        return memory.aggregate(mapped, ids, None)
    return dict(audit=dict(audit), publications=len({r[4] for r in rows}),
                stats={k:stats(v) for k,v in splits.items()})


def main(store, cycle, out):
    audit = Counter()
    rows = list(sample_rows(store, cycle, audit))
    out.write_text(json.dumps(report(rows, audit), indent=2, allow_nan=False)+"\n")


if __name__ == "__main__":
    main(*map(Path,sys.argv[1:]))
