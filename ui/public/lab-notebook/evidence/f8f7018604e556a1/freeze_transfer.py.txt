"""Freeze the exact three additional open starts before scoring any new observations."""
import json
from pathlib import Path
import pickle
import sys

import h5py
import numpy as np
from fdmr_plugins.dsm2.fields import tidefile_start,interval_s
from fdmr_plugins.dsm2.operated_quality import clock_of
from get_transfer import STARTS
from generate_wet import inventory,CHANNEL,PROOF,SITES
from generate_layers import CHECK
from down_project import endpoints,CFS,FT
from shear_score import CASES,W,X,digest,get
import passage
import wet
import taper

ROOT = Path(__file__).resolve().parents[1]
PRIOR = ROOT/"fork_transfer_20261231"/"receipt.json"
NOV = ROOT/"bay_november_20261227"/"water.npz"
PIN = "92ffea610a8dfd9bf655193d522fa36028bdf47f7bf97535fdb7244972d2af9e"
SCHEMES = {"both":wet.advance,"plan":passage.advance,"connected":passage.advance,"separate":passage.advance,
           **{name:taper.advance for name in taper.OPTIONS}}
STATIONS = {**SITES,**CHANNEL}


def reference(day,t,order,first,last):
    assert day in STARTS and t[0]==CASES[day]["issue"] and t[-1]==CASES[day]["last"]
    proof = {}
    if day=="11-19":
        path = last
        assert digest(NOV)==PIN
    else:
        path = first
        ref = json.loads(CHECK.read_bytes())["cases"]["oct03"]
        _,_,_,proof = endpoints(path,"10-03",order,ref)
    with h5py.File(path,"r") as h:
        ids = list(h["hydro/geometry/channel_number"][:])
        assert ids==order[:-2]
        q,z = h["hydro/data/channel flow"],h["hydro/data/channel stage"]
        start = tidefile_start(q.attrs["start_time"][0])
        for ds in (q,z):
            assert tidefile_start(ds.attrs["start_time"][0])==start and interval_s(ds.attrs["interval"][0])==300
        k = int((t[0]-start)//300)
        assert start+300*k==t[0] and k>=0 and np.all(np.diff(t)==300)
        take = slice(k,k+len(t))
        values = q[take].astype(float)*CFS
        levels = z[take].astype(float)*FT+h["hydro/geometry/channel_bottom"][:].T[None]*FT
        assert values.shape==levels.shape==(len(t),551,2)
        if day=="11-19":
            with np.load(NOV,allow_pickle=False) as archive:
                at = np.searchsorted(archive["t"],t)
                np.testing.assert_array_equal(archive["t"][at],t)
                pick = [ids.index(c) for c in archive["ids"]]
                np.testing.assert_array_equal(archive["ref"][at],values[:,pick])
            proof = dict(previous=digest(NOV),channels=len(pick),steps=len(t),
                         first=int(t[0]),last=int(t[-1]))
    return values,levels,proof


def project(day,first,last,out):
    assert day in STARTS and day!="09-18"
    source = json.loads(PRIOR.read_bytes())["cases"][day]
    water = W/"network.pickle" if day=="11-19" else W/day/"network.pickle"
    assert digest(water)==source["water"]==CASES[day]["water_sha256"]
    assert digest(X/"turnerfork"/(day+".npz"))==source["field"]
    net,_,_ = get(day)
    with water.open("rb") as f:
        g,h,_,z = pickle.load(f)
    shape = inventory(g)
    ticks = clock_of(g,h)
    i = np.flatnonzero((ticks>=CASES[day]["issue"]) & (ticks<=CASES[day]["last"]))
    t = ticks[i]
    assert len(t)==(3985 if day=="11-19" else 4033)
    np.testing.assert_array_equal(t[3::3],net["clock"])
    qref,zref,verified = reference(day,t,g.channel_ids,first,last)
    indices = np.array([g.channel_ids.index(c) for c in STATIONS.values()])
    positions = json.loads(PROOF.read_bytes())["stations"]
    at = np.array([.5]*len(SITES)+[positions[s]["options"][0]["fraction"] for s in CHANNEL])
    for s,c in CHANNEL.items():
        j = g.channel_ids.index(c)
        p = positions[s]["options"][0]
        assert p["code"]==c and g.node_ids[g.net.up[j]]==p["upstream"] and g.node_ids[g.net.down[j]]==p["downstream"]
    def interp(x):
        a = x[3::3].astype(float)
        return a[:,:,0]*(1-at)+a[:,:,-1]*at
    levels = np.stack([z[j][i][:,[0,-1]] for j in indices],axis=1)
    base = np.stack([interp(h.flow[i][:,indices]),interp(levels)],axis=2)
    dsm = np.stack([interp(qref[:,indices]),interp(zref[:,indices])],axis=2)
    assert np.isfinite(base+dsm).all()
    stage = np.stack([z[g.channel_ids.index(c)][i][:,[0,-1]].astype(float) for c in (389,390)],axis=1)
    records = dict(base=base,dsm=dsm,t=t[3::3])
    checks = {}
    for name,solve in SCHEMES.items():
        diff,checks[name] = solve(net,stage,indices,at,name)
        records[name] = base+diff
    target = out/(day+".npz")
    np.savez(target,**records)
    return dict(inventory=shape,reference=verified,field=source["field"],water=source["water"],
                n=len(net["clock"]),first=int(t[0]),last=int(t[-1]),checks=checks,predictions=digest(target))


def generate(first,last,out):
    out.mkdir(mode=0o700)
    studies = {d:project(d,first,last,out) for d in STARTS}
    (out/"receipt.json").write_text(json.dumps(studies,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    generate(*(Path(v) for v in sys.argv[1:]))
