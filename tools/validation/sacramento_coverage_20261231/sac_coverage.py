"""Read only station identity, issue, receipt and forecast-clock coverage metadata."""
from contextlib import closing
from datetime import datetime,timezone
from pathlib import Path
import csv
import json
import sqlite3
import sys
import tomllib
import zipfile

from free_origin import utc,cnrfc,AT
from freeport import digest,read

HERE = Path(__file__).resolve().parent
NOW = cnrfc.issue_time("2026123100")
CUTOFF = {"historical":AT,"current":NOW}
HOURS = {"historical":332,"current":336}
ZONES = ("Redding","Red Bluff","Oroville","Marysville","Sacramento")
RIVER = {"LowerSacramento":("FPOC1",),"UpperSacramento":("BDBC1","CLUC1","WLKC1")}


def zones(config):
    settings = tomllib.loads(config.read_text())
    names = {}
    for item in settings["river_temperature"]["weather"]:
        if item["name"] not in ZONES:
            continue
        spec = item["forecast"]
        names[item["name"]] = f'{spec["office"]}/{spec["x"]},{spec["y"]}'
    assert set(names)==set(ZONES)
    assert names["Sacramento"]=="STO/40,65"
    return names


def interval(hours,labels):
    assert len(set(labels))==len(labels)
    assert all(0<t<=hours for t in labels)
    week = [k for k in labels if k>168]
    return dict(n=len(labels),last=max(labels,default=None),week2=len(week),
                expected=hours-168,uncovered=hours-168-len(week),
                week2_first=min(week,default=None),week2_last=max(week,default=None))


def issue(tag,src):
    if not tag:
        return None
    if src=="cnrfc":
        return cnrfc.issue_time(tag)
    parsed = datetime.fromisoformat(tag)
    return None if parsed.tzinfo is None else int(parsed.timestamp())


def product(conn,which,zone,src,site):
    cols = conn.execute("SELECT id,parameter,unit FROM series WHERE source=? AND site=? ORDER BY parameter",
                        (src,site)).fetchall()
    output = []
    begin = CUTOFF[which]
    finish = begin+HOURS[which]*3600
    for sid,param,unit in cols:
        if src=="cnrfc" and param!="discharge":
            continue
        rows = conn.execute("SELECT t,qualifier,fetched_at FROM obs WHERE series_id=? AND t>? AND t<=? ORDER BY t",
                            (sid,begin,finish)).fetchall()
        assert all((t-begin)%3600==0 for t,_,_ in rows)
        ordered = [(int((t-begin)/3600),issue(tag,src),received) for t,tag,received in rows]
        on_clock = [(t,stamp,r) for t,stamp,r in ordered if stamp is not None and stamp<=begin]
        timely = [(t,stamp,r) for t,stamp,r in on_clock if r is not None and r<=begin]
        labels = {p for _,p,_ in ordered if p is not None}
        origins = {r for _,_,r in ordered if r is not None}
        recent = max((p for _,p,_ in timely),default=None)
        strongest = [t for t,p,_ in timely if p==recent]
        def stats(x):
            return interval(HOURS[which],[t for t,_,_ in x])
        output.append(dict(zone=zone,source=src,site=site,parameter=param,unit=unit,
                           versions=len(labels),raw=stats(ordered),issued=stats(on_clock),received=stats(timely),
                           one_issue=interval(HOURS[which],strongest),chosen=utc(recent) if recent else None,
                           first_issue=utc(min(labels)) if labels else None,
                           last_issue=utc(max(labels)) if labels else None,
                           first_receipt=utc(min(origins)) if origins else None,
                           last_receipt=utc(max(origins)) if origins else None))
    return output


def database(path,which,names):
    assert not any(path.with_name(path.name+extra).exists() for extra in ("-wal","-journal"))
    output = []
    with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro&immutable=1",uri=True,timeout=.25)) as conn:
        # Enforce a column-level limit even if a later query is accidentally broadened.
        allowed = {"series":{"id","parameter","source","site","unit"},
                   "obs":{"series_id","t","qualifier","fetched_at"}}
        def guard(action,name,col,*args):
            if action==sqlite3.SQLITE_READ and col not in allowed.get(name,set()):
                return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK
        conn.set_authorizer(guard)
        for zone,name in names.items():
            output.extend(product(conn,which,zone,"nws-forecast",name))
        output.extend(product(conn,which,"Freeport","cnrfc","FPOC1"))
        gefs = conn.execute("SELECT DISTINCT source FROM series WHERE source LIKE 'gefs%'").fetchall()
    return dict(series=output,gefs_sql=bool(gefs),gefs_dir=(path.parent/"gefs").is_dir())
def nominal(path,group):
    folder = path/group
    files = {f.stem:f for f in folder.glob("*.zip") if f.stem.isdecimal() and len(f.stem)==10
             and cnrfc.issue_time(f.stem)<=NOW}
    assert files
    tag = max(files)
    selected = files[tag]
    with zipfile.ZipFile(selected) as z:
        names = z.namelist()
        assert len(names)==1 and names[0].split("_",1)[0]==tag
        with z.open(names[0]) as stream:
            titles,types = (next(csv.reader([stream.readline().decode()])) for _ in range(2))
            matched = [p for p,k in zip(titles,types) if p in RIVER[group] and k=="QINE"]
            time_grid = []
            for line in stream:
                # Ignore every product payload field. Decode just the row time.
                label = line.partition(b",")[0].strip(b' "\t\n\r')
                if label:
                    dt = datetime.fromisoformat(label.decode())
                    assert dt.tzinfo is None
                    t = int(dt.replace(tzinfo=timezone.utc).timestamp())
                    if NOW<t<=NOW+336*3600:
                        assert (t-NOW)%3600==0
                        time_grid.append(int((t-NOW)/3600))
    return dict(tag=tag,member=names[0],points=matched,candidates=len(files),
                clock=interval(336,time_grid),receipt_verified=False)


def audit(base,scoring):
    cfg = base/"region/region.toml"
    names = zones(cfg)
    old = database(base/"gauges.sqlite","historical",names)
    current = database(scoring/"fdmr.sqlite","current",names)
    support = {k:nominal(scoring/"cnrfc-issues",k) for k in RIVER}
    return dict(stamps={k:utc(t) for k,t in CUTOFF.items()},grid_config=digest(cfg),
                historical=old,current=current,nominal=support)


def verify(data):
    assert data["stamps"]=={k:utc(t) for k,t in CUTOFF.items()}
    historic = read(HERE.parent/"freeport_origin_20261231"/"summary.json")
    for which,h in HOURS.items():
        grouped = data[which]["series"]
        old = [r for r in grouped if r["source"]=="cnrfc"]
        assert len(old)==1 and old[0]["site"]=="FPOC1"
        if which=="historical":
            original = historic["launches"]["11-19"]
            assert old[0]["raw"]["n"]==original["total"]
            assert old[0]["one_issue"]["n"]==original["available"]==0
        for r in grouped:
            for k in ("raw","issued","received","one_issue"):
                m = r[k]
                assert m["week2"]+m["uncovered"]==m["expected"]==h-168
                assert 0<=m["week2"]<=m["n"]<=h
            for field in ("n","week2"):
                assert r["one_issue"][field]<=r["received"][field]<=r["issued"][field]<=r["raw"][field]
            if r["one_issue"]["n"]:
                assert r["chosen"]<=data["stamps"][which]
    for group,r in data["nominal"].items():
        assert r["points"] and set(r["points"])<=set(RIVER[group])
        assert not r["receipt_verified"]
    print("No values queried. Labels, receipt filters and horizon counts verified.")


if __name__=="__main__":
    if len(sys.argv)==1:
        verify(read(HERE/"coverage.json"))
    else:
        assert len(sys.argv)==4
        data = audit(Path(sys.argv[1]),Path(sys.argv[2]))
        print(data["nominal"])
        verify(data)
        with Path(sys.argv[3]).open("x") as f:
            json.dump(data,f,indent=2,allow_nan=False)
            f.write("\n")
