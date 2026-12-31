"""Preregistered boundary controls for a private simple-water comparison."""
import argparse
import time
from pathlib import Path

import numpy as np

from audit import aggregate, day, outward, require, save, seam, shared_inputs, stat
from fdmr_plugins.fvcom.correct import match_crossings
from fdmr_plugins.fvcom.mesh import boundary_edges


def project(mesh, donor, ocean, seg, t, base, change):
    n = change.shape[1]
    require(len(set(seg)) == n, "unsupported source")
    empty = np.zeros(len(mesh.x))
    data = {int(tt):dict(level=v[2],u=empty,v=empty) for tt,v in zip(t,base,strict=True)}
    result = match_crossings(mesh, mesh.edges[donor], mesh.edges[ocean], np.zeros((n,2)), data,
                             t, t, change, seg=np.asarray(seg))
    return np.stack([[result["data"][tt]["u"],result["data"][tt]["v"]] for tt in t])


def edges(mesh, side, proposed):
    return outward(mesh, mesh.edges[side], proposed)


def isolate(base, uv):
    v = base.copy()
    v[:,:2] = uv
    return v


def wall_leak(mesh, delta):
    tracked = {tuple(sorted(pair)) for e in mesh.edges.values() for pair in e}
    walls = [list(e) for e in boundary_edges(mesh.tri) if tuple(e) not in tracked]
    transfer = outward(mesh,walls,delta)
    return {"per_face":stat(transfer), "net":stat(transfer.sum(axis=1)), "edges":len(walls)}


def tidal_response(mesh, base, uv):
    """Check the pressure perturbation against the local gravity-wave speed."""
    h = base[:,2] + mesh.depth
    wet = h > 0
    dv = np.hypot(uv[:,0],uv[:,1])
    v0 = np.hypot(base[:,0],base[:,1])
    v1 = np.hypot(base[:,0]+uv[:,0],base[:,1]+uv[:,1])
    gravity = np.sqrt(9.81*np.maximum(h,0))
    return {"delta_speed":stat(dv), "max_froude_change": float((dv[wet]/gravity[wet]).max()),
            "new_critical":int(((v0<gravity) & (v1>=gravity) & wet).sum()),
            "dry_changes":int((dv[~wet]>0).sum())}


def quantize(ed, k, t, uv):
    """An overflow is an ineligible encoding. Clipping is never an output."""
    report = {}
    fdf = {}
    for suffix in ("",".views"):
        invalid = []
        peak = 0.
        decoded = np.empty_like(uv)
        unchanged = wrong = count = 0
        clock = "views" if suffix else "time"
        for date in ed.reaches[k][clock]["days"]:
            f = ed.root/k/(date+suffix+".fdf")
            raw = f.read_bytes()
            d = day(raw)
            _, rows, take = np.intersect1d(list(d.times), t, return_indices=True)
            if not len(rows):
                continue
            for j in range(2):
                col = d.column("uv"[j])
                original = d.raw(raw,col)[rows]
                base = col.decode(original)
                want = base.astype(float) + uv[take,j,None,:]
                try:
                    code = col.encode(want)
                except ValueError:
                    invalid.append(f.name+"."+col.name)
                    continue
                read = col.decode(code)
                peak = max(peak,float(abs(want-read).max()))
                unchanged += int(((code==original)&(want!=base)).sum())
                wrong += int(((code!=original)&(want==base)).sum())
                count += code.size
                if not suffix:
                    decoded[take,j] = read[:,0]-base[:,0]
        report[k+suffix] = dict(invalid=invalid,maximum_error=peak,expected_unchanged_changed=wrong,
                                missed_small_increments=unchanged,eligible_components=count)
        if not invalid and not suffix:
            fdf[k] = decoded
    return report, fdf


def diagnose(root, scratch):
    ed,s,clocks,tn,q0,q1,tt,h,b,c = shared_inputs(root)
    mask = (tt>max(clocks.values())) & (tt<=max(clocks.values())+14*86400)
    h,t,b,c = h[mask],tt[mask],b[mask],c[mask]
    q0,q1 = q0[h],q1[h]
    require(len(t)==336 and np.all(np.diff(t)==3600), "hourly support")
    bay, coast = ed.grid,ed.mesh["coast"]
    plan = ed.reaches["coast"]["join_correction"]
    order, group = seam(bay,coast,plan["segment_m"])
    edges_seg = np.arange(len(order))
    report = {"controls": {}, "coast": {}, "encoding": {}}
    wanted = q1-q0
    baseline = -aggregate(edges(bay,"delta",b),ed.seg,len(ed.ids))
    def inlet(v):
        return -aggregate(edges(bay,"delta",v),ed.seg,len(ed.ids))
    def mouth(v):
        return aggregate(outward(bay,bay.edges["delta"],v,True),ed.seg,len(ed.ids))
    def score(delta):
        return {"increment_error":stat(inlet(delta)-wanted),
                "actual_vs_ours":stat(baseline+inlet(delta)-q1),
                "actual_net_vs_ours":stat((baseline+inlet(delta)-q1).sum(1)),
                "p1_increment_error":stat(-mouth(delta)-wanted),
                "p1_net_increment_error":stat((-mouth(delta)-wanted).sum(1))}
    report["controls"]["inherit"]=score(isolate(b,np.zeros_like(b[:,:2])))
    # Erasing baseline error does not preserve the edition identity.
    report["absolute_failure"]={"nonzero_control":stat(baseline-q0),
                                "seam_each_edge":stat(edges(bay,"coast",b)[:,order]+edges(coast,"bay",c))}
    for label,seg,rhs in [("total_only",np.zeros(len(ed.seg),int),wanted.sum(1,keepdims=True)),
                          ("cut",ed.seg,wanted)]:
        start = time.perf_counter()
        uv = project(bay,"delta","coast",seg,t,b,rhs)
        duration = time.perf_counter()-start
        delta = isolate(b,uv)
        result = score(delta)
        result["perturbation"] = tidal_response(bay,b,uv)
        port = edges(bay,"coast",delta)[:,order]
        result["net_budget"] = stat(port.sum(1)-wanted.sum(1))
        result["wall"] = wall_leak(bay,delta)
        report["controls"][label]=result
        print(label,round(duration,2),result["actual_vs_ours"]["rms"],result["p1_increment_error"]["rms"],flush=True)
    enc,decoded = quantize(ed,"bay",t,uv)
    report["encoding"].update(enc)
    if "bay" in decoded:
        report["quantized"]=score(isolate(b,decoded["bay"]))
    outputs={"bay":uv,"times":t,"change":wanted,"port":port}
    for label,seg in [("section",group),("exact_increment",edges_seg)]:
        start = time.perf_counter()
        rhs = aggregate(port,seg,int(seg.max())+1)
        du = project(coast,"bay","open",seg,t,c,rhs)
        duration = time.perf_counter()-start
        delta = isolate(c,du)
        accepted = -edges(coast,"bay",delta)
        released = edges(coast,"open",delta)
        exact = -outward(coast,coast.edges["bay"],delta,True)
        sent = outward(bay,bay.edges["coast"],isolate(b,uv),True)[:,order]
        result = {"edge":stat(accepted-port), "section":stat(aggregate(accepted-port,group,int(group.max())+1)),
                  "ocean":stat(released.sum(1)-wanted.sum(1)),
                  "p1_edge":stat(exact-sent),
                  "p1_ocean":stat(outward(coast,coast.edges["open"],delta,True).sum(1)-wanted.sum(1)),
                  "perturbation":tidal_response(coast,c,du),"wall":wall_leak(coast,delta)}
        report["coast"][label]=result
        outputs[label]=du
        enc,decoded = quantize(ed,"coast",t,du)
        report["encoding"][label]=enc
        if "coast" in decoded:
            result["quantized_ocean"] = stat(edges(coast,"open",isolate(c,decoded["coast"])).sum(1)-wanted.sum(1))
        print(label,round(duration,2),result["edge"]["rms"],result["ocean"]["rms"],flush=True)
    np.savez(scratch,**outputs)
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for field in ("cycle","scratch","output"):
        ap.add_argument(field,type=Path)
    args=ap.parse_args()
    save(args.output,diagnose(args.cycle,args.scratch))
