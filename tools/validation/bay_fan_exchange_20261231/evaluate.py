"""Test edge sharing at the four default bins and the Martinez pier."""
from contextlib import ExitStack
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np

from extract import PARENT
from fan import component, require, Space, relax
from patch import Survey, column, patch, quadrature, survey, SITES, uncertainty


def scores(vel, measured, selection):
    return {k: column.velocity_score(vel[where],measured[where]) for k,where in selection.items()}


def study(m, cache, atlas, meta, location, site, control):
    label, nodes, xy, at = location
    seed, = np.where((m.tri == nodes).all(axis=1))[0]
    candidate = np.flatnonzero(np.isin(m.tri,nodes).any(axis=1))
    tri = m.tri[candidate]
    local, = np.flatnonzero(candidate==seed)
    # Use a common local tangent plane throughout. Exact interpolation of
    # coordinates on the original triangle retains the sensor's transverse offset.
    lonlat = np.column_stack((m.lon,m.lat)).astype(float)
    points = np.column_stack((np.ones(len(lonlat)),lonlat))
    transform = np.linalg.solve(points[nodes],xy)
    coords = points@transform
    np.testing.assert_allclose(coords[nodes],xy,atol=1e-6,rtol=0.)
    ix = np.searchsorted(m.vertices,nodes)
    heights = m.depth[m.vertices].astype(float)+m.level.astype(float)
    bin_ = int(meta["realtime"])-1
    measured = cache[site+"_measured"][:,bin_]
    tide = column.anomaly(cache[site+"_level"])
    depth = meta["deployment"]["measured_depth"]+tide
    pos = column.sigma(meta,depth)[:,bin_:bin_+1]
    factor = column.analytic(np.ones_like(measured),depth,pos,.001)[:,0]
    windows = column.groups(cache[site+"_sturgeon"],column.reference(meta))
    profiles = {}
    estimates = {}
    errors = {}
    for origin in ("sturgeon","raw"):
        velocity = getattr(m,origin)
        base = np.einsum("ntd,t->nd",velocity[:,ix],at)
        estimates[origin] = dict(linear=base)
        profiles[origin] = dict(linear=scores(base*factor,measured,windows))
        actual = profiles[origin]["linear"]["all"]
        expected = control["results"][origin]["p1_log"]["all"]
        require(actual["n"] == expected["n"] and abs(actual["rmse"]-expected["rmse"])<1.e-8,
                "linear control mismatch")
    controls = {origin: control["results"][origin].get("n32_p2_log",{}).get("all")
                for origin in profiles}
    result = dict(nodes=nodes.tolist(), seed=int(seed), candidates=len(candidate),
                  originalClosed=controls, profile=profiles, grids={})
    for n in (16,32):
        lam, w = quadrature(n)
        shape = [survey(atlas,m,t,lam,w) for t in tri]
        wet = np.min(heights[:,np.searchsorted(m.vertices,tri)],axis=(0,2))>0
        eligible = {i for i,(_,info) in enumerate(shape) if wet[i] and info["finite_fraction"]>=.95}
        keep = component(tri,int(local),eligible)
        diag = result["grids"][str(n)] = dict(
            kept=candidate[keep].tolist(), dry=int((~wet).sum()),
            survey=[dict(cell=int(cell),areaCoverage=row[1]["finite_fraction"],
                         dryFraction=row[1]["dry_fraction"]) for cell,row in zip(candidate,shape,strict=True)],
            checks={})
        if len(keep)<2:
            diag["unsupported"] = "no shared wet side"
            continue
        used = np.unique(tri[keep])
        ids = np.searchsorted(m.vertices,used)
        np.testing.assert_array_equal(m.vertices[ids],used)
        cells = np.searchsorted(used,tri[keep])
        bed = np.asarray([shape[j][0] for j in keep])
        z = m.depth[used].astype(float)
        height = heights[:,ids]
        here = keep.index(local)
        for extra in [False,True]:
            fixed = Space(cells,coords[used],False)
            diag["freeVertices"] = fixed.nfree
            if extra and fixed.nfree == 0:
                diag["unsupportedFan"] = "no wet interior vertex"
                continue
            space = Space(cells,coords[used],True) if extra else fixed
            target = space.basis(here,at[None,:])[0]
            for origin in profiles:
                velocity = getattr(m,origin)[:,ids]
                flat, _ = space.fit(lam,w,(z[cells]@lam.T)*2.,z,height[:3],velocity[:3])
                require(abs(flat).max()<1.e-8, "uniform relief")
                psi, area = space.fit(lam,w,bed,z,height,velocity)
                cases = {"edge": psi}
                if extra:
                    cases = {"fan": psi, "memory": relax(psi,cells,area,height,velocity,7200)}
                for mode, coefs in cases.items():
                    name = f"{mode}{n}"
                    check = space.check(coefs)
                    if mode=="edge":
                        require(check["internal_m3s"]<1e-8, "internal through-flow")
                    perturb = coefs@target / (height[:,cells[here]]@at)[:,None]
                    check["peakPerturbationAtBin_ms"] = float(np.linalg.norm(perturb,axis=1).max())
                    diag["checks"][origin+"_"+mode] = check
                    estimates[origin][name] = estimates[origin]["linear"] + perturb
    for origin, modes in estimates.items():
        errors[origin] = {}
        for name, u in modes.items():
            v = u * factor
            score = scores(v,measured,windows)
            profiles[origin][name] = score
            require(score["all"]["n"] == profiles[origin]["linear"]["all"]["n"],
                    "changing sensor coverage")
            errors[origin][name] = ((100*(v-measured))**2).sum(1)
    result["paired"] = {
        k: {label: uncertainty(a,b,windows["all"]) for label,b in (
            ("control",errors["sturgeon"]["linear"]),("sameMethodOnRaw",errors["raw"][k]))}
        for k,a in errors["sturgeon"].items() if k!="linear"}
    return result


def main(folder, source, output):
    info = json.loads((PARENT/"flowpack.json").read_bytes())
    geo = json.loads((PARENT/"sections.json").read_bytes())
    original = json.loads((PARENT/"patch.json").read_bytes())
    with np.load(source) as raw:
        m = SimpleNamespace(**dict(raw))
    report = {}
    with np.load(folder/"vectors.npz") as cache, ExitStack() as stack:
        np.testing.assert_array_equal(cache["grid"],m.grid)
        require((np.diff(m.grid)==7200).all(), "wrong timestep")
        atlas = Survey(folder,geo["provenance"],stack)
        for site in SITES:
            rows = report[site] = {}
            for location in patch(m,geo["sections"][site]["1"]):
                name = location[0]
                r = rows[name] = study(m,cache,atlas,info[site],location,site,original[site][name])
                print(site,name,{k:round(v["all"]["rmse"],3) for k,v in r["profile"]["sturgeon"].items()},flush=True)
    with output.open("x") as out:
        json.dump(report,out,allow_nan=False,indent=2)
        out.write("\n")


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
