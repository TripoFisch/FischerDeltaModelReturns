"""Score all methods at identical target hours, grouped by issue month."""
from datetime import datetime,timezone
import numpy as np
from sunshine import ISSUES,BANDS,METHODS,generate,sha,Path

MONTH=np.array([datetime.fromtimestamp(int(t),timezone.utc).month for t in ISSUES])


def stats(a):
    return {m:dict(bias=float(x.mean()),mae=float(abs(x).mean()),rms=float((x@x/len(x))**.5),
                   p90=float(np.quantile(abs(x),.9)))for m,x in zip(METHODS,a.T,strict=True)}


def report(items,full):
    if not items:
        return {}
    index,day=(np.array([row[j] for row in items])for j in range(2))
    def collect(ix):
        if not ix.any():
            return None
        x=[items[k][2]for k in np.flatnonzero(ix)]
        return dict(days=len(x),hours=sum(len(y)for y in x),daily=stats(np.stack([a.mean(axis=0)for a in x])),
                    hourly=stats(np.vstack(x)))
    results={}
    for label,(lo,hi) in BANDS.items():
        if full or not label.isnumeric() or label=="14":
            results[label]=collect((day>=lo)&(day<=hi))
            if label in ("all","first","second","14"):
                results[label+"_spaced"]=collect((day>=lo)&(day<=hi)&(index%14==0))
    for month in range(7,12):
        results["month"+str(month)]=collect(MONTH[index]==month)
    return results


def evaluate():
    groups,records,support,drivers,files=generate()
    files[Path(__file__).name]=sha(Path(__file__))
    scores={}
    for group,sites in groups.items():
        scores[group]=dict(all=report([r for s in sites for r in records[s]],True),
                           sites={s:report(records[s],False)for s in sites})
    return dict(scores=scores,support=support,drivers=drivers,source=files)
