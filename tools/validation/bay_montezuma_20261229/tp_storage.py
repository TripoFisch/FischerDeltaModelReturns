"""Apply registered channel 185 stage-area alternatives only in research memory."""
from pathlib import Path as Path
from unittest.mock import patch
import inspect
import sys

import numpy as np

from marsh import HERE,MC,save,sha,clock
from node197_geometry import normalize
from tp_storage_shapes import LABELS,FT,geometry,shapes,source,integrate
import tp_switch as ts
from tp_switch import ci


def screen(c,arm,archive,revised,design):
    ref=source("tp-storage-shapes.json")
    assert ref["designs"][arm]==normalize(design)
    d=design["points"]
    length=design["length_m"]
    n=design["original_n"]
    previous=ci.runner.expand
    ledger={}
    x=source("tp-hydro-shapes.json")["station"]["TPI"]["axes"]["194"]["chainage_m"]
    pin=19.769616011439098
    levels=[]
    before=archive[0]

    def regrid(net,h,*args,**kw):
        result=previous(net,h,*args,**kw)
        j=net.channel_ids.index(185)
        u,v,L,rough,stations=net.channels[j]
        mid=net.midpoints[j]
        assert (net.node_ids[u],net.node_ids[v])==(151,152)
        assert len(stations)==10 and len(mid)==9 and abs(L-length)<1.e-6 and abs(rough-n)<1.e-6
        for i,expected in enumerate(before):
            old=mid[i//2] if i%2 else stations[i//2]
            for row,val in zip(old,expected,strict=True):
                np.testing.assert_allclose(row,val*FT,atol=1.e-6,rtol=0.)
        surface,flow=h.initial[1][j]
        assert len(surface)==10
        z=np.interp(d,d[::2],np.asarray(surface)/FT)
        original=integrate(before,d,L,n,z)
        trial=integrate(revised,d,L,design["roughness"],z)
        assert trial["slowest_depth_ft"]>0
        ledger.update(geometry=sha(HERE/"tp-storage-shapes.json"),n=design["roughness"],
                      before=original,trial=trial,surface_ft=z.tolist(),
                      withheld_m3=original["volume_m3"]-trial["volume_m3"])
        profiles=[tuple((x*FT).tolist() for x in v) for v in revised]
        net.channels[j]=(u,v,L,design["roughness"],profiles[::2])
        net.midpoints[j]=profiles[1::2]
        return result

    def audit(w):
        upper=w.at(185,0.)[0]
        station=w.at(185,pin/FT)[0]
        inside,q=w.at(194,w.length(194))
        pin2=w.at(194,x/FT)[0]
        exterior=w.at(183,0.)[0]
        levels.append([w.time,upper,station,inside,pin2,exterior,q*FT**3])

    s=inspect.getsource(ts.run)
    needle="            watch(j,w)"
    assert s.count(needle)==1
    env={}
    exec(compile(s.replace(needle,"            _visit(w)\n"+needle),"<bed-audit>","exec"),
                    dict(ts.run.__globals__,_visit=audit),env)
    with patch.object(ci.runner,"expand",regrid),patch.dict(ts.POLICY,{arm:(False,None)}):
        env["run"](c,arm)
    return ledger,np.asarray(levels)


def recap(c,arm,ledger,levels):
    p=c+"-"+arm
    report=ts.trace(c,arm)
    assert report["prescribed_equal"] and report["valid"] and report["minimum"]>=0.
    start,final=clock(c)
    np.testing.assert_array_equal(levels[:,0],np.arange(ts.trace(c,"nbase")["parameters"]["start"],final+1,300))
    with ts.repeat(c,arm) as data:
        np.testing.assert_array_equal(levels[:,1],data["levels"][:,0])
    ref=MC/(c+"-nbase-history.npz")
    assert sha(ref)==ts.trace(c,"nbase")["history"]
    with np.load(ref) as left,np.load(MC/(p+"-history.npz")) as right:
        assert left.files==right.files
        j=report["tom"]["column"]
        np.testing.assert_array_equal(left["cell_columns"],right["cell_columns"])
        y=right["cell_columns"]==j
        assert y.sum()==7
        v0=left["tp_volume"][0].item()
        v1=right["tp_volume"][0].item()
        assert min(v0,v1)>0
        ledger.update(archived_initial=v0,changed_initial=v1,removed_m3=v0-v1,
                      displaced_comparison=ledger["withheld_m3"]-(v0-v1))
        np.testing.assert_allclose(left["startv"][~y],right["startv"][~y],rtol=0.,atol=.001)
        times={}
        for label in ("start","warm","updated","end"):
            def mass(q):
                ec=q[label+"c"][y].astype(float)
                water=q[label+"v"][y].astype(float)
                assert ec.min()>=0 and water.min()>0
                return dict(total=float(ec@water),maximum=float(ec.max()),volume=float(water.sum()),
                           concentration=ec.tolist())
            a,b=mass(left),mass(right)
            rel=(b["total"]-a["total"])/max(a["total"],1.)
            if label=="start":assert abs(rel)<=1.e-8
            times[label]=dict(original=a,changed=b,relative=rel)
        water=ci.branch.ledger(right["tp_flow"][1:].astype(float),right["tp_volume"].astype(float),300)
        ledger.update(history=times,budget=water,valid=bool(water["closure_relative"]<1.e-6))
    target=MC/(p+"-pins.npz")
    np.savez_compressed(target,series=levels)
    ledger.update(readings=sha(target),fields=["UTC","151_ft","TPP_ft","TPI_end_ft","TPI_at_ft","TPS_ft","Q194_m3s"])
    report.update(resection=ledger)
    save(p+"-trace.json",normalize(report))
    print(c,arm,ledger["valid"],ledger["removed_m3"],water["closure_relative"],report["ec_peak"])


def main(c,arm):
    assert arm in LABELS
    if c not in ("oct03","aug19"):
        assert ts.trace("aug19",arm)["resection"]["valid"] and ts.trace("oct03",arm)["resection"]["valid"]
    elif c=="aug19":assert ts.trace("oct03",arm)["resection"]["valid"]
    archive=geometry()[185]
    revised,design=shapes(archive,arm)
    record,y=screen(c,arm,archive,revised,design)
    p=MC/(c+"-"+arm+"-probe.npz")
    np.savez_compressed(p,y=y)
    save(c+"-"+arm+"-probe.json",normalize(record))
    recap(c,arm,record,y)


if __name__=="__main__":main(*sys.argv[1:])
