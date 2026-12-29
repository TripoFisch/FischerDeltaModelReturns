"""Check sealed forecasts. Preserve failed screens and missing paired samples."""
from pathlib import Path
import json
import subprocess
import numpy as np
import pandas as pd
import download
from issue import samples, stamp, sealed
from seal import profile, covered, CASES
from vector import score, norm


def rms(y):
    return float(np.sqrt(np.mean(y**2)))


def daily_table(at,y,p,issue,site,days):
    ok=np.isfinite(y).all((1,2))
    for k,v in p.items():
        for j in range(14):
            mask=ok&(at>=issue+1440*j)&(at<issue+1440*(j+1))
            delta=v[mask]-y[mask]
            days.append(dict(site=site,method=k,day=j+1,n=int(mask.sum()),
                             axial=rms(delta[:,:,0]) if mask.sum()>=192 else np.nan,
                             vector=rms(norm(delta)) if mask.sum()>=192 else np.nan))


def group_summary(group):
    rows=[]
    for label,g in group.groupby("label"):
        for key,p in g.groupby("method"):
            ref=g[g.method=="joint"].set_index("site").loc[p.site]
            ratio=p.rmse.values/ref.rmse.values
            assert np.array_equal(ref.samples.values,p.samples.values)
            row=dict(label=label,method=key,n=len(p),hours=p.samples.sum()/10,
                     samples=p.samples.sum(),error=p.rmse.mean(),vector=p.vector.mean(),
                     first5=p.first5.mean(),day14=p.final.mean(),last_support=p.final.count(),
                     wins=(ratio<1-1.e-9).sum(),loss5=(ratio>1.05).sum(),worst=100*(ratio.max()-1),
                     actual=(p.hits+p.misses).sum(),signed=p.signed_hits.sum(),false=p.false.sum())
            for side in ("flood","ebb"):
                n=p[side+"_n"].sum()
                row[side]=(p[side+"_penalty"]*p[side+"_n"]).sum()/n if n else np.nan
                row[side+"_n"]=int(n)
                row[side+"_lost"]=p[side+"_lost"].sum()
            h=g[g.method=="hold"].set_index("site").reindex(p.site)
            row.update(held=h.rmse.count(),beats_hold=(p.rmse.values<h.rmse.values).sum())
            rows.append(row)
    return rows


def main():
    subprocess.run(["sha256sum","-c","--quiet","sealed.sha256"],check=True)
    history=json.loads(Path("before.json").read_bytes())
    for f,h in history.items():
        assert download.sha(Path("raw")/f)==h
    proof=json.loads(Path("predictions.json").read_bytes())
    coverage,rows,days,cuts,common=[],[],[],[],[]
    for m in json.loads(Path("histories.json").read_bytes()):
        site=m["site"]
        rec=dict(site=site,name=m["location"],issue=m["issue"],status=m["status"])
        coverage.append(rec)
        if site not in proof:
            continue
        issue=stamp(m["start"])+28*1440
        a=samples(m,True)
        rec["status"]="target bounds"
        if not covered(a,issue,issue+14*1440):
            continue
        at=a[0]
        assert ((at>=issue)&(at<issue+14*1440)).all()
        rec.update(slots=len(at),status="insufficient target support")
        group="bay" if site.startswith("SFB") else "external"
        values={}
        for label in CASES:
            if label not in proof[site]:
                continue
            y=profile(a,label)
            ok=np.isfinite(y).all((1,2))
            rec[label]=int(ok.sum())
            if ok.sum()<.8*14*240:
                continue
            p={k:v[at-issue] for k,v in sealed(site,label,proof).items()}
            values[label]=(p,y,ok)
            if label=="primary":
                rec["status"]="scored"
                daily_table(at,y,p,issue,site,days)
            part=[]
            score(group,site,issue,at,y,p,label,part,cuts)
            for r in part:
                v=p[r["method"]]
                keep=ok&(at<issue+5*1440)
                r["first5"]=rms((v[keep]-y[keep])[:,:,0]) if keep.sum()>=5*192 else np.nan
                r["region"]=site[:5]
                rows.append(r)
        if "primary" not in values:
            continue
        for label,(p,y,ok) in values.items():
            kp=ok&values["primary"][2]
            for look in ["primary",label] if label!="primary" else ["primary"]:
                v,z,_=values[look]
                for key,b in v.items():
                    delta=b[kp]-z[kp]
                    common.append(dict(site=site,label=label,view=look,dataset=group,n=int(kp.sum()),
                        method=key,axial=rms(delta[:,:,0]),vector=rms(norm(delta))))
    frame=pd.DataFrame(rows)
    results=[]
    if len(frame):
        for col in ("dataset","region"):
            for name,g in frame.groupby(col):
                results.extend(dict(group=name,**v) for v in group_summary(g))
        assert not frame.duplicated(["method","label","site"]).any()
    summary=pd.DataFrame(results)
    for name,table in [("summary",summary),("scores",frame),("days",days),("cuts",cuts),
                       ("common",common),("coverage",coverage)]:
        pd.DataFrame(table).to_csv(name+".csv",index=False,float_format="%.10g")
    print(pd.DataFrame(coverage).to_string(index=False))
    if len(summary):
        print(summary.query('group in ["bay","external"] and label=="primary"').round(6).to_string(index=False))


if __name__=="__main__":
    main()
