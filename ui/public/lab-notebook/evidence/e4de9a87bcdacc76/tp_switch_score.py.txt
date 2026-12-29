"""Separate threshold decisions from accepted water-step integration."""
import numpy as np
import sys
from tp_switch import NAMES,POLICY,trace,repeat,HERE,sha,save,json,MC


def changes(a,b,t,origin):
    d=np.asarray(b,float)-a
    delta=np.max(np.abs(d),axis=1)
    rows=np.flatnonzero(delta>0.)
    first,final=(int(rows[0]),int(rows[-1])) if len(rows) else (None,None)
    return dict(peak=delta.max(),n=len(rows),first=first,last=final,
            first_h=(t[first]-origin)/3600 if len(rows) else None,
            last_h=(t[final]-origin)/3600 if len(rows) else None,
            spans=int(1+(np.diff(rows)>1).sum()) if len(rows) else 0,
            peak_hour=(t[int(np.argmax(delta))]-origin)/3600,
            by_name={n:dict(peak=np.abs(q).max(),count=(q!=0.).sum()) for n,q in zip(NAMES,d.T)})


def audit(c,arm,raw,t,origin):
    p=trace(c,arm)
    np.testing.assert_array_equal(raw["times"],t)
    assert list(NAMES)==p["parameters"]["names"]
    values=raw["applied"]
    avg=raw["effective"]
    theta=p["parameters"]["theta"]
    weighted=(1.-theta)*values[:-1]+theta*values[1:]
    divided=np.array([row[0]-1 for row in p["subdivided"]],int)
    regular=np.isin(np.arange(1,len(values)),divided,invert=True)
    peak=np.max(abs(weighted[regular]-avg[1:][regular]))
    assert peak<2.e-6
    changes0=[]
    for i in divided:
        changes0.append(dict(hour=(int(t[i])-origin)/3600,
                    difference=(avg[i]-weighted[i-1]).tolist()))
    flux=avg.astype(float)
    return dict(regular_peak=peak,divided=changes0,valid=p["valid"],forecast=p["forecast"],
                operation_digest=p["operations"],unusual_steps=len(divided),
                volume_m3={name:dict(spin=-300*flow[t<=origin].sum(),after=-300*flow[t>origin].sum(),
                      active=np.sum(flow!=0),minimum=np.min(flow)) for name,flow in zip(NAMES,flux.T)},
                channel_balance=p["ledger"]["closure_relative"],salt=p["transport"],
                control_ec=p["ec_peak"],level=p["level_peak"],
                relative_q=p["differences"]["reach_flow"]["relative"] if "differences" in p else None)


def station(x,b,f,t,origin,weight,peak):
    step=t[t>origin][2::3]
    base=b["ec"]
    branch=f["ec"]
    diff=x["ec"]-base
    target=branch-base
    residual=x["ec"]-branch
    assert step.shape==diff[:,0].shape
    node=weight*diff[:,1]
    channel=(1.-weight)*diff[:,2]
    np.testing.assert_allclose(node+channel,diff[:,0],atol=1.e-9)
    def signal(series):
        j=int(np.argmax(abs(series)))
        return dict(time_h=(step[j]-origin)/3600,delta=series[j],rmse=np.sqrt(np.mean(series**2)),
           over_1=np.sum(abs(series)>1.),over_100=np.sum(abs(series)>100.))
    return dict(node=signal(diff[:,1]),cell=signal(diff[:,2]),point=signal(diff[:,0]),
       residual=signal(residual[:,0]),node_component=node[peak],cell_component=channel[peak],
       shifted_ratio=(float(diff[peak,0]/target[peak,0]) if abs(target[peak,0])>1.e-8 else None),
       daily=[max(abs(q[:,0])) for q in np.array_split(diff,14)])


def inspect(c,mode):
    raw={}
    for arm in POLICY:
        if not (HERE/(c+"-"+arm+"-trace.json")).exists():continue
        with repeat(c,arm) as v:raw[arm]={k:v[k] for k in v.files}
    b=raw["pbase"]
    f=raw["pbranch"]
    control=trace(c,"pbase")
    test=trace(c,"pbranch")
    assert control["ec_peak"]<1.e-5 and control["level_peak"]<1.e-8
    p=control["parameters"]
    assert p["all_controls"]==test["parameters"]["all_controls"]
    weight=p["node_weight"]
    origin=p["issue"]
    t=b["times"]
    assert (np.diff(t)==300).all() and t[-1]==p["final"]
    rows=np.flatnonzero(np.any(b["applied"]!=f["applied"],axis=1))
    ec=f["ec"][:,0]-b["ec"][:,0]
    peak=int(np.argmax(abs(ec)))
    report=dict(case=c,inputs=sha(HERE/"tp-switch-inputs.json"),node_weight=weight,
            issue=origin,interval_s=300,forecasts=len(ec),peak_record=peak,
            applied=changes(b["applied"],f["applied"],t,origin),
            effective=changes(b["effective"],f["effective"],t,origin),
            activation=bool(len(rows)),trials={})
    if len(rows):
        i=rows[0]
        report["first"]={name:[dict(time_h=(t[k]-origin)/3600,stage_ft=x["levels"][k,0],
                stage_over_off=x["levels"][k,0]-2.,stage_over_on=x["levels"][k,0]-2.2,
                applied=x["applied"][k].tolist(),weighted=x["effective"][k].tolist())
                for k in range(max(0,i-3),min(i+3,len(t)))] for name,x in (("control",b),("twin",f))}
    for arm,x in raw.items():
        result=audit(c,arm,x,t,origin)
        result["station"]=station(x,b,f,t,origin,weight,peak)
        result["vs_control"]=changes(b["applied"],x["applied"],t,origin)
        result["vs_twin"]=changes(f["applied"],x["applied"],t,origin)
        others=np.any(b["configured"]!=x["configured"],axis=0)
        result["changed_controls"]=[key for key,flag in zip(p["all_controls"],others) if flag]
        report["trials"][arm]=result
        print(c,arm,len(result["changed_controls"]),result["valid"],result["station"]["point"])
    if len(rows) and mode=="full":
        d=report["trials"]
        fixed=d["pfixed"]["station"]
        backwards=d["preverse"]["station"]
        attenuation=1.-abs(fixed["point"]["delta"])/max(abs(ec[peak]),1.e-16)
        signed=backwards["shifted_ratio"]
        aligned=abs(backwards["point"]["time_h"]-d["pbranch"]["station"]["point"]["time_h"])<=.25
        valid=all(r["valid"] for r in d.values())
        match=d["pfixed"]["vs_control"]["n"]==0 and d["preverse"]["vs_twin"]["n"]==0
        report["decision"]=dict(attenuation=attenuation,transfer=signed,aligned=aligned,
                    valid=valid,matched=match,
                    attributed=bool(attenuation>=.95 and signed is not None and signed>=.95 and aligned and valid and match))
    print("first",report["applied"]["first_h"],report["effective"]["first_h"],report.get("decision"))
    save(c+"-tp-"+mode+".json",report)


if __name__=="__main__":inspect(*sys.argv[1:])
