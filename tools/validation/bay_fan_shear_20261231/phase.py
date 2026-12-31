"""Competing limits on depth-driven exchange, registered after the first fan test."""
from contextlib import ExitStack
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
PARENT = ROOT / "bay_fan_exchange_20261231"
CURRENT = ROOT / "bay_current_layers_20261231"
sys.path[:0] = [str(PARENT),str(CURRENT),str(ROOT/"bay_exchange_20261231")]
from fan import require, Space
from patch import patch, quadrature, column, uncertainty, survey, Survey, SITES


def background(u):
    """Causal trapezoidal mean over 12 full two-hour steps plus half a step."""
    if len(u)<14:
        raise ValueError("short archive")
    area = np.cumsum((u[1:]+u[:-1])*.5, axis=0)
    full = area[12:]-area[:-12]
    tail = (3*u[1:-12]+u[:-13])/8.
    # Do not provide a partial estimate. First 13 excluded by the warm-up.
    out = np.zeros_like(u)
    out[13:] = (full+tail)/12.5
    return out


def terms(space, z, lam, weight):
    """Velocity norm and a second, independent tangential trace penalty."""
    gram = np.zeros((space.size,space.size))
    penalty = np.zeros_like(gram)
    centroids = space.xy[space.tri].mean(axis=1)
    for i,t in enumerate(space.tri):
        x = space.xy[t]
        area = .5*abs(np.linalg.det(x[1:]-x[:1]))
        b = space.basis(i,lam)
        gram += np.einsum("nkx,njx,n->kj",b,b,area*weight/(lam@z[t]),optimize=True)
    x = .5 + np.array([-1.,1.])/(2*np.sqrt(3))
    for (a,b),cells in space.edges.items():
        length = np.linalg.norm(space.xy[b]-space.xy[a])
        along = (space.xy[b]-space.xy[a])/length
        normal = along[::-1]*np.array([1.,-1.])
        h = z[a]*(1-x)+z[b]*x
        traces = np.zeros((len(x),space.size))
        distance = 0.
        for j,i in enumerate(cells):
            tri = space.tri[i].tolist()
            c = np.zeros((len(x),3))
            c[:,tri.index(a)] = 1-x
            c[:,tri.index(b)] = x
            traces += (-1)**j * (space.basis(i,c)@along)/h[:,None]
            distance += abs((centroids[i]-space.xy[a])@normal)
        penalty += .5*length*distance*(traces.T*h)@traces
    require(np.linalg.eigvalsh(gram).min()>0 and np.linalg.eigvalsh(penalty).min()>-1.e-10,
            "indefinite metric")
    return gram, penalty


def alternatives(space, z, lam, w, bed, height, u):
    gram, penalty = terms(space,z,lam,w)
    fixed,_ = space.fit(lam,w,bed,z,height,u)
    mean,_ = space.fit(lam,w,bed,z,height,background(u))
    tide,_ = space.fit(lam,w,bed,z,height,u-background(u))
    np.testing.assert_allclose(tide+mean,fixed,rtol=1.e-11,atol=1.e-10)
    smooth = np.linalg.solve(gram+penalty,gram@fixed.T).T
    def jump(coef):
        return np.einsum("tk,km,tm->t",coef,penalty,coef)
    require(np.all(jump(smooth) <= jump(fixed)+1.e-8), "shear norm increased")
    return dict(parent=fixed, tide=tide, shear=smooth, residual=mean)


def trial(m, cache, atlas, meta, loc, site, earlier):
    label, nodes, xy, at = loc
    seed, = np.flatnonzero((m.tri==nodes).all(axis=1))
    lonlat = np.column_stack((m.lon,m.lat)).astype(float)
    points = np.column_stack((np.ones(len(lonlat)),lonlat))
    coords = points @ np.linalg.solve(points[nodes],xy)
    primary = int(meta["realtime"])-1
    reading = cache[site+"_measured"][:,primary]
    depth = meta["deployment"]["measured_depth"]+column.anomaly(cache[site+"_level"])
    elevation = column.sigma(meta,depth)[:,primary:primary+1]
    profile = column.analytic(np.ones_like(reading),depth,elevation,.001)[:,0]
    periods = column.groups(cache[site+"_sturgeon"],column.reference(meta))
    require(not periods["all"][:13].any(), "insufficient burn-in")
    out = {}
    for n in (16,32):
        lam,w = quadrature(n)
        kept = earlier["grids"][str(n)]["kept"]
        used = np.unique(m.tri[kept])
        ids = np.searchsorted(m.vertices,used)
        np.testing.assert_array_equal(m.vertices[ids],used)
        cells = np.searchsorted(used,m.tri[kept])
        z = m.depth[used].astype(float)
        h = z+m.level[:,ids].astype(float)
        here = kept.index(int(seed))
        space = Space(cells,coords[used],False)
        beds = np.array([survey(atlas,m,t,lam,w)[0] for t in m.tri[kept]])
        target = space.basis(here,at[None,:])[0]
        position = cells[here]
        checks = {}
        errors = {}
        rows = {}
        for origin in ("sturgeon","raw"):
            u = getattr(m,origin)[:,ids]
            control = np.einsum("ntd,t->nd",u[:,position],at)
            models = alternatives(space,z,lam,w,beds,h,u)
            velocities = dict(linear=control)
            for mode, coef in models.items():
                budget = space.check(coef)
                require(budget["internal_m3s"] < 1.e-8, "new edge flow")
                change = (coef@target)/(h[:,position]@at)[:,None]
                velocities[mode] = control+change
                budget["peakChange_ms"] = float(np.linalg.norm(change,axis=1).max())
                checks[origin+"_"+mode] = budget
            rows[origin],errors[origin] = {},{}
            for mode, velocity in velocities.items():
                v = velocity*profile
                result = {k: column.velocity_score(v[i],reading[i]) for k,i in periods.items()}
                rows[origin][mode] = result
                errors[origin][mode] = ((100*(v-reading))**2).sum(1)
                ref = earlier["profile"][origin]["edge"+str(n) if mode=="parent" else "linear"]
                for period in periods:
                    require(result[period]["n"]==ref[period]["n"], "pair counts")
                    if mode in ("parent","linear"):
                        require(abs(result[period]["rmse"]-ref[period]["rmse"])<1.e-8, "reference drift")
        differences = {
            mode: {k:uncertainty(err,b,periods["all"]) for k,b in (
                ("linear",errors["sturgeon"]["linear"]),("raw",errors["raw"][mode]))}
            for mode,err in errors["sturgeon"].items() if mode not in ("parent","linear")}
        out[str(n)] = dict(checks=checks, scores=rows, paired=differences)
    print(site,label,{k:round(v["all"]["rmse"],3) for k,v in out["32"]["scores"]["sturgeon"].items()})
    return out


def main(folder,source,output):
    earlier = json.loads((PARENT/"scores.json").read_bytes())
    meta = json.loads((CURRENT/"flowpack.json").read_bytes())
    geo = json.loads((CURRENT/"sections.json").read_bytes())
    with np.load(source) as data:
        m = SimpleNamespace(**dict(data))
    with ExitStack() as stack, np.load(folder/"vectors.npz") as cache:
        np.testing.assert_array_equal(cache["grid"],m.grid)
        require((np.diff(m.grid)==7200).all(), "unsupported clock")
        atlas = Survey(folder,geo["provenance"],stack)
        report = {s: {loc[0]: trial(m,cache,atlas,meta[s],loc,s,earlier[s][loc[0]])
                      for loc in patch(m,geo["sections"][s]["1"])} for s in SITES}
        with output.open("x") as dest:
            json.dump(report,dest,indent=2,sort_keys=True,allow_nan=False)
            dest.write("\n")


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
