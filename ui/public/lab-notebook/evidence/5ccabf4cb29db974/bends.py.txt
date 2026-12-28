"""Map-induced loss represented by one uniform reference-radius drag per reach."""
from pathlib import Path
import json
import hashlib
import math
import numpy as np
from fdmr_plugins.tidal_network import _area_perim

HERE=Path(__file__).resolve().parent
LINES=HERE/"lines.json"
MODES=("miner5","miner10","slough5","slough10")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def planar(line):
    x=np.asarray(line,float)
    phi=math.radians(x[0,1])
    e2=.00669437999014
    w=math.sqrt(1-e2*math.sin(phi)**2)
    scale=np.deg2rad([6378137*math.cos(phi)/w,6378137*(1-e2)/w**3])
    return (x-x[0])*scale


def total_loss(x,spacing):
    if len(x)<2 or spacing<=0:
        return None
    along=np.r_[0,np.linalg.norm(np.diff(x,axis=0),axis=1).cumsum()]
    count=max(1,round(along[-1]/spacing))
    pts=np.column_stack([np.interp(np.linspace(0,along[-1],count+1),along,col)for col in x.T])
    chords=np.diff(pts,axis=0)
    norm=np.linalg.norm(chords,axis=1)
    if np.any(norm<1e-6):
        return None
    unit=chords/norm[:,None]
    # sin²(theta/2) from consecutive unit tangents.
    s=(1-np.clip((unit[1:]*unit[:-1]).sum(axis=1),-1,1))/2
    return dict(path=float(along[-1]),segments=count,loss=float((2.2*s+1.4*s*s).sum()))


def measured(row,widths):
    path=planar(row["line"])
    if not row["width"] or len(path)<2:
        return None
    return total_loss(path,widths*row["width"])


def adjust(net,run,mode):
    assert mode in MODES
    archive=json.loads(LINES.read_bytes())
    assert archive["extract"]==sha(HERE/"lines.py")
    data=archive["channels"]
    spacing=5 if mode.endswith("5") else 10
    receipt={}
    original=list(net.channels)
    start=np.array(run.initial[0],float).copy()
    touched=[]
    for ch in range(375,391):
        ref=data.get(str(ch))
        j=net.channel_ids.index(ch)
        u,d,length,n,secs=net.channels[j]
        details=receipt[str(ch)]=dict(length=float(length),n=float(n),enabled=False)
        if ref is None or (net.node_ids[u],net.node_ids[d])!=(ref["up"],ref["down"]):
            details["skipped"]="missing or unmatched nodes"
            continue
        shape=measured(ref,spacing)
        if shape is None:
            details["skipped"]="missing width or chord"
            continue
        details.update(shape,width=ref["width"])
        if abs(ref["length"]/length-1)>.01 or abs(shape["path"]/length-1)>.20:
            details["skipped"]="length disagreement"
            continue
        ends=[_area_perim(sec,z) for sec,z in ((secs[0],start[u]),(secs[-1],start[d]))]
        assert min(min(a,p) for a,p in ends)>0
        radius=float(np.mean([a/p for a,p in ends]))
        revised=math.sqrt(n**2+shape["loss"]*radius**(4/3)/(2*9.80665*length))
        details.update(radius=radius,computed=revised)
        if (mode.startswith("slough") or ch>=388) and revised>n:
            net.channels[j]=(u,d,length,revised,secs)
            touched.append(j)
            details["enabled"]=True
    assert touched,receipt
    for j,(a,b) in enumerate(zip(net.channels,original,strict=True)):
        if j in touched:
            assert a[:3]==b[:3] and a[4] is b[4] and a[3]>b[3]
        else:
            assert a is b
    assert np.array_equal(start,run.initial[0],equal_nan=True)
    return receipt
