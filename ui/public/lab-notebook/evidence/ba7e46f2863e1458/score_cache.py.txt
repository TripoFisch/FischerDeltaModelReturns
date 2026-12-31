"""Verify a sealed Cache Creek launch on complete half-day boundaries only."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import sys
import time

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from seal import CACHE, DAY, EARLIEST, FIRST, LAST, STOP, TRACKS, read, require, sha, source


def checked(folder, external):
    report = read(folder/"receipt.json")
    path = folder/"predictions.json"
    require(report["type"] == "prospective-cache", "No verification on rehearsals")
    require(report["sha256"] == external == sha(path), "Wrong locked packet")
    require(report["source"] == source() == read(HERE/"registered.json")["source"]
            and report["prior"] == TRACKS, "Source or historical track mismatch")
    issue, pub, locked = report["issue"], report["published"], report["locked"]
    require(EARLIEST <= issue <= report["recorded"] <= pub <= locked < STOP and FIRST <= pub < LAST,
            "Invalid lock chronology")
    rows = read(path)
    require(CACHE in rows and sorted(rows) == sorted(report["stations"]), "Missing primary station")
    for k, r in rows.items():
        require(r["pair"]==k and r["issue"]==issue and r["pub"]==pub, "Bad station packet")
        for end in ("upstream","downstream"):
            meta = report["stations"][k][end]
            require(0 < meta["acquired"] <= issue and meta["last"]<=issue, "Leak in station history")
    return report, rows


def measured(db, row, lock, end, through):
    sql = ("SELECT t,value,qualifier,unit,fetched_at FROM obs o JOIN series s ON s.id=o.series_id "
           "WHERE source=? AND site=? AND parameter='discharge' AND t>? AND t<=? AND fetched_at<=?")
    readings = {}
    for t, q, flag, unit, acquisition in db.execute(sql, (row["source"],row["site"],lock,end,through)):
        require(unit=="m3/s" and t not in readings, "Wrong unit or ambiguous reading")
        good = ((row["source"] == "usgs" and flag in ("Approved","Provisional")) or
                (row["source"] == "cdec" and flag in ("",None)))
        if good and q is not None and np.isfinite(q) and q >= 0 and t <= acquisition <= through:
            readings[t] = q
    return readings


def compare(row, lock, readings, stop):
    issue, pub = row["issue"], row["pub"]
    target = np.array(row["targets"])
    require(np.all(np.diff(target)>0) and min(target)>pub and max(target)==issue+14*DAY, "Target grid")
    times = {"through":(pub, stop), "first":(pub,pub+DAY), "days2to3":(pub+DAY,pub+3*DAY),
             "days4to7":(pub+3*DAY,pub+7*DAY), "days8to14":(pub+7*DAY,issue+14*DAY),
             "day14":(issue+13*DAY,issue+14*DAY), "mature":(pub,issue+14*DAY)}
    out = {}
    for label, (start, end) in times.items():
        if stop < end:
            continue
        original = (target>start)&(target<=end)
        usable = original & (target>lock) & np.array([t in readings for t in target])
        n, count = int(usable.sum()), int(original.sum())
        scores = {}
        if n:
            y = np.array([readings[t] for t in target[usable]])
            for name, values in row["forecast"].items():
                diff = np.array(values)[usable]-y
                require(np.isfinite(diff).all(), "Invalid prediction")
                scores[name] = dict(rmse=float(np.sqrt(np.mean(diff**2))),
                                    mae=float(np.mean(np.abs(diff))), bias=float(np.mean(diff)))
        enough = bool(n and n >= .8*count)
        gates = {}
        for name in ("two_handover","surge"):
            gates[name] = enough and all(scores[name][m]<scores[control][m] for m in ("rmse","mae")
                                         for control in ("issued","hold","publishedHold"))
        out[label] = dict(pairs=n, original=count, priorToLock=int((original & (target<=lock)).sum()),
                          afterLockMissing=int((original & (target>lock)).sum())-n,
                          sufficient=enough, scores=scores, beatsAll=gates)
    return out


def score(folder, external, obs, through, target):
    report, rows = checked(folder, external)
    pub, lock = report["published"], report["locked"]
    require(pub+DAY//2 <= through <= int(time.time()), "Wait for a complete half-day")
    stop = min(report["issue"]+14*DAY, pub+((through-pub)//(DAY//2))*(DAY//2))
    require(obs.is_file() and not any(obs.parent.glob(obs.name+"-*")), "Require a closed station copy")
    results = {}
    with closing(sqlite3.connect(obs.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        for k, row in rows.items():
            available = measured(db, row, lock, stop, through)
            results[k] = compare(row, lock, available, stop)
    gates = {}
    if "first" in results[CACHE]:
        for name in ("two_handover","surge"):
            n = sum(v["first"]["beatsAll"][name] for k,v in results.items() if k!=CACHE)
            gates[name] = dict(yolo=results[CACHE]["first"]["beatsAll"][name], otherWins=n,
                               qualifies=results[CACHE]["first"]["beatsAll"][name] and n>=3)
    packet = dict(lockedSHA256=external, observationSHA256=sha(obs), through=through, stop=stop, gates=gates,
                  originallyDry=report["stations"][CACHE]["selection"]["dry"], verification=results)
    with target.open("x") as out:
        json.dump(packet,out,indent=2,allow_nan=False)
        out.write("\n")


if __name__ == "__main__":
    score(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), int(sys.argv[4]), Path(sys.argv[5]))
