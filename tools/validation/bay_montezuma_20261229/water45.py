"""Dynamic 45 m Bradmoor trials with the original gate settings and solver."""
from contextlib import chdir
from pathlib import Path
from unittest.mock import patch
import json
import sys
import time

import numpy as np
from fdmr_plugins import flooded
from fdmr_plugins.dsm2 import operate
from fdmr_plugins.flooded import ground

import breach
import gate_cases
from marsh import GATE,HERE,MC,TR,clock,package,save,sha
from pressure_cases import budget

PROFILES={"bank45":"shallow","deep45":"lower","reed45":"shallow"}


def reference():
    f=HERE/"grid-narrow.json"
    d=json.loads(f.read_bytes())
    q=json.loads((HERE/"grid-review.json").read_bytes())["narrow"]
    assert d["admit"] and q["accept"] and q["sha256"]==sha(f)
    assert d["active"]==797 and d["dx"]==45 and d["spots"]==q["openings"]
    return d


def vegetation():
    import shapely as sh
    from bradmoor import load_footprint,KX,KY
    from map_survey import source
    from revised_grid import outline
    d=reference()
    _,at,utm=load_footprint()
    land=outline(at,utm,json.loads((HERE/"design-location.json").read_bytes()))
    files,classes=source(land)
    assert files["files"]==json.loads((HERE/"map-survey.json").read_bytes())["receipt"]["files"]
    z=np.asarray(d["bounds"]["shallow"]["bed"],float)
    j,i=np.where(np.isfinite(z.reshape(d["ny"],d["nx"])))
    def points(a,b):
        return np.column_stack(utm.transform(d["lon0"]+(i+a)*d["dx"]/KX,d["lat0"]+(j+b)*d["dx"]/KY))
    boxes=sh.polygons(np.stack([points(0,0),points(0,1),points(1,1),points(1,0)],axis=1))
    patch=classes["emergent"]
    sh.prepare(patch)
    area=sh.area(sh.intersection(boxes,patch))
    target=json.loads((HERE/"grid-review.json").read_bytes())["narrow"]["active_map_m2"]["emergent"]
    assert abs(area.sum()-target)<1.e-3
    f=area/sh.area(boxes)
    assert min(f)>=0 and max(f)<=1.+1.e-10
    f=np.clip(f,0.,1.)
    coeff=np.sqrt(.035**2*(1-f)+.0675**2*f)
    result=dict(coverage_m2=area.sum(),count=(f>0).sum(),all_emergent=(f>.999999).sum(),
                wet=np.flatnonzero(np.isfinite(z)).tolist(),fraction=f.tolist(),n=coeff.tolist(),
                source=sha(HERE/"grid-narrow.json"),map_receipt=sha(HERE/"map-survey.json"))
    save("reeds45.json",result)
    print(result["coverage_m2"],result["count"],result["all_emergent"],min(coeff),max(coeff))


def island(arm):
    d=reference()
    hyp=d["bounds"][PROFILES[arm]]
    z=np.asarray(hyp["bed"],float)
    rough=np.full(z.size,.035)
    if arm=="reed45":
        veg=json.loads((HERE/"reeds45.json").read_bytes())
        assert sha(HERE/"grid-narrow.json")==veg["source"]
        np.testing.assert_array_equal(np.flatnonzero(np.isfinite(z)),veg["wet"])
        rough[veg["wet"]]=veg["n"]
    cuts=[]
    for key,s in d["spots"].items():
        assert s["passes"] and s["alignment"]>=.5 and s["distance"]<=90 and abs(s["along"])<45
        assert s["node_offset"]<1000 and z[s["cell"]]==hyp["invert"]
        cuts.append((s["node"],[(s["cell"],s["side"])],[hyp["invert"]]))
    block=flooded.Block(d["nx"],d["ny"],45.,z.tolist(),rough.tolist(),cuts,d["lon0"],d["lat0"],
                         ["Registered 45 m Bradmoor test with assumed submerged elevations"])
    structure=flooded.layout(block.spec())
    assert len(structure.bank_sign)==5
    return block,structure


def trial(c,arm):
    # Preserve the pressure_cases.py accounting hooks and site coordinates.
    assert arm in PROFILES
    tick=time.perf_counter()
    issue,end=clock(c)
    name=c+"-"+arm
    original=ground.load
    sim=operate.simulate
    transport=breach.qd.run
    scratch=MC/c
    climate=json.loads((HERE/(c+"-path-proof.json")).read_bytes())
    flags=json.loads((TR/(c+"-flags.json")).read_bytes())
    locs={r["site"]:(r["channel"],r["x"]/.3048) for r in flags.values() if r["site"] in ("HUN","BDL")}
    assert len(locs)==2
    times=[]
    extra={}
    receipt=dict(case=c,arm=arm,storage=True,grid=sha(HERE/"grid-narrow.json"),
                 cover=sha(HERE/"reeds45.json") if arm=="reed45" else None,locations=locs)
    block,layout=island(arm)

    def restore(*args,**kwargs):
        base=original(*args,**kwargs)
        return [*base,("bradmoor",block)]

    def run(op,hyd,specs,first,watch=None,points=False):
        assert points and watch is None
        loc=climate["positions_ft"]["CSE"]
        def see(j,w):
            if w.time<=issue:
                return
            z0,q0=w.at(512,7234.)
            z1,q1=w.at(513,0.)
            zn,qn=w.at(513,12967.)
            zc,_=w.at(*loc)
            zh,_=w.at(*locs["HUN"])
            zb,_=w.at(*locs["BDL"])
            gate=w.op.gate_settings(GATE)
            times.append((w.time,z0,z1,zn,q0,q1,qn,*gate[-2:],zc,zh,zb))
        z,q,e,pts=sim(op,hyd,specs,first,watch=see,points=points)
        [(node,values)]=hyd.stage
        np.testing.assert_array_equal(z[:,node],values)
        receipt["prescribed_equal"]=True
        receipt["island"]=budget(pts.blocks[-1],layout)
        print(name,receipt["island"],flush=True)
        return z,q,e,pts

    def score(*args,**kwargs):
        if len(args)<6 or not args[5] or isinstance(args[0],(str,Path)):
            return transport(*args,**kwargs)
        _,_,g,_,_,obs,*_=args
        labels=[x[0] for x in obs]
        j=labels.index("Montezuma Slough at Roaring River")
        assert g.channel_ids[obs[j][1]]==512
        point=("MSL other side",g.channel_ids.index(513),100*.3048)
        # The caller tracks channel and pool concentration. Check the island too.
        old_tally=kwargs["tally"]
        def tally(i,q,*tail):
            v=q.cb[-1]
            assert np.isfinite(v).all() and v.min()>=0
            receipt["minimum_island_ec"]=min(receipt.get("minimum_island_ec",np.inf),float(v.min()))
            old_tally(i,q,*tail)
        kwargs["tally"]=tally
        rr,y,tr,b=transport(*args[:5],[*obs,point],*args[6:],**kwargs)
        extra.update(other=y[:,-1],msl=y[:,j],labels=labels)
        return rr,y[:,:-1],tr,b

    old_transfer=breach.driver.own_water
    def transfer(*args,**kwargs):
        data=old_transfer(*args,**kwargs)
        receipt["transfer"]=data[-1]["transport"]["transfer"]
        return data

    def review(st,w,y,labels):
        data=np.asarray(times)
        np.testing.assert_array_equal(data[:,0],np.arange(issue+300,end+1,300))
        _,_,g,i,last,*_=st
        flow=w.flow[i+1:last+1,[g.channel_ids.index(k) for k in (511,512,513)]]
        f=scratch/(name+"-monitor.npz")
        np.savez_compressed(f,stages=data,flow=flow,**extra)
        receipt["monitor_sha256"]=sha(f)
        receipt["gross_to_marsh_m3"]=300*np.maximum(flow[:,1,1].astype(float),0).sum()
        receipt["gross_to_river_m3"]=300*np.maximum(-flow[:,1,1].astype(float),0).sum()

    with (chdir(scratch),patch.object(breach,"HERE",MC),patch.object(breach,"frozen",gate_cases.historical),
          patch.object(breach.liberty_ports,"apply",gate_cases.unchanged),patch.object(ground,"load",restore),
          patch.object(operate,"simulate",run),patch.object(breach.qd,"run",score),
          patch.object(breach.driver,"own_water",transfer)):
        breach.run(package(c),c,arm,review)
    receipt["elapsed_s"]=time.perf_counter()-tick
    save(name+"-trace.json",receipt)
    print(name,receipt["elapsed_s"],flush=True)


if __name__=="__main__":
    if sys.argv[1]=="geometry":
        vegetation()
        for k in PROFILES:
            island(k)
    else:
        for a in sys.argv[2:]:
            trial(sys.argv[1],a)
