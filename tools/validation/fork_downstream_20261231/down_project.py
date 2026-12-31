"""Lock the same open Sturgeon and DSM2 endpoints at three new station positions."""
import hashlib
import json
from pathlib import Path
import pickle
import sys

import h5py
import numpy as np
from fdmr_plugins.dsm2.fields import tidefile_start, interval_s
from fdmr_plugins.dsm2.operated_quality import clock_of
from fork_project import DATES, OLD
from generate_layers import CHECK
from get_meter import sha
from locations import locations
from shear_score import CASES, W, digest

FT = .3048
CFS = FT**3
CHANNEL = {"MIR":390,"RYF":398,"SGG":401}
SUTTER = (379,380,381,388,389,390,398)


def endpoints(path,day,order,reference):
    """Read the exact open slice and compare the archived 18-channel extract."""
    label = DATES[day]
    previous = OLD/("seasonbend-"+label+"-control.npz")
    assert digest(previous)==reference["reference"]
    with np.load(previous,allow_pickle=False) as checks, h5py.File(path,"r") as h:
        flow = h["hydro/data/channel flow"]
        level = h["hydro/data/channel stage"]
        codes = h["hydro/geometry/channel_number"][:].tolist()
        assert codes==order[:-2]
        t = checks["t"].astype(np.int64)
        assert t[0]==CASES[day]["issue"] and t[-1]==CASES[day]["last"]
        assert len(t)==4033 and np.all(np.diff(t)==300)
        t0 = tidefile_start(flow.attrs["start_time"][0])
        for ds in (flow,level):
            assert tidefile_start(ds.attrs["start_time"][0])==t0
            assert interval_s(ds.attrs["interval"][0])==300
        ix = (int(t[0])-t0)//300
        assert ix>=0 and ix*300+t0==t[0]
        selection = slice(ix,ix+len(t))
        q = flow[selection].astype(float)*CFS
        z = level[selection].astype(float)*FT+h["hydro/geometry/channel_bottom"][:].T.astype(float)[None]*FT
        ids = [codes.index(i) for i in checks["ids"]]
        assert len(ids)==18
        np.testing.assert_array_equal(q[:,ids],checks["ref"])
        np.testing.assert_array_equal(z[:,ids],checks["ref_z"])
    proof = dict(previous=digest(previous),channels=len(ids),steps=len(t),
                 first=int(t[0]),last=int(t[-1]),flow=hashlib.sha256(q.tobytes()).hexdigest(),
                 level=hashlib.sha256(z.tobytes()).hexdigest())
    return q,z,t,proof


def sample(day,stations,tide,out):
    path = W/day/"network.pickle"
    label = DATES[day]
    reference = json.loads(CHECK.read_bytes())["cases"][label]
    assert digest(path)==CASES[day]["water_sha256"]==reference["water"]
    with path.open("rb") as f:
        g,h,_,z = pickle.load(f)
    time = clock_of(g,h)
    qref,zref,t,proof = endpoints(tide,day,g.channel_ids,reference)
    keep = np.searchsorted(time,t)
    np.testing.assert_array_equal(time[keep],t)
    arms = [g.channel_ids.index(k) for k in SUTTER]
    assert all(g.net.down[i]==g.net.up[j] for i,j in zip(arms,arms[1:]))
    proof["water"] = digest(path)
    fields = dict(t=t[3::3])
    for s,c in CHANNEL.items():
        first,*next_arms = stations[s]["options"]
        assert first["code"]==c and first["distance"]<first["width_min"]
        assert all(r["distance"]>r["width_max"] for r in next_arms)
        j = g.channel_ids.index(c)
        assert g.node_ids[g.net.up[j]]==first["upstream"]
        assert g.node_ids[g.net.down[j]]==first["downstream"]
        for pos,f in (("site",first["fraction"]),("center",.5)):
            def interp(series):
                return (series[3::3,0]*(1-f)+series[3::3,-1]*f).astype(float)
            now = np.column_stack([interp(h.flow[keep,j,:].astype(float)),interp(z[j][keep].astype(float))])
            ref = np.column_stack([interp(qref[:,j]),interp(zref[:,j])])
            assert np.isfinite(now+ref).all()
            fields[s+"_"+pos] = np.stack([now,ref],axis=1)
    target = out/(label+".npz")
    np.savez(target,**fields)
    proof["predictions"] = sha(target)
    return proof


def main(source,archive,tide,out):
    mapped = locations(source,archive)
    out.mkdir(mode=0o700)
    mapped["cases"] = {label:sample(d,mapped["stations"],tide,out) for d,label in DATES.items()}
    (out/"receipt.json").write_text(json.dumps(mapped,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main(*(Path(p) for p in sys.argv[1:]))
