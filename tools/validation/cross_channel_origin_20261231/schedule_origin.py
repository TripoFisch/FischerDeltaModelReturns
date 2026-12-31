"""Read only the DCC operation input at the six development starts, using two date decoders."""
from datetime import datetime,timedelta,timezone
from pathlib import Path
import json
import subprocess
import sys

import numpy as np

from audit_river import DAYS,CASES,ARCHIVE,digest,read
from cross_flow import extract
from fdmr_plugins.dsm2 import operate
from fdmr_plugins.dsm2.dss import Dss
from gate_check import CALENDAR,write
from grade_cross import local,utc

HERE = Path(__file__).resolve().parent
LOG = HERE.parent/"cross_channel_log_20261231"
EPOCH = datetime(1899,12,31,tzinfo=timezone(timedelta(hours=-8)))
FILE = "dss/497022684ae95c8d-gatefile.dss"
MANIFEST = "579c43ba8bd230f2f9fe02fdb6446e70c2c193861452e2dff46b63a18ea63a3d"
GATE = "497022684ae95c8d1486e724acb770c355817972d35b8333d25cb9a0140215a6"


def inspect(base,package):
    material = read(base/"materialization.json")
    manifest = read(package/"manifest.json")
    assert digest(package/"manifest.json")==MANIFEST==material["package_manifest_sha256"]
    assert manifest["source_run"]=="20261119T1200Z-asof"
    assert "does not establish" in manifest["interpretation"]
    assert material["files"][FILE]["sha256"]==manifest["files"][FILE]["sha256"]==GATE
    assert digest(package/FILE)==digest(base/FILE)==GATE
    rules = package/"original_inputs/012-oprule_historical_gate.inp"
    assert digest(rules)==manifest["files"]["original_inputs/"+rules.name]["sha256"]
    line = next(x for x in rules.read_text().splitlines() if x.strip().startswith("dcc_op "))
    source = next(x for x in operate.tables(base/ARCHIVE).series if x[0]=="dcc_op")
    assert Path(source[2]).resolve()==(base/FILE).resolve()
    assert line.split()==["dcc_op","last","${GATEFILE}",source[3]]
    return source,dict(package=MANIFEST,closed_file=GATE,historical_gate=digest(rules),
                       source=source[3],setting="dcc_op",fill=source[1],issued_forcing_proven=False)


def raw(tool,source,start,stop):
    def epoch(t):
        return int((datetime.fromtimestamp(t,EPOCH.tzinfo)-EPOCH).days)
    file,path = source[2:]
    response = subprocess.check_output([tool,"readir",file,path,str(epoch(start)),str(epoch(stop))])
    lines = response.decode().splitlines()
    units,kind,count,status,base = lines[0].split()
    assert int(status)==0 and kind=="INST-VAL"
    points,miss = [],[]
    for line in lines[1:]:
        if not line.strip():
            continue
        minute,value = line.split()
        clock = EPOCH+timedelta(days=int(base),minutes=int(minute))
        t,v = int(clock.timestamp()),float(value)
        if start<=t<=stop:
            if min(abs(v+901.),abs(v+902.))<1.e-3:
                miss.append(t)
            else:
                points.append((t,v))
    assert int(count)==len([r for r in lines[1:] if r.strip()])
    reader,unit,typ = Dss(tool).read_irregular(file,path,start,stop)
    assert unit==units and typ==kind
    assert [p for p in reader if start<=p[0]<=stop]==points
    return points,miss,units,kind


def events():
    for date,state in CALENDAR:
        civil = local("2026-"+date.replace(" ","T"))
        fixed = civil.replace(tzinfo=EPOCH.tzinfo)
        yield int(civil.timestamp()),int(fixed.timestamp()),state


def changes(t,command):
    return [(int(t[j]),"open" if command[j] else "closed")
            for j in np.flatnonzero(np.diff(command)!=0.)+1]


def match(t,archive):
    # Only pair like-directed events inside the same window, preserving order.
    # An unmatched gate event is kept. The earlier three days are warm-up only.
    actual = [(a,b,s) for a,b,s in events() if t[0]<a<=t[-1]]
    active = [(a,s) for a,s in changes(t,archive) if a>t[0]]
    used = set()
    for a,b,s in actual:
        i = next((k for k,v in enumerate(active) if k not in used and v[1]==s),None)
        if i is None:
            yield dict(log_utc=utc(a),standard=utc(b),state=s,command=None,civil_min=None,
                       fixed_min=None,low=None,high=None)
        else:
            used.add(i)
            r = active[i][0]
            yield dict(log_utc=utc(a),standard=utc(b),state=s,command=utc(r),
                       civil_min=(r-a)//60,fixed_min=(r-b)//60,low=(r-max(a,b))//60-5,
                       high=(r-min(a,b))//60+5)
    for i,(u,s) in enumerate(active):
        if i not in used:
            yield dict(log_utc=None,standard=None,state=s,command=utc(u),civil_min=None,
                       fixed_min=None,low=None,high=None)


def check(base,source,day,metadata):
    issue = CASES[day]["issue"]
    low,stop = issue-72*3600,CASES[day]["last"]
    raw_points,missing,units,kind = raw(str(base/"runtime/dsstool"),source,low,stop)
    t = np.arange(low,stop+1,300)
    command,feed = extract(base,t)
    assert metadata["closed_file"]==feed["file"]
    assert np.isin(command,[0.,2.]).all()
    stamps = dict(raw_points)
    duplicates = len(raw_points)-len(stamps)
    assert duplicates==0
    # Prior state before the permitted scan is unknown to this decoder.
    # Test independent reconstruction only from the first in-window stamp.
    sample = np.full(len(t),np.nan)
    for tick,value in raw_points:
        sample[t>=tick] = value
    covered = np.isfinite(sample)
    np.testing.assert_array_equal(sample[covered],command[covered])
    assert all(tick in stamps and bool(stamps[tick])==(state=="open")
               for tick,state in changes(t,command))
    known = [tick for tick,_ in raw_points if tick<=issue]
    last = max(known,default=None)
    later = [tick for tick,_ in raw_points if tick>issue]
    count = sum((datetime.fromtimestamp(tick,EPOCH.tzinfo).day==1 and
                 datetime.fromtimestamp(tick,EPOCH.tzinfo).hour==0 and
                 datetime.fromtimestamp(tick,EPOCH.tzinfo).minute==0) for tick in later)
    rec = dict(day=day,issue=utc(issue),n=len(t),verified=int(covered.sum()),raw=len(raw_points),
               missing=len(missing),duplicates=duplicates,unit=units,kind=kind,
               last_stamp=utc(last) if last else None,position=float(command[t==issue][0]),
               raw_openings=stamps[last] if last else None,after=len(later),first_month=count,
               next_stamp=utc(later[0]) if later else None)
    return rec, [dict(day=day,**item) for item in match(t[t>=issue],command[t>=issue])],raw_points

def verify(table,timing,meta):
    assert len(table)==len(DAYS) and set(r["day"] for r in table)==set(DAYS)
    assert meta["closed_file"]==GATE and not meta["issued_forcing_proven"]
    for r in table:
        assert 0<=int(r["verified"])<=int(r["n"])
        if r["last_stamp"]:
            assert float(r["raw_openings"])==float(r["position"])
    for v in timing:
        if not v["command"] or not v["log_utc"]:
            continue
        r = datetime.fromisoformat(v["command"])
        for key,offset in (("log_utc","civil_min"),("standard","fixed_min")):
            assert int((r-datetime.fromisoformat(v[key])).total_seconds()/60)==int(v[offset])


def collect(base,package,out):
    source,meta = inspect(base,package)
    time,table,known = [],[],set()
    for d in DAYS:
        row,pairs,points = check(base,source,d,meta)
        table.append(row)
        time.extend(pairs)
        known.update(points)
    meta["unique_stamps"] = len(known)
    meta["unique_actions"] = len({r["log_utc"] for r in time if r["log_utc"]})
    meta["clock_seconds"] = 300
    meta["source_code"] = {p.name:digest(p) for p in [Path("python/fdmr_plugins/dsm2")/f for f in
                                                       ("operate.py","dss.py","study.py")]}
    verify(table,time,meta)
    out.mkdir(mode=0o700)
    write(out/"stamps.csv",table)
    write(out/"actions.csv",time)
    (out/"receipt.json").write_text(json.dumps(meta,allow_nan=False,indent=2)+"\n")
    print(meta["unique_stamps"],meta["unique_actions"])


if __name__=="__main__":
    if len(sys.argv)>1:
        collect(*(Path(p) for p in sys.argv[1:]))
    else:
        from grade_sections import rows
        verify(rows(HERE/"stamps.csv"),rows(HERE/"actions.csv"),read(HERE/"receipt.json"))
        print("Schedule timing and raw stamp identities checked.")
