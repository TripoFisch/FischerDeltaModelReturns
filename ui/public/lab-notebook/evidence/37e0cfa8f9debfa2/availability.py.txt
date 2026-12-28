"""Separate visible receipts from revised gauges, and supplied values from the fallback."""
from pathlib import Path
import json
import comparison as c


def evaluate():
    received,series=c.inputs()
    full=c.evaluate()
    out={}
    for point,site in c.SITES.items():
        original=full["series"][point]
        source=received[site]
        prior=[r for r in source if r[0]<=c.START]
        visible=[r for r in prior if r[2] and r[2]<=c.START]
        later=[r for r in source if r[0]>c.START]
        fc=series.get(point,[])
        rows,details=c.pairs(site,point,fc,visible+later)
        deltas=[r[2]-r[0] for r in prior if r[2]]
        event=out[point]=dict(prior=len(prior),eligible=len(visible),missing=len(prior)-len(deltas),
                             receipt_span_s=[min(deltas),max(deltas)] if deltas else None,
                             revised=original["pairing"].get("received"),actual=details)
        hist={r[0]:r[3] for r in original["rows"]}
        bands={}
        for k,(lo,hi) in c.BANDS.items():
            times=[r for r in rows if lo<=r[0]<=hi and r[0] in hist]
            bands[k]=dict(c.scores(times,4 if hi-lo<12 else 12),
                          previous_join=c.scores([[r[0],r[1],r[2],hist[r[0]],r[4]] for r in times],4 if hi-lo<12 else 12))
        event["receipt_comparison"]=bands
        if "last_s" not in original["pairing"]:
            continue
        supplied,flow,_,last=c.handoff(site,point,fc,source)
        assert last==60 and all(y is None for y in supplied[last+1:])
        assert all(y==flow[last] for y in flow[last+1:])
        held=original["pairing"]["held"]
        # One native product ends here. Deliberately omit its column after that.
        matches=[[(t-c.START)//c.HOUR,y,0.,flow[(t-c.START)//c.DT],held] for t,y,_ in later
                 if (t-c.START)%c.HOUR==0 and (t-c.START)>last*c.DT]
        periods={"16-24":(16,24),"all":(16,336),**{k:v for k,v in c.BANDS.items() if v[0]>=25}}
        for j in range(0,(c.END-c.START)//c.HOUR,24):
            periods["day"+str(j//24+1)]=(max(16,j+1),min(j+24,(c.END-c.START)//c.HOUR))
        tail=event["tail"]={}
        for band,(lo,hi) in periods.items():
            block=[r for r in matches if lo<=r[0]<=hi]
            metric=c.scores(block,6 if hi==24 else 12)
            metric.pop("cnrfc",None)
            tail[band]=dict(metric,lo=lo,hi=min(hi,(c.END-c.START)//c.HOUR))
    return dict(sites=out,source=c.digest(Path(__file__)),inputs=full["sha256"])


if __name__=="__main__":
    print(json.dumps(evaluate(),allow_nan=False,indent=2))
