"""Independent support audit for one archived Sturgeon issue and its reference."""
import argparse
from collections import defaultdict
from datetime import datetime
import hashlib
import json
from pathlib import Path

import fdmr_py
import numpy as np

from fdmr_runner.native import Cycle

ISSUE = "2026-12-31T01:15Z"
BEGIN = int(datetime.fromisoformat(ISSUE.replace("Z","+00:00")).timestamp())
END = BEGIN + 14*86400
GROUPS = ("flow","quality","layers","views","wind","nodes","links")


def need(truth, message):
    if not truth:
        raise ValueError(message)


def save(path, data):
    with path.open("x",encoding="utf8") as f:
        json.dump(data, f, sort_keys=True, indent=2, allow_nan=False)
        f.write("\n")


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def future(reach, family):
    """Use only knots strictly after the issue on the regional clock."""
    for (group, _), day in sorted(reach.days.items()):
        if group != family:
            continue
        times = np.asarray(day.layout.times)
        mask = (BEGIN < times) & (times <= END)
        if mask.any():
            yield day, mask


def decode(day, mask, fields=None, *, verify=False):
    blob = day.path.read_bytes()
    layout = day.layout
    fields = fields or [c.name for c in layout.columns]
    values = {}
    for name in fields:
        col = layout.column(name)
        values[name] = col.decode(layout.raw(blob,col)[mask])
    if verify:
        k,d,n,l,steps,t,step,raw = fdmr_py.read_field_file(str(day.path))
        need((k,d,n,l,steps,t,step)==(layout.reach,layout.dims,layout.elements,
             layout.layers,layout.steps,layout.start,layout.stride), "different field clocks")
        need([(x,u) for x,u,_ in raw]==[(c.name,c.unit) for c in layout.columns], "different labels")
        for name,_,v in raw:
            if name in values:
                check = np.asarray(v,dtype=np.float32).reshape(steps,l,n)[mask]
                np.testing.assert_array_equal(check,values[name])
    return values


def structure(c):
    need(c.index["now"]==ISSUE,"unexpected native issue")
    links = {}
    graph = defaultdict(set)
    for h in c.index["handoffs"]:
        a,b = h["from"],h["to"]
        need(a in c.reaches and b in c.reaches, "undeclared reach")
        need((a,b) not in links,"duplicated handoff")
        links[a,b] = h
        graph[a].add(b)
        if h.get("meshes"):
            graph[b].add(a)

    def downstream(k):
        reachable, waiting = set(), [k]
        while waiting:
            u = waiting.pop()
            if u not in reachable:
                reachable.add(u)
                waiting.extend(graph[u])
        return reachable
    paths = {k:sorted(downstream(k)) for k in c.reaches}
    rivers = [k for k,v in c.reaches.items() if v.entry["kind"]=="river-routing"]
    bay = links["delta","bay"]
    return dict(routes=paths, mouths=[k for k in paths if not graph[k]],
                handoffs=len(links), reaches=len(paths), rivers=len(rivers),
                rivers_reaching_coast=sum("coast" in paths[r] for r in rivers),
                supported_cuts=len(bay.get("cuts",[])),unsupported_cuts=len(bay.get("unsupported",[])),
                intake_count=len(links["delta","canals"]["outlets"]),
                mesh_pairs=links["bay","coast"]["shared"])


def clock(days):
    first = days[0][0].layout
    t = np.concatenate([np.asarray(d.layout.times)[s] for d,s in days])
    need((np.diff(t)>0).all(), "unordered sample times")
    offset = (first.start-BEGIN)%first.stride or first.stride
    expect = np.arange(BEGIN+offset, END+1,first.stride)
    need(np.isin(t,expect).all(), "wrong time support")
    missing = np.setdiff1d(expect,t)
    return dict(step_s=first.stride,first_s=int(t[0]-BEGIN),last_s=int(t[-1]-BEGIN),
                samples=len(t),expected=len(expect),absent=len(missing),
                internal_gaps=int(((missing>t[0])&(missing<t[-1])).sum()),
                nodes=first.elements,layers=first.layers)


def consistency(reach, values):
    q,a,v = [values[key].astype(float) for key in ("flow","area","velocity")]
    ok = np.isfinite(q+a+v) & (a>0.)
    residual = q[ok]-a[ok]*v[ok]
    return dict(usable=int(ok.sum()),excluded=int(ok.size-ok.sum()),
                max_m3_s=float(np.max(abs(residual),initial=0.)),sq_m6_s2=float(residual@residual),
                q2_m6_s2=float(q[ok]@q[ok]))


def audit(reach, family):
    days = list(future(reach, family))
    if not days:
        return None
    stats = clock(days)
    units, counts, errors, tails = {}, {}, [], {}
    for j,(day,mask) in enumerate(days):
        a = day.layout
        need((a.elements,a.layers,a.stride)==(stats["nodes"],stats["layers"],stats["step_s"]),
             "support changed")
        values = decode(day,mask,verify=j in (0,len(days)-1))
        if family=="flow" and reach.entry["kind"]=="river-routing":
            errors.append(consistency(reach,values))
        if reach.mesh and family=="flow":
            d = values["level"][:,0]+reach.mesh.depth_m
            stats["nonpositive_depth"] = stats.get("nonpositive_depth",0)+int((d<=0.).sum())
        for col in a.columns:
            k = col.name
            v = values[k]
            need(units.setdefault(k,col.unit)==col.unit,"different units")
            need(not np.isinf(v).any(),"infinite field")
            counts.setdefault(k,np.zeros(v.shape[1:],dtype=int))[:] += np.isfinite(v).sum(axis=0)
            if reach.mesh and family in ("wind", "views","layers"):
                tails.setdefault(k,[]).append(v.copy())
    fields = {}
    for k,b in counts.items():
        fields[k] = dict(unit=units[k],slots=b.size,valid=int(b.sum()),
                         empty=int((b==0).sum()),complete=int((b==stats["samples"]).sum()))
        if k in tails:
            arr = np.concatenate(tails[k])
            # Equality after quantisation within 0.001 of the field's native unit.
            same = (np.abs(arr-arr[-1])<=.001) | (np.isnan(arr)&np.isnan(arr[-1]))
            different = np.flatnonzero(~same.all(axis=(1,2)))
            fields[k]["same_as_last"] = len(arr)-1-int(different[-1]) if len(different) else len(arr)
    stats["fields"] = fields
    if errors:
        use = sum(e["usable"] for e in errors)
        q2 = sum(e["q2_m6_s2"] for e in errors)
        sq = sum(e["sq_m6_s2"] for e in errors)
        stats["discharge_check"] = dict(samples=use, excluded=sum(e["excluded"] for e in errors),
                rms_m3_s=float(np.sqrt(sq/use)) if use else None,
                relative_rms=float(np.sqrt(sq/q2)) if q2 else None,
                max_m3_s=max(e["max_m3_s"] for e in errors))
    return stats


def inspect(c):
    graph = structure(c)
    reaches = {}
    for name,r in c.reaches.items():
        families = {k:a for k in GROUPS if (a:=audit(r,k)) is not None}
        need("flow" in families,"no issued flow")
        reaches[name] = dict(kind=r.entry["kind"],source=r.entry.get("flow_source")
                 or r.entry.get("maths",{}).get("flow",{}).get("name"),
                 extension_from=r.entry.get("extension_from"), own_now=r.entry.get("now",ISSUE),
                 geometry=r.geometry_sha256, families=families)
    return dict(version=c.index["version"], published=c.index["created"], routes=graph,reaches=reaches)


def compare(reference, candidate):
    report = {}
    for k,r in reference.reaches.items():
        alt = candidate.reaches[k]
        base_keys = {key for key,day in r.days.items() if day.layout.times[-1]>BEGIN and day.layout.start<=END}
        alt_keys = {key for key,day in alt.days.items() if day.layout.times[-1]>BEGIN and day.layout.start<=END}
        counts = {}
        for family,date in sorted(base_keys|alt_keys):
            n = counts.setdefault(family,dict(days=0,equal=0))
            n["days"]+=1
            if (family,date) in base_keys&alt_keys:
                a,b=r.days[family,date].path,alt.days[family,date].path
                n["equal"]+=int(digest(a.read_bytes())==digest(b.read_bytes()))
        report[k] = dict(geometry_equal=r.geometry_sha256==alt.geometry_sha256, counts=counts)
    return report


def main(cycle, destination):
    old, ours = Cycle(cycle), Cycle(cycle/"versions/ours")
    reports = [inspect(c) for c in (old,ours)]
    result = dict(anchor=BEGIN,end=END,models=reports,matching_files=compare(old,ours))
    save(destination,result)
    for info in reports:
        print(info["version"],info["routes"]["rivers_reaching_coast"])
        for k,r in info["reaches"].items():
            f = r["families"]
            print(k,[(g,v["samples"],v["absent"]) for g,v in f.items()],
                  f["flow"].get("discharge_check",{}).get("relative_rms"))


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cycle",type=Path)
    p.add_argument("new_report",type=Path)
    options = p.parse_args()
    main(options.cycle,options.new_report)
