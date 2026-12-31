"""Seal one paired episode using the original SFBOFS cache and delivered fields."""
from datetime import datetime, timezone
import hashlib
import io
import json
import math
from pathlib import Path
import sys
import time

import numpy as np
from scipy.spatial import cKDTree

from fdmr_runner.native.fields import layout
from column import analytic, sigma
from profiles import SITES

ROOT = Path(__file__).resolve().parent
INPUTS = {
    "issued-pair-0445": "433b9f14241f71a37a2f0cd457131ffb0dc123dbb6b42a31770260d1fcb246a4",
    "issued-pair-geometry-0445": "159261c7c461798fac15859161d4e2ad6bff602aeb0a7e34a149bd2651258410"
}
FIRST = int(datetime.fromisoformat("2026-12-31T09:00:00+00:00").timestamp())
END = FIRST+42*3600
STOP = FIRST-1800
PUB = 1798699055
GRID = list(range(FIRST, END+1, 3600))


def check(ok, text):
    if not ok:
        raise ValueError(text)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def inputs(base):
    results = []
    for name, expected in INPUTS.items():
        folder = base/name
        raw = (folder/"source.json").read_bytes()
        check(sha(raw)==expected, "unknown input set")
        meta = json.loads(raw)
        check(meta["published"]==PUB and meta["source"]=="noaa-ofs:sfbofs cycle 20261231T0300Z",
              "cycle mismatch")
        for file, row in meta["files"].items():
            p = folder/file
            check(not p.is_symlink() and sha(p.read_bytes())==row["sha256"]
                  and row["mtime_ns"] <= PUB*10**9, "changed source")
        results.append((folder,meta))
    (data,a),(geo,b) = results
    check(a["index"]==b["index"] and a["geometry"]==b["files"]["bay.json"]["sha256"], "different issues")
    return data,geo


def nodes(geo, prior):
    g = json.loads((geo/"bay.json").read_bytes())
    with np.load(geo/"mesh.npz") as raw:
        # The coastal ownership cut changes node indices. Require a unique
        # one-to-one match within the published coordinate rounding interval.
        xy = np.column_stack((g["x"],g["y"]))
        tree = cKDTree(np.column_stack((raw["x"],raw["y"])))
        dist, candidates = tree.query(xy,k=2)
        take = candidates[:,0]
        check(np.max(dist[:,0])<.071 and np.min(dist[:,1])>.071 and len(set(take))==len(xy),
              "ambiguous cut")
        for key, name, tol in [("lon","lon",5.01e-6),("lat","lat",5.01e-6),("depth","depth_m",.00501)]:
            check(np.max(np.abs(raw[key][take]-g[name]))<=tol,"coordinate or bed changed")
        before = {tuple(sorted(t)) for t in raw["tri"]}
        check(all(tuple(sorted(t)) in before for t in take[np.array(g["triangles"])]),"unmatched triangle")
    for s in SITES:
        k = prior[s]["mesh"]["node"]
        for key in ("x","y","lat","lon","depth_m"):
            check(g[key][k]==prior["geometry"][key][k], "meter location changed")
    return take


def controls(folder, order, sites):
    flows, levels = {}, {}
    worst = 0.
    for f in sorted(folder.glob("*.fdf")):
        raw = f.read_bytes()
        spec = layout(io.BytesIO(raw))
        check(spec.reach=="bay" and spec.elements==len(order) and spec.stride==3600, "wrong field")
        col = spec.column("level")
        for i,t in enumerate(spec.times):
            if t < FIRST-86400 or t>END:
                continue
            check(t not in levels, "duplicate time")
            frame = spec.frame(raw,i)
            levels[t] = frame["level"][0,sites].astype(float)
            if t>=FIRST:
                stamp = datetime.fromtimestamp(t,timezone.utc).strftime("%Y%m%dT%H%MZ")
                with np.load(folder/(stamp+".npz"),allow_pickle=False) as source:
                    error = np.abs(source["level"][order]-frame["level"][0])
                    check(np.isfinite(error[sites]).all() and
                          np.nanmax(error) <= abs(col.scale)*.5+1.e-6, "water-level mismatch")
                    worst = max(worst,float(np.nanmax(error)))
                    baseline = np.array([source[k][order[sites]] for k in ("u","v")],float).T
                    issued = np.array([frame[k][0,sites] for k in ("u","v")],float).T
                    flows[t] = np.stack([baseline,issued])
    check(sorted(flows)==GRID and sorted(levels)==list(range(FIRST-86400,END+1,3600)), "clock gap")
    eta = np.stack([levels[t] for t in sorted(levels)])
    anomaly = eta[24:]-np.stack([eta[i:i+25].mean(0) for i in range(len(GRID))])
    vectors = np.stack([flows[t] for t in GRID])
    check(np.isfinite(vectors).all() and np.isfinite(eta).all(), "nonfinite carrier")
    return vectors, anomaly, worst


def compute(root):
    folder,geo = inputs(root)
    stations = ROOT.parent/"bay_current_layers_20261231/flowpack.json"
    prior = json.loads(stations.read_bytes())
    old = root/"native-cycle/versions/ours/geometry/bay.json"
    check(sha(old.read_bytes())=="ac83c5d972b3f091cee5de8cc04db4921162246bbe13a380866f79457cfe02de",
          "earlier issue geometry")
    prior["geometry"] = json.loads(old.read_bytes())
    order = nodes(geo,prior)
    sites = [prior[s]["mesh"]["node"] for s in SITES]
    vectors, anomaly, worst = controls(folder,order,sites)
    rows = []
    for j,s in enumerate(SITES):
        meta = prior[s]
        depth = meta["deployment"]["measured_depth"] + anomaly[:,j]
        slot = int(meta["realtime"])-1
        y = sigma(meta,depth)[:,slot:slot+1]
        a,b = vectors[:,0,j],vectors[:,1,j]
        loga = analytic(a,depth,y,.001)[:,0]
        logb = analytic(b,depth,y,.001)[:,0]
        modes = dict(sourceMean=a, sturgeonMean=b, sourceLog=loga, sturgeonLog=logb,
                     uniformIncrement=loga+(b-a))
        for i,t in enumerate(GRID):
            rows.append(dict(site=s, bin=slot+1, t=t, velocities={k:v[i].tolist() for k,v in modes.items()}))
    return rows, dict(sites=SITES, mapped=len(order), maxLevelDifferenceM=worst,
                      sensors=sha(stations.read_bytes()), sourceNodes=order[sites].tolist())


def seal(root, out):
    check(PUB < time.time() < STOP and not out.exists(),"late or duplicate")
    rows, stats = compute(root)
    payload = json.dumps(rows,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    out.mkdir(mode=0o700)
    (out/"forecast.json").write_bytes(payload)
    locked = math.ceil(time.time())
    check(locked < STOP,"too late")
    receipt = dict(**stats,published=PUB,locked=locked,first=FIRST,last=END,
                   forecasts=len(rows),payload=sha(payload),inputs=INPUTS,
                   code=sha(Path(__file__).read_bytes()),plan=sha((ROOT/"plan.md").read_bytes()))
    (out/"lock-receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
    for file in out.iterdir():
        file.chmod(0o400)
    out.chmod(0o500)
    print(locked,len(rows),stats,receipt["payload"])


if __name__=="__main__":
    seal(*map(Path,sys.argv[1:]))
