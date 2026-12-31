"""One immutable Vernalis launch using only observed inputs available before verification."""
from collections import Counter
from contextlib import closing
from pathlib import Path
from zipfile import ZipFile
import argparse
import base64
import csv
import io
import json
import os
import sqlite3
import sys
import time

import numpy as np

HERE=Path(__file__).resolve().parent
VAL=HERE.parent
for name in ("feather_forward","feather_transit","river_residual","vernalis_columns","vernalis_transfer"):
    sys.path.insert(0,str(VAL/(name+"_20261231")))

import freeze as gate
from duplicate_columns import audit
from fdmr_plugins.river_routing import model
from generate import REGION,POINTS
from residual import forecast
from two_arms import MAIN,OUT,predict

H=3600
DAY=24*H
REACHES={MAIN:"san_joaquin","11290000":"tuolumne","11303000":"stanislaus"}
RECIPE=VAL/"river_residual_20261231"/"receipt.json"
require=gate.require


def fingerprints():
    files=gate.source_hashes()
    for folder,components in (
        ("vernalis_forward",("plan.md","lock_vernalis.py","verify_vernalis.py")),
        ("vernalis_transfer",("generate.py","two_arms.py")),
        ("feather_transit",("transit.py",)),
        ("river_residual",("plan.md","residual.py","receipt.json")),
        ("vernalis_columns",("duplicate_columns.py",)),
        ("river_offset",("offset.py",)),
        ("salt_provenance",("ablate.py",)),
    ):
        for name in components:
            path=VAL/(folder+"_20261231")/name
            files[str(path.relative_to(gate.ROOT))]=gate.sha(path.read_bytes())
    for name in ("python/fdmr_adapters/units.py","regions/sf-bay-delta/san_joaquin.json",
                 "regions/sf-bay-delta/tuolumne.json","regions/sf-bay-delta/stanislaus.json"):
        files[name]=gate.sha((gate.ROOT/name).read_bytes())
    return files


def registered():
    links=fingerprints()
    require(links==gate.read(HERE/"registered.json")["source"],"Unregistered source revision")
    return links


def geometry():
    record=gate.read(RECIPE)["vernalis"]["geometry"]
    for name,digest in record["files"].items():
        require(gate.sha((gate.ROOT/REGION/name).read_bytes())==digest,"Changed reach geometry")
    shapes={}
    for site,fit in record["sections"].items():
        require(fit["last"]<1767225600 and fit["visits"]>=8,"Ineligible survey visits")
        shapes[site]=model.ChannelShape(fit["scale"],fit["power"],1.,0.,0.,0.,fit["visits"])
    return record["lengths"],shapes


def inputs(folder,issue,historical):
    receipt=gate.read(folder/"receipt.json")
    head=receipt["request"]
    begin=gate.REHEARSAL-120 if historical else gate.CAPTURE
    require(receipt["type"]==("rehearsal" if historical else "preissue"),"Wrong preissue class")
    require(begin<=head["captured"]<=receipt["sealed"]<begin+120<=issue,"Late preissue data")
    path=folder/"SanJoaquin.zip"
    raw=path.read_bytes()
    series=(folder/"11303500.json").read_bytes()
    require(path.stat().st_mtime_ns==head["mtime_ns"]<=head["captured"]*1_000_000_000,"Unexpected archive time")
    require(gate.sha(raw)==head["zip_sha256"] and gate.sha(series)==head["series_sha256"],"Input digest changed")
    payload=dict(request=head,zip=base64.b64encode(raw).decode(),series=base64.b64encode(series).decode())
    require(receipt["sha256"]==gate.sha(gate.encode(payload)),"Wrong capture digest")
    issued=gate.cnrfc.issue_time(head["tag"])
    require(0<=issue-issued<48*H and issued<=head["captured"],"Stale or future product")
    decoded=gate.series(raw,head["tag"],"SanJoaquin",POINTS.values())
    require(set(decoded)==set(POINTS.values()),"Unavailable or duplicated donor")
    with ZipFile(io.BytesIO(raw)) as archive:
        with archive.open(archive.namelist()[0]) as f:
            info,provider=audit(csv.reader(io.TextIOWrapper(f,encoding="utf8",errors="replace")),issued)
    rows=np.asarray(json.loads(series),dtype=float)
    require(rows.shape==(head["series_count"],3) and 20<=len(rows)<=385 and np.isfinite(rows).all(),
            "Insufficient or invalid flow records")
    t,q,seen=rows.T
    require(np.all(np.diff(t)>0) and np.all(seen>0) and head["captured"]-4*DAY<=t[0] and
            max(t[-1],seen.max())<=head["captured"] and np.all(t==t.astype(int)),"Invalid gauge acquisition")
    valid=t>=issue-4*DAY
    return receipt,decoded,info,provider,(t[valid].astype(int),q[valid])


def archive_inputs(db,request,decoded,historical):
    issue,pub=request["issue"],request["published"]
    lo,hi=(pub,pub+1) if historical else (gate.FIRST,gate.LAST)
    pair=db.execute("SELECT cycle,published FROM publication_receipts WHERE kind IN ('live','live:ours') "
                    "AND published>=? AND published<? GROUP BY cycle,published HAVING count(DISTINCT kind)=2 "
                    "ORDER BY published,cycle LIMIT 1",(lo,hi)).fetchone()
    require(pair==(issue,pub),"Not the first qualifying publication")
    raw,recorded=db.execute("SELECT made,recorded FROM cycles WHERE cycle=? AND kind='live'",(issue,)).fetchone()
    made=gate.ledger._made(raw)
    require(gate.ledger.stamp(made["now"])==issue and issue<=recorded<=pub,"Bad production clocks")
    inputs,log={},{}
    for site,reach in REACHES.items():
        records=db.execute("SELECT state FROM points p JOIN baseline_snapshots b ON p.id=b.point "
                           "WHERE b.kind='live' AND b.cycle=? AND source='usgs' AND site=? AND reach=? "
                           "AND parameter='discharge' AND field='flow'",(issue,site,reach)).fetchall()
        require(len(records)==1,"Missing or ambiguous station")
        snapshot=json.loads(records[0][0])["history_sha256"]
        row=dict(issue=issue,pub=pub,kind="live",site=site,reach=reach,source="usgs",
                 field="flow",param="discharge",frozen=snapshot)
        data=gate.strict_snapshot(db,row,Counter())
        require(data is not None,"Inadequate observation support")
        t,q=data
        use=t>=issue-4*DAY
        inputs[site]=t[use],q[use]
        log[site]=dict(snapshot=snapshot,used=gate.sha(gate.encode([t[use].tolist(),q[use].tolist()])),
                       count=int(use.sum()),last=int(t[-1]))
        point=POINTS[site]
        item=next(x for x in made["reaches"] if x["id"]==reach)
        entries=[x for x in item["assumptions"] if x.get("input")==f"usgs {site} discharge (main)"]
        require(len(entries)==1 and gate.match(entries[0],issue,point,*decoded[point])=="bothAnchors",
                "Donor guidance mismatch")
    return inputs,log,made["release"]


def build(product,preissue,historical=False):
    source=registered()
    dbpath,report=gate.verify_publication(product,historical)
    request=report["request"]
    issue,pub=request["issue"],request["published"]
    head,decoded,audit_info,provider,outlet=inputs(preissue,issue,historical)
    with closing(sqlite3.connect(dbpath.resolve().as_uri()+"?mode=ro&immutable=1",uri=True,timeout=.5)) as db:
        data,logs,release=archive_inputs(db,request,decoded,historical)
    data[OUT]=outlet
    agency={s:decoded[p] for s,p in POINTS.items()}
    lengths,shapes=geometry()
    comparison,details=predict(data,issue,agency,lengths,shapes)
    paths,metadata=forecast(data,agency,issue,lengths,shapes,MAIN,OUT)
    require(comparison is not None and paths is not None and metadata["travel"]==details["measured"],
            "Insufficient travel support")
    values={"hold":comparison["hold"],"branch":comparison["measured_branch"],
            "change":comparison["measured_change"],**paths}
    axis=comparison["times"]
    require(all(len(x)==1344 and np.isfinite(x).all() and x.min()>=0 for x in values.values()),
            "Bad prediction")
    rival=[[t,v] for t,v in sorted(provider.items()) if pub<t<=axis[-1]]
    require(not rival or rival[-1][0]==max(provider),"Incomplete provider clock")
    body=dict(issue=issue,published=pub,source_registration=gate.sha(gate.encode(source)),
              station=OUT,times=axis.tolist(),forecast={k:v.tolist() for k,v in values.items()},provider=rival)
    proof=dict(type="rehearsal" if historical else "prospective-vernalis",issue=issue,published=pub,
               release=release,archive=report["digest"],preissue=head,stations=logs,source=source,
               timing=metadata,comparison=audit_info)
    return body,proof


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for k in ("issue","preissue","output"):
        parser.add_argument(k,type=Path)
    args=parser.parse_args()
    os.umask(0o077)
    require(gate.FIRST<=time.time()<gate.STOP and args.output.name=="vernalis-0620","Wrong time or output")
    require(not args.output.exists(),"Duplicate forecast")
    body,proof=build(args.issue,args.preissue)
    gate.seal(body,proof,args.output)


if __name__=="__main__":
    main()
