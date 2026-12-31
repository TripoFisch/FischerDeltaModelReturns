"""Build paired Vernalis trajectories from station snapshots and earlier guidance."""
from collections import Counter,defaultdict
from contextlib import closing
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
from pairs import FORECASTS, digest, releases
from offset import PAIR_DIGEST
from fdmr_runner import contest
from fdmr_plugins.river_routing import model
from response import strict_snapshot
from replay import DAY
from two_arms import DONORS, OUT, MAIN, ARMS, predict

REGION=Path("regions/sf-bay-delta")
POINTS={MAIN:"CRDC1",ARMS[0]:"MDSC1",ARMS[1]:"RIPC1"}


def key(data):
    return hashlib.sha256(json.dumps(data,separators=(",",":"),sort_keys=True,allow_nan=False).encode()).hexdigest()


def geometry(db):
    main=REGION/"san_joaquin.json"
    river=json.loads(main.read_text())
    end=river["gauges_m"][OUT]
    lengths = {MAIN:(end-river["gauges_m"][MAIN],0.)}
    paths={main.name:digest(main)}
    for arm,name in zip(ARMS,("tuolumne","stanislaus"),strict=True):
        f=REGION/(name+".json")
        paths[f.name]=digest(f)
        r=json.loads(f.read_text())
        main_distance=end-river["tributary_joins_m"][arm]
        secondary=r["length_m"]-r["gauges_m"][arm]
        assert main_distance>0 and secondary>0
        lengths[arm]=(main_distance,secondary)
    metadata={}
    shapes={}
    for site in DONORS:
        visits=db.execute("SELECT t,flow,area FROM channel_measurements WHERE source='usgs' AND site=? "
                          "AND t<1767225600 AND flow>0 AND area>0 ORDER BY t",(site,)).fetchall()
        assert len(visits)>=8
        t,q,a=np.array(visits).T
        power,log_scale=np.polyfit(np.log(q),np.log(a),1)
        scale=float(np.exp(log_scale))
        shapes[site]=model.ChannelShape(scale,float(power),1.,0.,0.,0.,len(t))
        metadata[site]=dict(visits=len(t),last=int(t.max()),sha256=key(visits),scale=scale,power=float(power))
    return lengths,shapes,dict(files=paths,lengths=lengths,sections=metadata,extension_m=end-river["model_length_m"])


def site_id(db):
    found=db.execute("SELECT id,unit FROM series WHERE source='usgs' AND site=? AND parameter='discharge'",
                     (OUT,)).fetchall()
    assert len(found)==1 and found[0][1]=="m3/s"
    return found[0][0]


def prestart(db,issue):
    data=db.execute("SELECT t,value,fetched_at FROM obs WHERE series_id=? AND t BETWEEN ? AND ? "
                    "AND fetched_at<=? AND fetched_at>0 AND value IS NOT NULL ORDER BY t",
                    (site_id(db),issue-4*DAY,issue,issue)).fetchall()
    if not data:
        return (np.array([]),np.array([])),key([])
    t,q,acquired=np.array(data).T
    assert max(t.max(),acquired.max())<=issue
    return (t.astype(int),q),key(data)


def launch(args,store,ledger):
    assert digest(args.pairs)==PAIR_DIGEST and digest(args.tracks)==FORECASTS
    lengths,shapes,g=geometry(store)
    records={}
    for line in args.tracks.read_text().splitlines():
        row=json.loads(line)
        if row["site"] in DONORS and row["param"]=="discharge":
            records[row["issue"],row["site"]]=row
    by_time=defaultdict(dict)
    for text in args.pairs.read_text().splitlines():
        row=json.loads(text)
        if row["site"] in DONORS:
            by_time[row["issue"]][row["site"]]=row
    assert len(by_time)==26
    files=releases(args.agency,{site:("SanJoaquin",point) for site,point in POINTS.items()})
    archive={z[3]:z for z in files["SanJoaquin"]}
    outcomes={}
    for issue,group in sorted(by_time.items()):
        assert set(group)==set(DONORS)
        cohort={(row["pub"],row["sha"]) for row in group.values()}
        assert len(cohort)==1
        pub,sha=cohort.pop()
        issued,written,paths,_=archive[sha]
        assert max(issued,written)<=issue<=pub
        inputs,available={},{}
        manifest={}
        for site,row in group.items():
            control=records[issue,site]
            assert control["pub"]==pub and row["point"]==POINTS[site] and row["last"]==paths[row["point"]][0][-1]
            available[site]=paths[row["point"]]
            times,flows=strict_snapshot(ledger,control,Counter())
            assert times[-1]<=issue and flows[-1]==control["forecast"]["strict"][0]
            take=times>=issue-4*DAY
            inputs[site]=(times[take],flows[take])
            manifest[site]=control["frozen"]
        inputs[OUT],manifest[OUT]=prestart(store,issue)
        packet,meta=predict(inputs,issue,available,lengths,shapes)
        info=dict(meta,publication=pub,zip_sha256=sha,issued=issued,written=written,inputs=manifest)
        if packet is not None:
            limits=np.quantile(inputs[OUT][1],[.1,.9]).tolist()
            dest=args.destination/(str(issue)+".npz")
            np.savez(dest,**packet)
            info.update(limits=limits,sha256=digest(dest))
        outcomes[str(issue)]=info
    return dict(geometry=g,runs=outcomes)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("pairs","agency","tracks","ledger","observations","destination"):
        p.add_argument(name,type=Path)
    args=p.parse_args()
    args.destination.mkdir()
    with closing(contest._read_only(args.ledger.resolve())) as ledger, closing(
            contest._read_only(args.observations.resolve())) as store:
        report=launch(args,store,ledger)
    (args.destination/"receipt.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print(Counter(spec.get("excluded","ready") for spec in report["runs"].values()))


if __name__=="__main__":
    main()
