"""Check every existing water link, then save alternative trajectories before scoring."""
from pathlib import Path
import json
import pickle
import sys

import numpy as np
from fdmr_plugins.dsm2.operated_quality import clock_of
from fork_project import SITES, DATES
from generate_layers import CHECK
from down_project import CHANNEL
from wet import OPTIONS,advance
from shear_score import W,X,CASES,get,digest

HERE = Path(__file__).resolve().parent
PROOF = HERE.parent/"fork_downstream_20261231"/"receipt.json"
CHECKS = (302,307,308,316)


def inventory(g):
    ids = []
    for name in CHECKS:
        node = g.node_ids.index(name)
        touching = [c for j,c in enumerate(g.channel_ids) if node in (g.net.up[j],g.net.down[j])]
        sources = [s for s,v in zip(g.qext_names,g.qext_at,strict=True) if v==node]
        assert all(s in ("dicu_div_"+str(name),"dicu_drain_"+str(name),"dicu_seep_"+str(name),"yolo") for s in sources)
        assert not (np.asarray(g.net.open_node)==node).any()
        ids.append(dict(node=name,channels=touching,sources=sources))
    assert not any("prospect" in p.lower() for p in g.pool_names)
    assert sorted(ids[1]["channels"])==[388,389] and sorted(ids[2]["channels"])==[389,390]
    return dict(pools=g.pool_names,nodes=ids)


def fields(day,base,down):
    label = DATES[day]
    proof = json.loads(PROOF.read_bytes())
    reference = json.loads(CHECK.read_bytes())["cases"][label]
    path = W/day/"network.pickle"
    assert digest(path)==reference["water"]==CASES[day]["water_sha256"]
    assert digest(X/"turnerfork"/(day+".npz"))==reference["field"]
    net,_,_ = get(day)
    with path.open("rb") as file:
        g,h,_,levels = pickle.load(file)
    info = inventory(g)
    t = clock_of(g,h)
    ix = np.flatnonzero((t>=CASES[day]["issue"]) & (t<=CASES[day]["last"]))
    np.testing.assert_array_equal(t[ix[3::3]],net["clock"])
    ids = [g.channel_ids.index(c) for c in (389,390)]
    stage = np.stack([levels[j][ix][:,[0,-1]].astype(float) for j in ids],axis=1)
    picks = np.array([g.channel_ids.index(c) for c in (*SITES.values(),*CHANNEL.values())])
    fractions = np.array([.5]*len(SITES)+[proof["stations"][s]["options"][0]["fraction"] for s in CHANNEL])
    src = base/(label+".npz")
    extra = down/(label+".npz")
    assert digest(src)==reference["source"] and digest(extra)==proof["cases"][label]["predictions"]
    with np.load(src,allow_pickle=False) as old,np.load(extra,allow_pickle=False) as new:
        np.testing.assert_array_equal(old["t"],net["clock"])
        np.testing.assert_array_equal(new["t"],net["clock"])
        original = {k:old[k] for k in ("t","base","dsm","earlier")}
        more = {k:np.stack([new[s+"_site"][:,j,:] for s in CHANNEL],axis=1)
                for j,k in enumerate(("base","dsm"))}
    info.update(source=digest(src),downstream=digest(extra),water=digest(path),field=reference["field"])
    return net,stage,picks,fractions,original,more,info


def run(base,down,out,options=OPTIONS,solve=advance):
    out.mkdir(mode=0o700)
    cases = {}
    for day,label in DATES.items():
        net,stage,picks,fractions,original,more,info = fields(day,base,down)
        checks = {}
        for mode in options:
            values,checks[mode] = solve(net,stage,picks,fractions,mode)
            original[mode] = original["base"]+values[:,:len(SITES)]
            more[mode] = more["base"]+values[:,len(SITES):]
        target,secondary = out/(label+".npz"),out/(label+"-downstream.npz")
        np.savez(target,**original)
        np.savez(secondary,t=original["t"],**more)
        cases[label] = dict(**info,checks=checks,predictions=digest(target),secondary=digest(secondary))
    (out/"receipt.json").write_text(json.dumps(dict(cases=cases),indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    run(*(Path(p) for p in sys.argv[1:]))
