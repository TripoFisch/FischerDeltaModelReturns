"""Common-hour, common-day checks for both targets and the consensus clock."""
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
from evidence import pair,agreement,assess,c,HOUR,LIMIT_C

DAY=24*HOUR
A=int(datetime(2026,7,1,8,tzinfo=timezone.utc).timestamp())
B=int(datetime(2026,11,19,8,tzinfo=timezone.utc).timestamp())
BANDS={"all":(1,14),"1-2":(1,2),"3-5":(3,5),"6-10":(6,10),"11-14":(11,14),"second":(8,14),"14":(14,14)}
BANDS.update({str(d):(d,d)for d in range(1,14)})


def panel(rows):
    result={}
    for label,(lo,hi)in BANDS.items():
        selected=[e for i,d,e in rows if lo<=d<=hi]
        if not selected:
            continue
        stats=result[label]=dict(n=len(selected))
        for k,x in zip(("latest","mean","continuity"),np.vstack(selected).T,strict=True):
            stats[k]=dict(mae=float(abs(x).mean()),bias=float(x.mean()),rms=float(np.mean(x**2)**.5))
    return result


def evaluate():
    x,y,p,hashes=pair()
    labels=["cdec","usgs"]
    joint=p[p[:,0]%HOUR==0]
    rows={name:{k:[]for k in (*labels,"agree")}for name in labels}
    starts=[]
    for index,t in enumerate(range(A,B+1,DAY)):
        z=assess(agreement.context(x,t),agreement.context(y,t),t,receipt=False)
        eligible=[]
        for side,data in enumerate((x,y)):
            b=data[(data[:,0]<=t)&(data[:,0]>t-25*HOUR)]
            if not len(b)or t-b[-1,0]>2*HOUR or len(np.unique(np.ceil((b[:,0]-t)/HOUR)))<23:
                continue
            primary=labels[side]
            eligible.append(primary)
            value=b[-1,1]
            switch=value
            if z.continuous is not None:
                other=(x,y)[z.continuous]
                k=np.searchsorted(other[:,0],t,side="right")-1
                assert other[k,0]==b[-1,0]
                switch=other[k,1]
            prediction=np.array([value,b[:,1].mean(),switch])
            subset=joint[(joint[:,0]>t)&(joint[:,0]<=t+14*DAY)]
            for d in range(1,15):
                sample=subset[(subset[:,0]>t+(d-1)*DAY)&(subset[:,0]<=t+d*DAY)]
                clean=sample[abs(sample[:,1]-sample[:,2])<=LIMIT_C]
                for name,values in (("cdec",sample[:,1]),("usgs",sample[:,2]),("agree",clean[:,1:].mean(axis=1))):
                    if len(values)>=18:
                        rows[primary][name].append((index,d,prediction-values.mean()))
        starts.append(dict(t=t,eligible=eligible,**vars(z)))
    output={}
    for primary,table in rows.items():
        output[primary]={key:dict(full=panel(records),spaced=panel([r for r in records if r[0]%14==0]))
                         for key,records in table.items()}
    hashes[Path(__file__).name]=c.sha(Path(__file__))
    return dict(scores=output,starts=starts,source=hashes)
