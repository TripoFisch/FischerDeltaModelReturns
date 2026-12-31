"""Generate and seal each registered active fork response without station input."""
import json
from pathlib import Path
import pickle
import sys

import numpy as np
from fdmr_plugins.dsm2.operated_quality import clock_of
from fork_project import DATES, SITES
from generate_layers import CHECK
from heads import advance, angles

COMPLETE = ("static", "energy")
from shear_score import get, digest, W, X, CASES

SHAPES = Path(__file__).resolve().parents[1]/"bay_channel_shapes_20261228"/"forks.json"
PIN = "5a94b08b8e2f930c5808e32b42472cfc195e815fd8045f800baef204b1cfcd0a"
BRANCHES = ((418,419,379),(419,420,383),(422,423,366))
NODES = (339,340,343)


def water(day, net):
    path = W/day/"network.pickle"
    assert digest(path) == CASES[day]["water_sha256"]
    with path.open("rb") as stream:
        g,h,_,_ = pickle.load(stream)
    clock = clock_of(g,h)
    selection = np.flatnonzero((clock>=CASES[day]["issue"]) & (clock<=CASES[day]["last"]))
    np.testing.assert_array_equal(clock[selection[3::3]],net["clock"])
    assert g.channel_ids[-2:]==[("river","cosumnes","MCC"),("river","cosumnes",446)]
    np.testing.assert_array_equal(net["codes"],g.channel_ids[:-2]+[-1,-1])
    rows = []
    for node, codes in zip(NODES,BRANCHES,strict=True):
        index = g.node_ids.index(node)
        ids = [g.channel_ids.index(c) for c in codes]
        assert g.net.down[ids[0]] == g.net.up[ids[1]] == g.net.up[ids[2]] == index
        assert set(ids) == set(np.flatnonzero((np.asarray(g.net.up)==index) | (np.asarray(g.net.down)==index)))
        rows.append(ids)
    branches = np.array(rows)
    side = np.array([1,0,0])
    sign = np.array([-1.,1.,1.])
    q = h.flow[selection[:,None,None],branches,side]*sign
    area = h.volume[selection[:,None,None],branches].astype(float)/np.asarray(g.net.length)[branches]
    assert area.min() > 0 and q.shape==(4033,3,3)
    return branches,q,area


def project(day, folder, out, modes=COMPLETE, solve=advance):
    label = DATES[day]
    assert digest(SHAPES)==PIN
    geometry = json.loads(SHAPES.read_bytes())
    source = folder/(label+".npz")
    ref = json.loads(CHECK.read_bytes())["cases"][label]
    assert digest(source)==ref["source"]
    assert digest(X/"turnerfork"/(day+".npz"))==ref["field"]
    assert ref["water"]==CASES[day]["water_sha256"]
    net, flow, _ = get(day)
    picks = np.array([list(net["codes"]).index(c) for c in SITES.values()])
    branches, q, area = water(day, net)
    with np.load(source,allow_pickle=False) as src:
        data = {k:src[k] for k in ("t","base","earlier","dsm")}
    np.testing.assert_array_equal(data["t"],net["clock"])
    np.testing.assert_allclose(flow[3::3,picks],data["base"][:,:,0],atol=1.e-10)
    checks = {}
    for mode in modes:
        direction = angles(geometry,BRANCHES,mode)
        change,checks[mode] = solve(net,q,picks,branches,area,direction,mode)
        data[mode] = data["base"]+change
        print(label,mode,checks[mode]["max_iteration"],flush=True)
    final = out/(label+".npz")
    np.savez(final,**data)
    return dict(source=ref["source"],field=ref["field"],water=ref["water"],shape=PIN,
                predictions=digest(final),area_min=area.min(axis=0).tolist(),
                area_max=area.max(axis=0).tolist(),checks=checks)


def main(folder,out,modes=COMPLETE,solve=advance):
    out.mkdir(mode=0o700)
    cases = {label:project(day,folder,out,modes,solve) for day,label in DATES.items()}
    (out/"receipt.json").write_text(json.dumps(dict(cases=cases),indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main(*(Path(p) for p in sys.argv[1:]))
