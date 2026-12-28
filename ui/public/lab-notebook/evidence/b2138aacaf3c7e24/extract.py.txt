"""Only the original November tidefile and its named observations."""
from pathlib import Path
import json
import sys
import sqlite3
import numpy as np
from fdmr_plugins.dsm2 import network
from fdmr_runner import assimilation,delta

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"bay_november_20261227"))
from capture import CONTROL,driver


def extract(base):
    reference=HERE.parent/"bay_november_20261227/hydro.json"
    m=json.loads(reference.read_bytes())
    db=base/"gauges.sqlite"
    run=base/"20261119T1200Z-asof"
    tf=driver.output.tidefile(run)
    check={tf:m["sha256"][tf.name],db:CONTROL["observation_store_sha256"]}
    assert all(driver.file_digest(p)==k for p,k in check.items())
    lo,hi=m["origin"],m["end"]
    cfg=delta.load(base/"region")
    placements={"FPT":414}
    for r in cfg["checks"]:
        if r.get("channel") and r["site"] in ("SDC","DLC","GSS","GES","SUT","SSS"):
            placements[r["site"]]=int(r["channel"])
    a=assimilation.settings(cfg)
    for r in a["stations"]+a["held_out"]:
        if r.get("channel") and r["site"] in ("SRH","RVB","EMM","ANH","JER","PCT","CSE"):
            placements[r["site"]]=int(r["channel"])
    assert placements["SDC"]==421
    from fdmr_plugins.dsm2 import qual_driver
    g=qual_driver.grid(tf)
    entries=[r for r in cfg["ec_checks"] if r["site"] in ("PCT","CSE","EMM","ANH","JER")]
    points,kept,missing=assimilation.points(entries,g,run/"qual_ec.inp")
    for point,entry in zip(points,kept,strict=True):
        placements[entry["site"]]=int(g.channel_ids[point[1]])
    print(placements,missing)
    net,clock=network.read(tf,m["first"],21*24*12)
    (node,level),=clock.stage
    print("single stage",node,net.node_ids[node],clock.dt)
    assert net.node_ids[node]==361 and clock.dt==300
    # Compare the boundary by external DWR ID, never by transport-array slot.
    import h5py
    with h5py.File(tf,"r") as h:
        assert [int(r["ext_node_no"]) for r in h["hydro/geometry/stage_boundaries"][:]] == [361]
    j,side=next((j,int(net.node_ids[ch[1]]==361)) for j,ch in enumerate(net.channels)
                if 361 in (net.node_ids[ch[0]],net.node_ids[ch[1]]))
    assert np.array_equal(clock.truth_stage[:,j,side],level)
    print("stage verified",net.channel_ids[j],side)
    times=clock.t0+np.arange(1,clock.steps+1)*clock.dt
    assert times[-1]==hi and len(level)==len(times)
    sel=(times>=lo)&(times%900==0)
    data=dict(t=times[sel],MRZ=np.asarray(level)[sel])
    for site,channel in placements.items():
        j=net.channel_ids.index(channel)
        data[site]=clock.truth_stage[sel,j]
        data[site+"_flow"]=clock.truth_flow[sel,j]
    info={}
    with sqlite3.connect(db.as_uri()+"?mode=ro&immutable=1",uri=True) as store:
        for site in ("MRZ",*placements):
            for kind,expected in (("gage_height","m"),("discharge","m3/s")):
                rows=store.execute("SELECT t,value,unit,qualifier,fetched_at FROM obs JOIN series ON series_id=series.id "
                    "WHERE source='cdec' AND site=? AND parameter=? AND t>=? AND t<=? AND value IS NOT NULL ORDER BY t",
                    (site,kind,lo-21600,hi)).fetchall()
                flags=sorted({str(r[3]) for r in rows})
                assert all(r[2]==expected for r in rows)
                good=np.array([[t,x,s or 0] for t,x,u,f,s in rows if f is None or not str(f).strip()],float).reshape(-1,3)
                assert np.all(np.diff(good[:,0])>0)
                key=site+"_"+kind
                info[key]=dict(count=len(rows),used=len(good),flags=flags,units=expected)
                data[key]=good
                if rows:
                    print(key,len(rows),len(good),flags)
    assert all(driver.file_digest(p)==k for p,k in check.items())
    p=Path("estuary.npz")
    assert not p.exists() and not p.with_suffix(".json").exists()
    np.savez_compressed(p,**data)
    files=[p,Path(__file__),reference,Path(network.__file__)]
    rec=dict(start=lo,end=hi,node=int(net.node_ids[node]),placements=placements,inventory=info,
             inputs={p.name:v for p,v in check.items()},hashes={p.name:driver.file_digest(p) for p in files})
    p.with_suffix(".json").write_text(json.dumps(rec,indent=2)+"\n")


if __name__=="__main__":
    extract(Path(sys.argv[1]).resolve())
