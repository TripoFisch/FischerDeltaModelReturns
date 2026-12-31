"""Compare the same forecast between hour marks and select tracer launch sites."""
from pathlib import Path
import argparse
import numpy as np

from audit import (Edition, aggregate, epoch, match, outward, require, save, shared_inputs, stat,
                   subset, utc, volume_diff, windows)


def selected(source, changed):
    ed, original, clocks, tn, x, y, hourly, steps, b, _ = shared_inputs(source)
    candidate = Edition(changed/"versions/ours")
    mask = windows(hourly,max(clocks.values()))["forecast"]
    t = hourly[mask]
    b = b[mask]
    ty, v = candidate.water("bay")
    common, _, rows = subset(t,ty)
    require(np.array_equal(t,common), "unpaired velocity field")
    v = v[rows]
    mesh = ed.mesh["bay"]
    edges = mesh.edges["delta"]
    original_q = -aggregate(outward(mesh,edges,b),ed.seg,len(ed.ids))
    updated_q = -aggregate(outward(mesh,edges,v),ed.seg,len(ed.ids))
    interval = (tn >= t[0]) & (tn <= t[-1])
    targets = tn[interval]
    truth = (y-x)[interval]
    require((np.diff(targets)==900).all() and np.array_equal(targets[::4],t), "quarter hour gap")
    forecast = np.column_stack([np.interp(targets,t,col) for col in (updated_q-original_q).T])
    residual = forecast-truth
    net = residual.sum(axis=1)
    group = np.arange(100)
    tidal = np.array([net[start+group].mean() for start in range(0,len(net)-99,100)])
    summary = {"first":utc(t[0]),"last":utc(t[-1]),"all_quarters":stat(residual),
               "off_hour":stat(residual[targets%3600!=0]), "net":stat(net), "mean_25h":stat(tidal),
               "net_volume_difference_m3":volume_diff(targets,net),
               "network_net_change_m3":volume_diff(targets,truth.sum(axis=1)),
               "network_total_unsigned_m3":volume_diff(targets,abs(truth).sum(axis=1))}
    stamp = epoch("2026-12-31T06:00Z")
    pos = np.flatnonzero(t==stamp).item()
    ix = np.flatnonzero(tn==stamp).item()
    order = match(ed, original)
    chosen = []
    for j in np.argsort(-y[ix]):
        cut = original.cuts[order[j]]
        f = cut["at"]
        if y[ix,j] <= 0 or not 0 < f < 1:
            continue
        start = f-min(.01,f/2) if cut["inside"]=="down" else f+min(.01,(1-f)/2)
        chosen.append({"label":f"channel-{ed.ids[j]}", "q_m3_s":float(y[ix,j]),
                       "release":{"network":{"id":"delta","element":cut["element"],"fraction":start}}})
        if len(chosen)==3:
            break
    sites = set()
    for label, water in (("base",b),("candidate",v)):
        edge = mesh.edges["coast"]
        q = outward(mesh,edge,water[pos:pos+1])[0]
        i = int(q.argmax())
        if q[i] <= 0 or i in sites:
            continue
        sites.add(i)
        tri, = [j for j,row in enumerate(mesh.tri) if set(edge[i])<=set(row)]
        w = [.495 if n in edge[i] else .01 for n in mesh.tri[tri]]
        chosen.append({"label":f"ocean-{label}-{i}", "q_m3_s":float(q[i]),
                       "release":{"mesh":{"id":"bay","triangle":tri,"w1":w[1],"w2":w[2]}}})
    return dict(clock=summary,stamp=stamp,launches=chosen)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    for field in ("source","changed","output"):
        ap.add_argument(field,type=Path)
    a=ap.parse_args()
    save(a.output,selected(a.source,a.changed))
