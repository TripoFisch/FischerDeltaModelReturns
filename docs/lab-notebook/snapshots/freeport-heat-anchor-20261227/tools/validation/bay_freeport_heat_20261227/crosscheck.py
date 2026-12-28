"""Freeport feed agreement, alternative temperature anchors and an issue-time warning."""
from datetime import datetime,timezone
import json
from pathlib import Path
import numpy as np

from station import HERE,LO,HI,UP,sha,THERM
import cycles as c
from thermometers import H,D,cases,config
from fdmr_adapters import cdec

FILE=HERE/"freeheat.npz"
METHODS=(*c.BASE,"median","residual")
SWITCH=("last","flagged")


def iso(t):
    return datetime.fromtimestamp(t,timezone.utc).isoformat()


def load():
    r=json.loads(FILE.with_suffix(".json").read_bytes())
    assert r["site"]==UP and r["unit"]=="degC" and r["database"]==json.loads(c.REPORT.read_bytes())["database"]
    for p in (FILE,c.REPORT,HERE/"station.py"):
        assert sha(p)==r["inputs"][p.name]
    with np.load(FILE,allow_pickle=False) as f:
        q=f["usgs"]
    assert len(q)==r["used"] and np.all(np.diff(q[:,0])>0)
    return c.read(),q


def changes(a):
    skip=(np.diff(a[:,0])<=H)&(abs(np.diff(a[:,1]))>3)
    return [[iso(a[i,0]),a[i,1],iso(a[i+1,0]),a[i+1,1]] for i in np.flatnonzero(skip)]


def agreement(a,b):
    t,i,j=np.intersect1d(a[:,0],b[:,0],return_indices=True)
    out={}
    for m in range(4,13):
        start=datetime(2026,m,1,tzinfo=timezone.utc).timestamp()
        end=datetime(2026,m+1,1,tzinfo=timezone.utc).timestamp() if m<12 else HI+1
        sel=(t>=start)&(t<end)
        d=a[i[sel],1]-b[j[sel],1]
        if not len(d):
            continue
        out[m]=dict(n=len(d),significant=len(d)>=24,
                  cdec=int(((a[:,0]>=start)&(a[:,0]<end)).sum()),
                  usgs=int(((b[:,0]>=start)&(b[:,0]<end)).sum()),
                  identical=int((d==0).sum()),beyond=int((abs(d)>3).sum()),
                  max=float(abs(d).max()),**c.habitat.score(d,0.))
    bad=np.flatnonzero(abs(a[i,1]-b[j,1])>3)
    blocks=[]
    if len(bad):
        for g in np.split(bad,np.flatnonzero((np.diff(bad)>1)|(np.diff(t[bad])>H))+1):
            blocks.append([iso(t[g[0]]),iso(t[g[-1]]),len(g),float(a[i[g],1].mean()),float(b[j[g],1].mean())])
    anchors={}
    for event,(issue,end) in cases().items():
        s=a[a[:,0]<=issue]
        last=s[-1,0]
        ix=b[b[:,0]==last,1]
        prior=s[(s[:,0]>last-25*H)&(s[:,0]<last),1]
        anchors[event]=[iso(last),s[-1,1],ix[0] if len(ix) else None,float(np.median(prior)) if len(prior) else None]
    return dict(months={str(k):v for k,v in out.items()},runs=blocks,
                cdec_steps=changes(a),usgs_steps=changes(b),anchors=anchors)


def window(a,t):
    lo,hi=np.searchsorted(a[:,0],[t-7*D,t],side="right")
    before=a[lo:hi,:2]
    if len(before)<126 or before[-1,0]<t-2*H or len(np.unique(np.ceil((before[:,0]-t)/H)))<126:
        return None
    return before


def errors(q,obs):
    return {k:c.habitat.score(z,obs) for k,z in q.items()}


def anchors(a,feed,t,end,alternate=None):
    prior=window(a,t)
    if prior is None:
        return []
    last=prior[-1,0]
    near=prior[:,0]>last-6*H
    if len(np.unique(np.ceil((prior[near,0]-last)/H)))<4:
        return []
    after=a[(a[:,0]>t)&(a[:,0]<=end)]
    if alternate is not None:
        _,i,j=np.intersect1d(after[:,0],alternate[:,0],return_indices=True)
        after=alternate[j]
    if not len(after):
        return []
    h=(prior[:,0]-t)/H
    v=(after[:,0]-t)/H
    wave=c.habitat.waves(h,[12.4206,24.])
    x=np.column_stack([np.ones(len(h)),h/168.,wave])
    w=np.linalg.lstsq(x,prior[:,1],rcond=None)[0][2:]
    predictions=c.temperatures(feed,a,t,after[:,0])
    delta=np.median(prior[near,1]-wave[near]@w)
    predictions.update(median=np.full(len(v),np.median(prior[near,1])),
                       residual=delta+c.habitat.waves(v,[12.4206,24.])@w)
    rows=[]
    for d in range(1,15):
        ix=(v>24*(d-1))&(v<=24*d)
        if len(np.unique(np.ceil(v[ix])))>=18:
            rows.append(dict(site=feed["site"],day=d,n=int(ix.sum()),
                      errors=errors({k:predictions[k][ix] for k in METHODS},after[ix,1])))
    return rows


def summarize(rows,keys):
    out=dict(n=len(rows),pairs=sum(z["n"] for z in rows))
    if rows:
        for k in keys:
            m=[r["errors"][k] for r in rows]
            out[k]=dict(mae=float(np.mean([x["mae"] for x in m])),
                        rms=float(np.mean([x["rms"]**2 for x in m])**.5),
                        bias=float(np.mean([x["bias"] for x in m])))
    return out


def panel(rows):
    return {k:summarize([r for r in rows if lo<=r["day"]<=hi],METHODS)
            for k,lo,hi in (("all",1,14),("day1",1,1),("week1",1,7),("week2",8,14))}


def alarm(a,t):
    before=window(a,t)
    if before is None:
        return None
    last,x=before[-1]
    selected=before[(before[:,0]>last-25*H)&(before[:,0]<last)]
    if len(np.unique(np.ceil((selected[:,0]-last)/H)))<18:
        return None
    median=float(np.median(selected[:,1]))
    lo,hi=np.searchsorted(a[:,0],[t,t+D],side="right")
    later=a[lo:hi]
    if len(np.unique(np.ceil((later[:,0]-t)/H)))<18:
        return None
    flagged=bool(abs(median-x)>3)
    m=errors(dict(last=x,flagged=median if flagged else x),later[:,1])
    return dict(issue=t,n=int(hi-lo),flag=flagged,time=int(last),anchor=x,median=median,
                errors=m,harm=m["flagged"]["mae"]>m["last"]["mae"])


def evaluate():
    data,b=load()
    f=data["FPT"]
    r=agreement(f[(f[:,0]>=LO)&(f[:,0]<=HI)],b)
    fixed=[]
    alt=[]
    normal=[]
    warnings=[]
    start=int(datetime(2026,5,15,tzinfo=timezone.utc).timestamp())
    clock=sorted(set(range(start,HI-D+1,6*H)).union(t for t,end in cases().values()))
    groups={}
    for area,feeds in config().items():
        for feed in feeds:
            k=feed["site"]
            groups[k]=area
            for event,(t,end) in cases().items():
                fixed.extend(dict(event=event,**q) for q in anchors(data[k],feed,t,end))
                if k=="FPT":
                    alt.extend(dict(event=event,**q) for q in anchors(data[k],feed,t,end,b))
            for t in clock:
                a=alarm(data[k],t)
                if a:
                    a.update(site=k)
                    if a["flag"]:
                        v=b[b[:,0]==a["time"],1] if k=="FPT" else []
                        a.update(usgs=float(v[0]) if len(v) else None)
                        warnings.append(a)
                    normal.append(a)
    matrix={k:panel([r for r in fixed if r["site"]==k]) for k in groups}
    for label in ("rivers","interior","other_inflows","all"):
        matrix[label]=panel([r for r in fixed if label=="all" or groups[r["site"]]==label or
                             (label=="other_inflows" and groups[r["site"]]=="rivers" and r["site"]!="FPT")])
    matrix["alternate"]=panel(alt)
    def warning_stats(rows):
        flagged=[r for r in rows if r["flag"]]
        nonoverlap=[]
        for t in sorted({r["issue"] for r in flagged}):
            if not nonoverlap or (t-nonoverlap[-1]>=D):
                nonoverlap.append(t)
        return dict(all=summarize(rows,SWITCH),alerts=summarize(flagged,SWITCH),
                    distinct_days=len(nonoverlap),harm=sum(r["harm"] for r in flagged))
    files=[FILE,FILE.with_suffix(".json"),c.REPORT,Path(__file__),Path(c.__file__),Path(cdec.__file__)]
    return dict(agreement=r,daily=matrix,fixed=fixed,alternate=alt,warnings=warnings,
                warning_sites={k:warning_stats([a for a in normal if a["site"]==k]) for k in groups},
                warning_summary=warning_stats(normal),attempts_per_site=len(clock),
                hashes={p.name:sha(p) for p in files})
