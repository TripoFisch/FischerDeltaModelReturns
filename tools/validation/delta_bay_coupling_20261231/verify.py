"""Re-read the private publication with the canonical Rust reader.

Compare it to the original immutable tree at every file and every timestep.
No readings from after issue, guesses for unsupported depths or hidden scores.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import fdmr_py
import numpy as np

from audit import (Edition, aggregate, day, outward, read, require, save, seam, sha, shared_inputs, stat,
                   subset, utc, windows)
from controls import edges, tidal_response, wall_leak


def endpoints(path, d):
    """Rust validates the complete file, including the final element of the final column."""
    ident, dims, nodes, levels, count, start, stride, columns = fdmr_py.read_field_file(str(path))
    require((ident, dims, nodes, levels, count, start, stride) ==
            (d.reach, d.dims, d.elements, d.layers, d.steps, d.start, d.stride), "Rust header mismatch")
    raw = path.read_bytes()
    for col, (name, unit, vector) in zip(d.columns, columns, strict=True):
        values = np.array(vector, dtype="<f4")
        expected = col.decode(d.raw(raw, col)).ravel()
        require((name, unit) == (col.name, col.unit) and np.array_equal(values, expected, equal_nan=True),
                "Rust layout or end-of-file mismatch")


def compare_files(source, output, times):
    def files(d):
        return {p.relative_to(d) for p in d.rglob("*") if p.is_file()}

    entries = files(source)
    require(entries == files(output), "different public inventory")
    changes = {}
    snapshots = {}
    old = new = protected = 0
    for rel in sorted(entries):
        a, b = (source/rel).read_bytes(), (output/rel).read_bytes()
        if a == b:
            continue
        name = rel.as_posix()
        if name == "versions/ours/index.json":
            ref, alt = read(source/rel), read(output/rel)
            for r in alt["reaches"]:
                if r["id"] in ("bay", "coast"):
                    snapshots[r["id"]] = r.pop("exchange_increment")
            require(ref == alt, "unrelated metadata changed")
            continue
        require(rel.parts[:3] in (("versions","ours","bay"), ("versions","ours","coast")) and
                rel.suffix == ".fdf", "non-target artifact changed")
        x, y = day(a), day(b)
        require(not (set(x.times).isdisjoint(times)) and x.times == y.times, "wrong issue day or time shift")
        require(x.reach == y.reach and x.reach.split(":")[1:] in ([], ["views"]), "unintended file family")
        ix = np.where(~np.isin(x.times, times))[0]
        for ca, cb in zip(x.columns, y.columns, strict=True):
            require((ca.name,ca.unit)==(cb.name,cb.unit), "different physical quantity")
            if ca.name in ("u","v"):
                require(not cb.quantized, "quantization")
                before = ca.decode(x.raw(a,ca)[ix])
                after = cb.decode(y.raw(b,cb)[ix])
                protected += before.size
                require(before.tobytes() == after.tobytes(), "history or exterior changed")
            else:
                require(x.raw(a,ca).tobytes() == y.raw(b,cb).tobytes() and
                        (ca.quantized,ca.scale,ca.offset) == (cb.quantized,cb.scale,cb.offset),
                        "changed level, quality or extra code")
        endpoints(output/rel, y)
        old += len(a)
        new += len(b)
        changes[name] = {"before":sha(a), "after":sha(b)}
    return {"files":len(entries), "changed_fdf":len(changes), "manifest":changes,
            "old_bytes":old, "new_bytes":new, "exterior_samples_identical":protected,
            "method":snapshots}


def scalar_effect(ed, key, side, t, delta):
    """Incremental scalar transport assuming local midpoint values with no feedback.

    Ignore advection of gradients, no conversion to mass or power. A frozen
    concentration cannot be assumed to fit the changed velocity.
    """
    m = ed.mesh[key]
    a, b = np.array(m.edges[side]).T
    q = edges(m, side, delta)
    tq, v = ed.series(key, {"salinity":"psu", "temperature":"degC"}, "quality")
    tt, _, z = subset(t, tq)
    require(np.array_equal(tt, t), "incomplete scalar support")
    results = {}
    for j, unit in enumerate(("psu_m3_per_s","degC_m3_per_s")):
        concentration = v[z,j,0].astype(float)
        value = (concentration[:, a] + concentration[:, b])/2
        results[unit] = stat((q * value).sum(axis=1))
    return results


def view_check(ed, alt, k, t, increment):
    fields = {"u":"m/s","v":"m/s"}
    tx, vx = ed.series(k, fields, "views")
    ty, vy = alt.series(k, fields, "views")
    require(np.array_equal(tx,ty), "view clocks")
    tv, rows, keep = subset(tx,t)
    diff = vy[rows].astype(float)-vx[rows]
    residual = diff-increment[keep, :, None]
    precision = np.spacing(abs(vy[rows])) + np.spacing(abs(vx[rows])) + 3e-7
    require((abs(residual) <= precision).all(), "inconsistent view or changed shear")
    return {"n_hours":len(tv),"end":utc(tv[-1]), "vertical_increment_residual":stat(residual),
            "shear_change":stat(np.diff(diff,axis=2))}


def inspect(source, output):
    ed, original, times, tn, ref, ours, h, k, b, c = shared_inputs(source)
    candidate = Edition(output / "versions/ours")
    use = windows(h, max(times.values()))["forecast"]
    t, ref, ours, b, c = h[use], ref[k[use]], ours[k[use]], b[use], c[use]
    require(len(t)==336 and (np.diff(t)==3600).all(), "projection incomplete")
    results = {"files":compare_files(source,output,t), "start":utc(t[0]), "end":utc(t[-1])}
    added = {}
    for key, base in (("bay",b),("coast",c)):
        y, values = candidate.water(key)
        common, _, v = subset(t,y)
        require(np.array_equal(common,t) and np.array_equal(values[v,2],base[:,2]), "levels or time")
        inc = values[v,:2].astype(float)-base[:,:2]
        mesh = ed.mesh[key]
        delta = base.astype(float)
        delta[:,:2] = inc
        added[key] = delta
        results[key] = dict(flow=tidal_response(mesh,base,inc), walls=wall_leak(mesh,delta),
                            views=view_check(original,candidate,key,t,inc))
        require(not results[key]["flow"]["dry_changes"] and not results[key]["flow"]["new_critical"],
                "dry node or supercritical crossing")
    bay, coast = ed.mesh["bay"],ed.mesh["coast"]
    order, group = seam(bay,coast,ed.reaches["coast"]["join_correction"]["segment_m"])
    dt = added["bay"]
    dc = added["coast"]
    expected = ours-ref
    for mode in ("midpoint","linear_depth"):
        def q(mesh, key, water):
            return outward(mesh,mesh.edges[key],water,mode=="linear_depth")

        def inflow(water):
            return -aggregate(q(bay,"delta",water),ed.seg,len(ed.ids))

        f0, df = inflow(b), inflow(dt)
        after = f0 + df
        sent = q(bay,"coast",dt)[:,order]
        received = -q(coast,"bay",dc)
        out = q(coast,"open",dc).sum(axis=1)
        seamdiff = sent-received
        summary = {
            "base_vs_ref":stat(f0-ref), "base_vs_ours":stat(f0-ours), "updated_vs_ours":stat(after-ours),
            "updated_vs_ref":stat(after-ref), "base_total_vs_ours":stat((f0-ours).sum(1)),
            "updated_total_vs_ours":stat((after-ours).sum(1)), "inlet_error":stat(df-expected),
            "bay_outlet":stat(sent.sum(1)-expected.sum(1)), "seam_edge":stat(seamdiff),
            "seam_section":stat(aggregate(seamdiff,group,int(group.max())+1)),
            "coast_outlet":stat(out-sent.sum(1)), "end_to_end":stat(out-expected.sum(1))}
        results[mode] = summary
        if mode=="midpoint":
            def rms(x):
                return np.sqrt(np.mean(x*x,axis=0))

            before, now, miss = rms(f0-ours),rms(after-ours),rms(df-expected)
            summary["channels"] = {str(s):dict(before=float(before[i]),after=float(now[i]),
                                               rounding=float(miss[i])) for i,s in enumerate(ed.ids)}
            summary["improved"] = int((before > now).sum())
            summary["worse"] = int((before < now).sum())
            require((now <= before + miss + 1e-8).all(), "materially worse mouth error")
    results["scalar_effect"] = {f"{k}_{edge}":scalar_effect(ed,k,edge,t,added[k])
                                for k, edge in [("bay","delta"),("bay","coast"),("coast","bay"),("coast","open")]}
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for k in ("source","output","report"):
        p.add_argument(k,type=Path)
    args = p.parse_args()
    save(args.report,inspect(args.source,args.output))
