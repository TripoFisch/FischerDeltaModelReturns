"""Profile the archived budget increment only, without changing the carrier."""
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy.special import roots_legendre

HISTORY = Path(__file__).resolve().parent.parent / "bay_current_layers_20261231"
sys.path.insert(0,str(HISTORY))
import column
from wind import uncertainty
from profiles import SITES


def shapes(y, depth, speed):
    """Unit mean shape functions of fractional height y above the bed."""
    H = depth[:,None]
    a = .001/H
    norm = (1+a)*np.log1p(1/a)-1
    log = np.log1p(y/a)/norm
    surface = 2*y
    ustar = (.4/norm)*speed[:,None]
    weight = np.exp(-7200*.4*ustar/H)
    return dict(log=log, uniform=1.+0*y, surface=surface, deeper=12*y*(1-y)**2,
                mixing=log+weight*(surface-log))


def verify(depth, speed):
    x,w = roots_legendre(512)
    y = (x+1)/2
    mean = {k:float(np.max(np.abs(np.broadcast_to(a,(len(speed),len(y)))@(w/2)-1)))
            for k,a in shapes(y[None,:],depth,speed).items()}
    if max(mean.values())>1.e-6:
        raise ArithmeticError(mean)
    return mean


def point(archive, site, meta, prior):
    base = archive[site+"_raw"]
    repaired = archive[site+"_sturgeon"]
    change = repaired-base
    observed = archive[site+"_measured"].copy()
    orient = meta["deployment"]["orientation"]
    depth = meta["deployment"]["measured_depth"] + column.anomaly(archive[site+"_level"])
    y = column.sigma(meta,depth)
    observed[~np.isfinite(y)] = np.nan
    speed = np.linalg.norm(base,axis=1)
    if not np.all(np.isfinite(depth)&(depth>0)&np.isfinite(speed)):
        raise ValueError("unsupported carrier")
    residuals = verify(depth,speed)
    profiles = shapes(y,depth,speed)
    original = column.analytic(base,depth,y,.001)
    models = {"raw":original}
    for name,weight in profiles.items():
        models[name] = original + weight[:,:,None]*change[:,None,:]
    np.testing.assert_allclose(models["log"],column.analytic(repaired,depth,y,.001),rtol=0.,atol=1.e-12)
    groups = column.groups(repaired,column.reference(meta))
    slot = int(meta["realtime"])-1
    score, errors = {}, {}
    for key, field in models.items():
        summary = {}
        for name, selection in groups.items():
            stats = column.velocity_score(field[selection,slot],observed[selection,slot])
            bins = [column.velocity_score(field[selection,i],observed[selection,i]) for i in range(y.shape[1])]
            supported = [b["rmse"]**2 for b in bins if "rmse" in b]
            if orient == "down" and supported:
                stats["equalBinRms"] = math.sqrt(math.fsum(supported)/len(supported))
            if name == "all":
                stats["bins"] = bins
            summary[name] = stats
        score[key] = summary
        errors[key] = ((100*(field[:,slot]-observed[:,slot]))**2).sum(1)
    for key, origin in [("log","sturgeon"),("raw","raw")]:
        for part, control in prior["methods"][origin]["log"].items():
            now = score[key][part]
            if control["n"] != now["n"] or abs(control.get("rmse",0.)-now.get("rmse",0.))>1.e-8:
                raise ValueError((site,key,part,"wrong comparator"))
    for m in score.values():
        if [r["n"] for r in m["all"]["bins"]] != [r["n"] for r in score["log"]["all"]["bins"]]:
            raise ValueError("different sensor supports")
    intervals = {k:{c:uncertainty(v,errors[c],groups["all"]) for c in ("log","raw")}
                 for k,v in errors.items() if k not in ("log","raw")}
    return dict(nominalBin=slot+1, binAxis="depth" if orient=="down" else "lateral range",
                meanVelocityIncrementError=residuals, scores=score, defaultPaired=intervals)


def main(source, output):
    info = json.loads((HISTORY/"flowpack.json").read_bytes())
    prior = json.loads((HISTORY/"column.json").read_bytes())
    with source.open("rb") as f:
        digest = hashlib.file_digest(f,"sha256").hexdigest()
    with np.load(source) as archive:
        if not (np.diff(archive["grid"])==7200).all():
            raise ValueError("archive gap")
        rows = {s:point(archive,s,info[s],prior[s]) for s in SITES}
    for key, row in rows.items():
        print(key,{k:round(v["all"]["rmse"],4) for k,v in row["scores"].items()})
    with output.open("x") as f:
        json.dump(dict(inputSha256=digest,stations=rows),f,indent=2,allow_nan=False)
        f.write("\n")


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
