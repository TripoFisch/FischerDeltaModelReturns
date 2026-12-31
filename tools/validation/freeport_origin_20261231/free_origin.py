"""Audit only the previously authorized FPOC1 metadata, no gauge outcome values."""
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
import sys

from freeport import CASES,DAYS,MANIFEST,read,digest


from types import SimpleNamespace
from unittest.mock import patch
import json
import os
import tempfile
import zipfile

import numpy as np

from fdmr_store import Store,Value
import fdmr_store
from fdmr_adapters import cnrfc
from fdmr_adapters.units import KCFS
from fdmr_plugins.river_routing.calibration import running_mean
from fdmr_runner import delta,forecast

HERE = Path(__file__).resolve().parent
FORCE = HERE.parent/"freeport_forcing_20261231"
ORIGINAL = {
    "cnrfc":"d9449828747bb02984973d2902a5586b07009d6253f7f0a272f575000da37509",
    "store":"2edc4c7a49d1b19713fd5b608499eddd021a977d280c641591f112ed70fb491e",
    "forecast":"ceb513af613a95109497b04282329df0ea9d5b11d9332031347cecfa1dfb3a8e",
    "delta":"b3cea882adcb6d6c6fcd382137fcbfdf32334ebd9f3dce559166d328706ac3b7",
}
SPEC = dict(group="LowerSacramento",point="FPOC1",source="cnrfc")
TAG = "2026111912"
AT = cnrfc.issue_time(TAG)
BEFORE = "2026111906"
AFTER = "2026111918"


def utc(t):
    return datetime.fromtimestamp(t,timezone.utc).isoformat()


def launch_info(base,package):
    db = base/"gauges.sqlite"
    assert digest(package/"manifest.json")==MANIFEST
    original = read(package/"manifest.json")["files"]["gauges.sqlite"]["sha256"]
    assert digest(db)==original
    assert not any(db.with_name(db.name+s).exists() for s in ("-wal","-journal"))
    with closing(sqlite3.connect(db.resolve().as_uri()+"?mode=ro&immutable=1",uri=True,timeout=.25)) as conn:
        table = conn.execute("SELECT id,unit FROM series WHERE source=? AND site=? AND parameter=?",
                             ("cnrfc","FPOC1","discharge")).fetchall()
        assert len(table)==1 and table[0][1]=="m3/s"
        for d in DAYS:
            t0 = CASES[d]["issue"]
            end = CASES[d]["last"]
            result = conn.execute(
                "SELECT qualifier,min(t),max(t),min(fetched_at),max(fetched_at),count(*),"
                "sum(case when fetched_at<=? then 1 else 0 end) "
                "FROM obs WHERE series_id=? AND t>=? AND t<=? GROUP BY qualifier ORDER BY qualifier",
                (t0,table[0][0],t0,end)).fetchall()
            yield d,utc(t0),utc(end),result


def provenance():
    names = (("cnrfc",cnrfc),("store",fdmr_store),("forecast",forecast),("delta",delta))
    return {label:digest(Path(m.__file__)) for label,m in names}


def reader(tag,when):
    with closing(Store()) as store:
        identity = ("cnrfc","FPOC1","discharge")
        with patch("fdmr_store.time.time",return_value=when):
            store.put_values(*identity,"m3/s",[Value(AT+3600,11.,tag)])
        via = cnrfc.river_forecast(store,SPEC,"FPOC1",AT,AT+7200,False)
        timely = store.snapshot_values(*identity,AT,AT+7200,AT)
        known_label = bool(tag and cnrfc.issue_time(tag)<=AT)
        return dict(selected=bool(via),timely=bool(timely),issue_not_later=known_label,
                    strict=bool(timely and known_label))


def observation():
    # A target time alone cannot identify a timely archived version.
    with closing(Store()) as store:
        identity = ("usgs","synthetic","discharge")
        rule = dict(zip(("source","site","parameter"),identity,strict=True))
        with patch("fdmr_store.time.time",return_value=AT-600):
            store.put_values(*identity,"m3/s",[Value(AT-900,5.)])
        earlier = store.snapshot_values(*identity,AT-900,AT+1,AT)
        with patch("fdmr_store.time.time",return_value=AT+300):
            store.put_values(*identity,"m3/s",[Value(AT-900,7.),Value(AT+900,8.)])
        late = store.snapshot_values(*identity,AT-900,AT+1,AT)
        values = delta.grid(store,rule,AT-900,3,cutoff=AT)
        return dict(original=earlier[0][1],snapshot_after_revision=len(late),
                    late_selected=values[0]==7.,later_observation_selected=8. in values)


def zipped(outside,inside,received):
    # In the synthetic directory only, assign a known write time.
    with tempfile.TemporaryDirectory() as scratch:
        store = SimpleNamespace(folder=Path(scratch))
        folder = store.folder/"cnrfc-issues"/SPEC["group"]
        folder.mkdir(parents=True)
        path = folder/(outside+".zip")
        data = "time,FPOC1\nunit,QINE\n2026-11-19T13:00:00,2.5\n"
        with zipfile.ZipFile(path,"x") as fixture:
            fixture.writestr(inside+"_LowerSacramento.csv",data)
        os.utime(path,(received,received))
        try:
            via = cnrfc.river_forecast(store,SPEC,"FPOC1",AT,AT+7200,True)
            state = "used" if via else "absent"
            if via:
                assert via==[(AT+3600,KCFS*2.5)]
        except ValueError:
            state = "refused"
        timely = received<=AT
        strict = timely and outside==inside and cnrfc.issue_time(inside)<=AT
        return dict(selected=state=="used",reader=state,timely=timely,strict=strict,
                    label_equal=inside==outside)


def synthetic():
    active = {}
    active["matched"] = reader(BEFORE,AT-100)
    active["late"] = reader(BEFORE,AT+300)
    active["future"] = reader(AFTER,AT-100)
    active["untagged"] = reader(None,AT-100)
    files = dict(matched=zipped(BEFORE,BEFORE,AT-100),late=zipped(BEFORE,BEFORE,AT+300),
                 future=zipped(AFTER,AFTER,AT-100),mismatched=zipped(BEFORE,AFTER,AT-100))
    return dict(live=active,archive=files,gauge=observation())


def plateau():
    # Ten forecast days, then 92 hours to the last available sample.
    a = AT
    n = int((CASES["11-19"]["last"]-a)//900)+1
    assert n==1329
    future = list(np.arange(961,dtype=float)+100.)+[None]*(n-961)
    future[239:243] = [None]*4
    given,last = forecast.extend([100.],future,0,n,96)
    assert last==960
    assert all(y==given[238] for y in given[239:243]) and given[243]!=given[242]
    mean = running_mean(given,100)
    valid = [v for v in mean if v is not None]
    clean = delta.filled(mean)
    assert valid[-1]==given[-1] and clean[-1]==given[-1]
    terminal = int(np.flatnonzero(np.asarray(clean)!=clean[-1])[-1]+1)
    assert terminal==last+50 and terminal<n
    return dict(last_hour=last/4,end_hour=(n-1)/4,terminal_start=terminal/4,
                repeated_sample_hours=(n-terminal)/4,terminal_elapsed_h=(n-1-terminal)/4,
                gap_quarters=4,gap_resumed=True)


def audit(base,package):
    launches = {}
    for d,start,end,entries in launch_info(base,package):
        issue = CASES[d]["issue"]
        groups = []
        for tag,first,last,received,updated,n,timely in entries:
            assert tag and received<=updated
            label = cnrfc.issue_time(tag)
            groups.append(dict(tag=tag,first=utc(first),last=utc(last),first_retrieved=utc(received),
                               last_retrieved=utc(updated),n=n,source_issue_eligible=label<=issue,timely=timely))
        launches[d] = dict(start=start,end=end,groups=groups,total=sum(k["n"] for k in groups),
                           timely=sum(k["timely"] for k in groups),
                           available=sum(k["timely"] for k in groups if k["source_issue_eligible"]))
    # The historical snapshot holds no eligible rows. Revisit rather than
    # silently attempting to reconstruct a different archive.
    assert all(r["available"]==0 for r in launches.values())
    assert not (base/"cnrfc-issues"/SPEC["group"]).exists()
    paths = read(package/"manifest.json")["files"]
    assert not any("cnrfc" in k.lower() and "lowersacramento" in k.lower() for k in paths)
    return dict(database=paths["gauges.sqlite"]["sha256"],manifest=MANIFEST,
                sibling_archive=False,source_hash=provenance(),launches=launches,
                simulated=synthetic(),hold=plateau())


def checked(report):
    assert report["source_hash"]==ORIGINAL
    assert set(report["launches"])==set(DAYS)
    for r in report["launches"].values():
        assert sum(k["n"] for k in r["groups"])==r["total"]
        assert r["available"]==0 and r["timely"]==0
    x = report["simulated"]
    for k in ("live","archive"):
        assert x[k]["matched"]["selected"] and x[k]["matched"]["strict"]
        assert not x[k]["future"]["selected"]
        assert x[k]["late"]["selected"] and not x[k]["late"]["strict"]
    assert x["archive"]["mismatched"]["selected"]
    assert x["gauge"]["late_selected"] and not x["gauge"]["later_observation_selected"]
    print("Frozen metadata and tests of the specified historical reader verified.")



def actual(raw):
    d = "11-19"
    name = raw/(d+".npz")
    previous = read(FORCE/"receipt.json")["inputs"][d]
    assert previous["digest"]==digest(name)
    with np.load(name,allow_pickle=False) as data:
        ix = np.searchsorted(data["clock"],data["t"])
        np.testing.assert_array_equal(data["clock"][ix],data["t"])
        items = {"instant":data["raw"][ix+1],"transport":data["base_boundary"][ix]}
        details = {}
        for k,v in items.items():
            i = int(np.flatnonzero(v!=v[-1])[-1]+1)
            start,end = map(int,(data["t"][i],data["t"][-1]))
            details[k] = dict(first=utc(start),end=utc(end),n=len(v)-i,
                              onset_hour=(start-AT)/3600.,counted_h=(len(v)-i)/4,
                              elapsed_h=(end-start)/3600.,value_m3s=float(v[-1]))
    return dict(archive=previous["digest"],tails=details)


def verify(report):
    checked(read(HERE/"summary.json"))
    assert report["archive"]==read(FORCE/"receipt.json")["inputs"]["11-19"]["digest"]
    for k,v in report["tails"].items():
        assert k in ("instant","transport")
        assert v["counted_h"]==v["elapsed_h"]+.25
        assert v["elapsed_h"]+v["onset_hour"]==332.


if __name__=="__main__":
    if len(sys.argv)==1:
        verify(read(HERE/"tail.json"))
    elif len(sys.argv)==2 and sys.argv[1]=="--synthetic":
        print(json.dumps(dict(current=provenance(),simulated=synthetic(),hold=plateau()),indent=2))
    else:
        assert len(sys.argv)==5
        result = audit(*map(Path,sys.argv[1:3]))
        checked(result)
        details = actual(Path(sys.argv[3]))
        print(details)
        out = Path(sys.argv[4])
        for name,item in (("summary.json",result),("tail.json",details)):
            dst = out/name
            if dst.exists():
                assert read(dst)==item
            else:
                with dst.open("x") as handle:
                    json.dump(item,handle,indent=2,allow_nan=False)
                    handle.write("\n")
