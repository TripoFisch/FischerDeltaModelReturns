"""Compare historical potential corrections on frozen wet sections and currents."""
from pathlib import Path
import json
import sys
import time

import numpy as np

from qdiag import (REGION, boundary, correct, edge_flux, edge_normals, exchange,
                   load_inputs, sites, summaries)


class Recovery:
    """Steady (legacy), static re-trace, wet re-trace and fresh-FEM controls."""
    def __init__(self, m):
        self.m = m
        self.join = np.asarray(m.edges["delta"], int)
        self.sea = [edge for name, group in m.edges.items() if name != "delta" for edge in group]
        self.potential = correct._PotentialFlow(m, self.sea)
        self.trace = t = correct._BoundaryTrace(m, self.join, self.sea)
        self.en = edge_normals(m, t.edges)
        self.land = np.setdiff1d(np.arange(len(t.edges)), np.r_[t.sea,t.join])
        self.steady, self.reaction = self.potential.solve(m.depth, self.join, self.inflow(m.depth))
        self.restored = self.recover(self.steady.copy(), self.reaction, m.depth)

    def area(self, depth):
        a,b = self.trace.edges.T
        return self.trace.length * np.maximum((depth[a] + depth[b]) * .5, 0.)

    def inflow(self, depth):
        wet = self.area(depth)[self.trace.join]
        return wet / wet.sum()

    def recover(self, uv, reaction, depth):
        return self.trace.recover(uv, self.area(depth), self.inflow(depth), reaction, depth>0)

    def mode(self, depth, name):
        if name == "legacy":
            return self.steady
        if name == "restored":
            return self.restored
        if name == "scaled":
            k = self.trace.join
            area = self.area(depth)
            response = -(self.trace.normal @ self.restored.ravel())[k] @ area[k]
            if not .5 < response < 2.:
                raise ValueError("unsafe response")
            return self.restored / response
        if name == "trace":
            if np.any(depth <= 0):
                raise ValueError("static potential requires wet paths")
            return self.recover(self.steady.copy(), self.reaction, depth)
        if name == "full":
            uv,reaction = self.potential.solve(depth, self.join, self.inflow(depth))
            return self.recover(uv,reaction,depth)
        raise ValueError(name)


def section_flux(m,fields,cfg):
    out = {}
    for name,p,q in [("Benicia",(-122.125,38.030),(-122.125,38.071)),
                     ("Carquinez",(-122.225,38.035),(-122.225,38.085)),
                     ("Richmond",(-122.4,37.93),(-122.51,37.93)),
                     ("Golden Gate",*cfg["mouth"]["line"])]:
        a,b = (np.asarray(m.lonlat_to_xy(*r)) for r in (p,q))
        n = np.array([a[1]-b[1],b[0]-a[0]]) / np.linalg.norm(b-a)
        pts = exchange.line_points(m,a,b)
        out[name] = exchange.line_flow(m,pts,fields,n).sum(1)
    return out


def score(m,f,delta,added,rec):
    """Assess the correction as a float32 velocity increment, then as saved alongside the field."""
    t = rec.trace
    peak = np.hypot(*delta).max(axis=1)
    ends,land = [],[]
    for i,z in enumerate(f["level"]):
        flow = edge_flux(m,rec.en,*delta[:,i],z)
        before = edge_flux(m,rec.en,f["u"][i],f["v"][i],z)
        combined = edge_flux(m,rec.en,f["u"][i]+delta[0,i],f["v"][i]+delta[1,i],z)
        ends.append([-flow[t.join].sum(),flow[t.sea].sum(),
                     -(combined-before)[t.join].sum(),(combined-before)[t.sea].sum()])
        land.append(abs(flow[rec.land]).sum())
    ends = np.array(ends).T
    err = abs(ends - added)
    outcome = dict(peak_m_s=float(peak.max()), peak_p95_m_s=float(np.percentile(peak,95)),
                   max_join_miss=float(err[0].max()), max_sea_miss=float(err[1].max()),
                   max_join_saved_miss=float(err[2].max()), max_sea_saved_miss=float(err[3].max()),
                   max_land_absolute_flux=float(max(land)),
                   threshold_failures=(err > .01 + 2e-6 * abs(added)).sum(1).tolist())
    return ends[2], outcome


def compare(root, issue, mode_names, save=None):
    cfg = exchange.load(REGION)
    m,f,t,obs,direct,cov,support = load_inputs(root,issue)
    net,_,unit,checks = boundary(m,f)
    hz = 3600 / support["step_s"]
    added = obs - correct.tidal_mean(net,hz)
    rec = Recovery(m)
    z = f["level"]
    depths = z.mean(1)
    subset = np.argsort(depths)[np.linspace(0,len(z)-1,23).astype(int)]
    err = np.zeros(len(subset))
    for j,i in enumerate(subset):
        d = m.depth + z[i]
        ref = rec.mode(d,"full")
        err[j] = np.max(abs(ref - rec.mode(d,"trace"))) * abs(added[i])
    out = dict(archive=support, min_wet_depth_m=float(np.min(z + m.depth)),
               preflight_max_difference_m_s=summaries(err), modes={})
    sectors = section_flux(m,f,cfg)
    point = sites(m,unit,added)
    gauges = {k:d["node"] for k,d in point.items() if k.startswith("s") and "node" in d}
    n = len(t)
    merged = {"grid":t, "net":net, "added":added}
    for site, k in gauges.items():
        merged["base_"+site] = 100*np.column_stack([f["u"][:,k],f["v"][:,k]])
    for name in mode_names:
        start = time.process_time()
        delta = np.zeros((2,*z.shape),np.float32)
        for i in range(n):
            delta[:,i] = rec.mode(m.depth + z[i],name) * added[i]
        cost = time.process_time()-start
        inlet,report = score(m,f,delta,added,rec)
        report["correction_cpu_s"] = cost
        report["sections"] = {}
        q = section_flux(m,dict(u=delta[0],v=delta[1],level=z),cfg)
        for key,flux in q.items():
            report["sections"][key] = dict(added_m3_s=summaries(flux),
                after_m3_s=summaries(sectors[key]+flux),
                unbalanced_increase_m3_s=summaries(inlet-flux))
        residual = correct.tidal_mean(net+inlet,hz) - obs
        report["index_residual"] = {group:summaries(residual[sl]) for group,sl in
                                    [("all",slice(None)), ("first",slice(0,n//2)),
                                     ("second",slice(n//2,None)), ("covered",cov)]}
        report["meters_cm_s"] = {}
        for site,k in gauges.items():
            merged[name+"_"+site] = 100 * delta[:,:,k].T
            report["meters_cm_s"][site] = summaries(100*np.hypot(*delta[:,:,k]))
        out["modes"][name] = report
        print(name,round(cost,3),report["threshold_failures"],flush=True)
    if save:
        with Path(save).open("xb") as fp:
            np.savez_compressed(fp,**merged)
    return out


if __name__ == "__main__":
    root,dest = map(Path,sys.argv[1:3])
    modes = ("legacy","restored","scaled","trace","full")
    out = compare(root,"20261230T2100Z",modes,sys.argv[3] if len(sys.argv)>3 else None)
    with dest.open("x") as fp:
        json.dump(out,fp,indent=2,allow_nan=False)
        fp.write("\n")
