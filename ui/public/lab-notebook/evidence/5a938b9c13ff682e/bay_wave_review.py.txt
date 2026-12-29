"""Read only complete matched Bay floodplain runs from the wave harness."""
import json
import sys
import numpy as np
from bay_wave_grid import WORK,HEADER,key,cases,KERNELS,HERE,save,sha,SITES,SIZE


def rms(x):
    return float(np.sqrt(np.mean(x*x)))


def pair(a,b):
    if not a.get("valid") or not b.get("valid"):return None
    def read(r):
        path=WORK/(r["key"]+".npz")
        assert sha(path)==r["saved"]
        with np.load(path) as out:return out["values"]
    x,y=read(a),read(b)
    assert a["source"]==b["source"] and x.shape==y.shape
    same=np.array_equal(x,y)
    h=a["source"]["h"]
    overlap=12*(168 if h>168 else 12)
    x,y=x[overlap:],y[overlap:]
    j=len(HEADER)+a["source"]["node_count"]
    x0,y0=x[:,:j],y[:,:j]
    u,v=x[:,j:],y[:,j:]
    dq=x0[:,len(HEADER):]-y0[:,len(HEADER):]
    wet=np.maximum(u,v)>=.01
    turn=(x0[:,len(HEADER):]*y0[:,len(HEADER):]<0.)
    dx=a["source"]["dx"]
    area=((u>=.01).sum(axis=1)-(v>=.01).sum(axis=1))*dx**2
    return dict(same=bool(same),n=len(x),overlap_start_h=overlap/12,volume_rmse_m3=rms(x0[:,1]-y0[:,1]),
             volume_peak_m3=float(np.abs(x0[:,1]-y0[:,1]).max()),
             depth_rmse_mm=rms((u[wet]-v[wet])*1000.) if wet.any() else None,
             depth_peak_mm=float(np.max(np.abs(u-v))*1000),
             ever_count=int(wet.any(axis=0).sum()),wet_area_rmse_m2=rms(area),
             flow_rmse=rms(dq),flow_peak=float(np.abs(dq).max()),
             opposed=int(turn.sum()),opposed_above_1=int((turn&(np.abs(dq)>1)).sum()))


def one(c,group,name):
    hours=SIZE[group]
    data={}
    for args in cases(c,name,hours):
        k=key(c,name,hours,*args)
        row=json.loads((WORK/(k+".json")).read_bytes())
        assert row["key"]==k
        data[args]=row
    def pick(kind,n=1,scheme="explicit",rep=0):
        return data[kind,scheme,n,rep]
    label=c+"-"+name+"-"+str(hours)
    raw={v["key"]:v for v in data.values()}
    semi=pair(*[pick(kind,scheme="semi") for kind in KERNELS])
    semisame=semi is not None and semi["same"]
    accepted=all(v.get("valid") for v in data.values())
    ratios=sorted({n for k,m,n,rep in data if m=="explicit"})
    between={n:pair(pick("original",n),pick("equal",n)) for n in ratios}
    status=dict(key=label,n=len(data),checked=accepted,identical_semi=semisame,active=pick("original").get("active"),
           controls=semi,between=between,clock={},timing={},eligible=False)
    if len(ratios)>1:
        for k in KERNELS:
            against={}
            for reference in ratios[-2:]:
                against[reference]={n:pair(pick(k,n),pick(k,reference)) for n in ratios if n<reference}
            status["clock"][k]=against
        cpu=[]
        replicate=True
        for n in (1,4):
            timings={}
            for k in KERNELS:
                calls=[pick(k,n,rep=r) for r in (0,1)]
                v=pair(*calls)
                same=v is not None and v["same"]
                replicate&=same
                timings[k]=dict(cpu=[v["cpu"] for v in calls],wall=[v["time"] for v in calls],
                      internal_steps=[v.get("final",{}).get("steps") for v in calls],same=same)
            timings["ratio"]=sum(timings["equal"]["cpu"])/sum(timings["original"]["cpu"])
            status["timing"][n]=timings
            cpu.append(timings["ratio"])
        if accepted:
            keys=("volume_rmse_m3","depth_rmse_mm","flow_rmse")
            check=[]
            for r in ratios[-2:]:
                first,second=(status["clock"][k][r][1] for k in KERNELS)
                check.append(all(first[m] is not None and second[m]<first[m] for m in keys)
                    and all(second[m]<=first[m] for m in ("flow_peak","depth_peak_mm","volume_peak_m3")))
            status.update(replicates=replicate,beats_two=all(check),
                   eligible=bool(max(cpu)<=1.25 and all(check) and replicate and semisame))
    print(label,accepted,semisame,between[1],status["eligible"])
    return raw,status


def main(cases_in):
    records={}
    summary={}
    for row in cases_in:
        c,g,*sites=row.split("/")
        for name in sites or SITES:
            raw,check=one(c,g,name)
            records.update(raw)
            summary[check["key"]]=check
    save("bay-wave-runs.json",records)
    save("bay-wave-review.json",dict(runs=sha(HERE/"bay-wave-runs.json"),summary=summary))


if __name__=="__main__":main(sys.argv[1:])
