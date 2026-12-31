"""Reconstruct only pre-launch inputs and write private, unscored alternatives."""
import argparse
from collections import Counter
from contextlib import closing
import json
from pathlib import Path

import numpy as np
from fdmr_runner import contest
from fdmr_plugins.river_routing import model
from pairs import digest,releases
from generate import POINTS,geometry,key,prestart,REGION
from response import strict_snapshot
from replay import CODES,DAY,december,geometry as feather_geometry
from residual import forecast
from two_arms import MAIN,OUT


def feather(args,db,ledger):
    river,shape=feather_geometry()
    yuba=REGION/"yuba.json"
    reach=json.loads(yuba.read_text())
    gauge="11421000"
    visits=db.execute("SELECT t,flow,area FROM channel_measurements WHERE source='usgs' AND site=? "
                      "AND t<1767225600 AND flow>0 AND area>0 ORDER BY t",(gauge,)).fetchall()
    assert len(visits)>=8
    _,q,a=np.array(visits).T
    power,intercept=np.polyfit(np.log(q),np.log(a),1)
    shapes={"GRL":shape,gauge:model.ChannelShape(float(np.exp(intercept)),float(power),1.,0.,0.,0.,len(q))}
    end=river["gauges_m"]["FSB"]
    locations={"GRL":(end-river["gauges_m"]["GRL"],0.),
               gauge:(end-river["tributary_joins_m"][gauge],reach["length_m"]-reach["gauges_m"][gauge])}
    manifest=json.loads((args.feather/"receipt.json").read_text())
    cases={}
    for item in december(args,ledger,db):
        issue=item["day"]
        prior=manifest[str(issue)]
        assert item["pub"]==prior["publication"]
        agency={k:item["guidance"][point] for k,point in CODES.items()}
        prediction,details=forecast(item["records"],agency,issue,locations,shapes,"GRL","FSB")
        cases[str(issue)]=record(args,"feather",issue,prior,prediction,details)
    assert len(cases)==len(manifest)==26
    return dict(runs=cases,geometry=dict(yuba=digest(yuba),visits=key(visits),sites=locations))


def san_joaquin(args,db,ledger):
    lengths,shapes,geometry_info=geometry(db)
    prior=json.loads((args.vernalis/"receipt.json").read_text())
    assert json.loads(json.dumps(geometry_info))==prior["geometry"]
    rows={(r["issue"],r["site"]):r for line in args.tracks.read_text().splitlines()
          if (r:=json.loads(line))["site"] in POINTS and r["param"]=="discharge"}
    raw=releases(args.agency,{s:("SanJoaquin",p) for s,p in POINTS.items()})
    archive={r[3]:r for r in raw["SanJoaquin"]}
    cases={}
    for sid,meta in prior["runs"].items():
        issue=int(sid)
        tagged,written,fields,_=archive[meta["zip_sha256"]]
        assert max(tagged,written)<=issue and tagged==meta["issued"] and written==meta["written"]
        inputs,agency={},{}
        for site,p in POINTS.items():
            archive_row=rows[issue,site]
            assert meta["publication"]==archive_row["pub"] and meta["inputs"][site]==archive_row["frozen"]
            t,q=strict_snapshot(ledger,archive_row,Counter())
            use=t>=issue-4*DAY
            inputs[site]=t[use],q[use]
            agency[site]=fields[p]
        inputs[OUT],marker=prestart(db,issue)
        assert marker==meta["inputs"][OUT]
        prediction,details=forecast(inputs,agency,issue,lengths,shapes,MAIN,OUT)
        for k in POINTS:
            assert details["travel"][k]==meta["measured"][k]
        cases[sid]=record(args,"vernalis",issue,meta,prediction,details)
    assert len(cases)==26
    return dict(runs=cases,geometry=geometry_info)


def record(args,place,issue,prior,estimate,details):
    path=getattr(args,place)/(str(issue)+".npz")
    assert digest(path)==prior["sha256"]
    meta=dict(details,linked=prior["sha256"],publication=prior["publication"])
    if estimate is None:
        return meta
    prefix="FSB_" if place=="feather" else "measured_"
    with np.load(path,allow_pickle=False) as original:
        controls={k:original[prefix+k] for k in ("change","join","branch","sparse")}
        controls["hold"]=original["FSB_hold" if place=="feather" else "hold"]
        controls["times"]=original["times"]
        target=args.destination/(place+"-"+str(issue)+".npz")
        np.savez(target,**controls,**estimate)
        meta["sha256"]=digest(target)
    return meta


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("pairs","agency","tracks","offset","ledger","observations","feather","vernalis","destination"):
        p.add_argument(k,type=Path)
    args=p.parse_args()
    args.destination.mkdir()
    with closing(contest._read_only(args.observations.resolve())) as db, closing(
            contest._read_only(args.ledger.resolve())) as ledger:
        report={"feather":feather(args,db,ledger),"vernalis":san_joaquin(args,db,ledger)}
    (args.destination/"receipt.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    for name,group in report.items():
        print(name,Counter(r.get("excluded","ready") for r in group["runs"].values()))


if __name__=="__main__":
    main()
