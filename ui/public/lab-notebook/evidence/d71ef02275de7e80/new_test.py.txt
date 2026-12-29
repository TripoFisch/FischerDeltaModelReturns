"""Freeze current forecasts on the registered profiles and verify the next fortnight."""
from pathlib import Path
import json
import sys
import numpy as np
import pandas as pd
from new_data import select
from download import SCHEDULE
from issue import digest,sealed,metadata,samples,profile,F,stamp,DAY
from impedance import finite,project,fortnight,opposed
from slack import forecast,aggregate,sensitivity


def covered(data,start,end):
    return data[3]-start<6 and end-data[4]<=6 and abs(len(data[0])-(end-start)//6)<=1


def freeze():
    F.mkdir(exist_ok=True)
    proof = {}
    logs = []
    for site in SCHEDULE:
        m = metadata(site)
        data = samples(m,False)
        logs.append(m)
        begin = stamp(m["start"])
        issue = begin+1440*28
        if data is None or not covered(data,begin,issue):
            m.update(status="history bounds")
            continue
        m.update(status="screen",coverage={})
        t = data[0]
        assert t[-1]<issue
        for label,x in profile(site,data):
            valid = finite(x)
            counts = [int(valid[(t>=begin+a*1440)&(t<begin+(14+a)*1440)].sum()) for a in (0,14)]
            m["coverage"][label] = counts
            if min(counts)<.8*14*DAY:
                continue
            x[~valid] = np.nan
            fields = {}
            for offset in range(6):
                target = issue+offset+6*np.arange(14*DAY)
                ref = project(t,x,target,[])
                p,_ = forecast(site,t,x,target,ref)
                for key in ("hold","lunar","agree","clocks","joint","own","weighted"):
                    if key in p:
                        fields.setdefault(key,np.full((14*1440,2),np.nan))[offset::6] = p[key]
            assert all(np.isfinite(val).all() for val in fields.values())
            np.savez(F/(site+"-"+label+".npz"),**fields)
            proof.setdefault(site,{})[label] = digest(fields)
            m["status"] = "sealed"
        print(site,m["status"],m["coverage"],flush=True)
    for name,x in [("histories",logs),("predictions",proof)]:
        dest = Path(name+".json")
        if dest.exists():
            assert json.loads(dest.read_text())==x
        else:
            dest.write_text(json.dumps(x,indent=2,sort_keys=True)+"\n")


def verify():
    fortnight.DAY = DAY
    proof = json.loads(Path("predictions.json").read_text())
    rows,coverage,tests = [],[],[]
    for m in json.loads(Path("histories.json").read_text()):
        site = m["site"]
        record = dict(site=site,issue=m["issue"],status=m["status"])
        coverage.append(record)
        if site not in proof:
            continue
        data = samples(m,True)
        issue = stamp(m["start"])+28*1440
        if data is None:
            record.update(status="no target")
            continue
        at = data[0]
        record.update(slots=len(at),first_offset=data[3]-issue,last_offset=issue+14*1440-data[4])
        if not covered(data,issue,issue+14*1440):
            record.update(status="target bounds")
            continue
        record["status"] = "no paired coverage"
        for label,y in profile(site,data):
            if label not in proof[site]:
                continue
            valid = finite(y)
            record[label] = int(valid.sum())
            if valid.sum()<.8*14*DAY:
                continue
            y[~valid] = np.nan
            p = {key:value[at-issue] for key,value in sealed(site,label,proof).items()}
            record["status"] = "scored"
            chunk = []
            fortnight.evaluate(site,m["issue"][:10],at,y,p,[],chunk,baseline="clocks")
            for r in chunk:
                k = r["method"]
                for q,a,b in [("week1",0,7),("week2",7,14),("final",13,14)]:
                    mask = valid&(at>=issue+a*1440)&(at<issue+b*1440)
                    r[q] = np.sqrt(np.mean((y[mask]-p[k][mask])**2)) if (
                        mask.sum()>=.8*(b-a)*DAY) else np.nan
                r.update(dataset=label,signed_hits=int(
                    (opposed(p[k])&opposed(y)&(p[k][:,0]*y[:,0]>0)).sum()))
                for cut in (.01,.02,.04):
                    tests.append(dict(site=site,dataset=label,method=k,**sensitivity(at,y,p[k],6,cut)))
                rows.append(r)
    print(pd.DataFrame(coverage).to_string(index=False))
    a = pd.DataFrame(rows)
    summary = aggregate(a) if len(rows) else a
    for label,f in [("support",pd.DataFrame(coverage)),("scores",a),("summary",summary),
                    ("sensitivity",pd.DataFrame(tests))]:
        f.to_csv("test-"+label+".csv",index=False,float_format="%.10g")
    if len(rows):
        print(summary.query('dataset=="primary"').round(6).to_string(index=False))


if __name__=="__main__":
    select()
    {"freeze":freeze,"verify":verify}[sys.argv[1]]()
