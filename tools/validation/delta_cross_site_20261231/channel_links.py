"""Map archived channel identifiers in both fields. Never move targets to improve a score."""
from __future__ import annotations

from collections import defaultdict
import heapq

import numpy as np

from fdmr_runner import delta
from network_stations import CATALOG, GROUPS, REGION, SITES, require

# Five check points are identified by DSM2 output names instead of channel
# numbers in the region TOML. Retain the audited archived sites, in feet.
CHECKS={"PCT":(438,9532),"CSE":(436,3967),"EMM":(495,4177),"ANH":(51,11789),"JER":(83,3790)}


def locations():
    cfg=delta.load(REGION)
    rows=cfg["assimilation"]["stations"]+cfg["assimilation"]["held_out"]+cfg["ec_checks"]
    info={}
    for r in rows:
        key=r["site"]
        if key in CHECKS:
            code,distance=CHECKS[key]
        else:
            code,distance=r["channel"],r["distance"]
        require(r["source"]=="cdec" and r["duration"]=="E" and
                r["parameter"]=="specific_conductance" and key in CATALOG and key not in info,
                "changed station record")
        info[key]=dict(name=r["name"],channel=code,distance_m=distance*.3048,cohort=GROUPS[key])
    require(sorted(info)==SITES,"incomplete station list")
    return info


def plane(line,point):
    scale=(np.cos(np.radians(point[1])),1.)
    return 6371000.*np.radians(np.asarray(line,float)-point)*scale


def geometry(reach,code,assigned,point):
    """Assess cross-channel location and the specified along-channel fraction separately."""
    g=reach.geometry
    index,=[i for i,x in enumerate(g["elements"]) if x["id"]==code]
    elem=g["elements"][index]
    length=elem["end_m"]-elem["start_m"]
    require(length>0. and -.1<=assigned<=length+.1,"outside assigned channel")
    row=dict(index=index,up=elem["up"],down=elem["down"],length_m=length)
    if point is None:
        return row
    z=plane(g["lines"][index],point)
    a,b=z[:-1],np.diff(z,axis=0)
    norm=(b*b).sum(axis=1)
    f=np.divide(-(a*b).sum(axis=1),norm,out=np.zeros_like(norm),where=norm>0.)
    partial=np.clip(f,0.,1.)
    line=np.linalg.norm(a+b*partial[:,None],axis=1)
    distance=np.r_[0.,np.cumsum(np.sqrt(norm))]
    require(distance[-1]>0.,"empty path")
    at=assigned/length*distance[-1]
    expected=np.array([np.interp(at,distance,r) for r in z.T])
    nearest=int(np.argmin(line))
    projected=length*(distance[nearest]+np.sqrt(norm[nearest])*partial[nearest])/distance[-1]
    row.update(offset_m=float(line[nearest]),assignment_m=float(np.linalg.norm(expected)),
               projected_m=float(projected))
    return row


def reconcile(ours,reference,points):
    catalog=locations()
    for key,row in catalog.items():
        xy=points.get(key)
        row["point"]=xy
        for tag,reach in (("model",ours),("reference",reference)):
            row[tag]=geometry(reach,row["channel"],row["distance_m"],xy)
        a,b=row["model"],row["reference"]
        require((a["up"],a["down"])==(b["up"],b["down"]) and
                abs(a["length_m"]-b["length_m"])<.2,"incompatible channels")
        row["eligible"]=xy is not None and max(a["offset_m"],b["offset_m"])<=500.
        row["point_check"]=xy is not None and max(a["assignment_m"],b["assignment_m"])<=500.
    return catalog


def network(geo,flow):
    """One time-mean positive throughput in each direction over the full 25 h."""
    edges=defaultdict(list)
    speeds={}
    require(all(x.shape==(100,len(geo["elements"])) for x in flow.values()),"flow support")
    a=flow["area"]
    for sign in (1,-1):
        q=np.minimum(sign*flow["flow_up"],sign*flow["flow_down"])
        speed=np.divide(np.maximum(0.,q),a,out=np.zeros_like(a),where=(a>0.)&np.isfinite(a)&np.isfinite(q))
        for j,(element,v) in enumerate(zip(geo["elements"],speed.mean(axis=0),strict=True)):
            if v<=0.:
                continue
            u,w=element["up"],element["down"]
            if sign<0:
                u,w=w,u
            edges[u].append((w,float((element["end_m"]-element["start_m"])/v),j))
            speeds[j,sign]=float(v)
    return edges,speeds


def closest(source,target,edges,speeds,limit=90000.):
    """Shortest directed travel between the original two points, without extra shortcuts."""
    a,b=source["model"],target["model"]
    ia,ib=a["index"],b["index"]
    if ia==ib:
        return None
    x,y=source["distance_m"],target["distance_m"]
    queue=[]
    for node,sign,d in ((a["down"],1,a["length_m"]-x),(a["up"],-1,x)):
        if (ia,sign) in speeds:
            heapq.heappush(queue,(max(0.,d)/speeds[ia,sign],node))
    ends={}
    for node,sign,d in ((b["up"],1,y),(b["down"],-1,b["length_m"]-y)):
        if (ib,sign) in speeds:
            ends[node]=max(0.,d)/speeds[ib,sign]
    seen=set()
    best=float("inf")
    while queue:
        t,node=heapq.heappop(queue)
        if node in seen or t>limit or t>=best:
            continue
        seen.add(node)
        if node in ends:
            best=min(best,t+ends[node])
        for next_node,cost,j in edges.get(node,()):
            if j not in (ia,ib) and next_node not in seen:
                heapq.heappush(queue,(t+cost,next_node))
    return best if best<=limit else None


def choose(target,records,allowed,water):
    target_info=records[target]
    candidates=[]
    for key in sorted(allowed):
        source=records[key]
        if source["channel"]==target_info["channel"]:
            continue
        travel=closest(source,target_info,*water)
        distance=float(np.linalg.norm(plane(source["point"],target_info["point"])))
        candidates.append((key,travel,distance))
    feasible=[(t,k,d) for k,t,d in candidates if t is not None]
    if not feasible:
        return None
    t,key,d=min(feasible)
    distance,nearest=min((d,k) for k,t,d in candidates)
    return dict(directed=key,seconds=t,straight_m=d,geographic=nearest,nearest_m=distance)
