"""Matched conductivity positions and direct withdrawal, stage and branch checks."""
import sys
import numpy as np

import tp_demand as design
import tp_operator as op
import tp_response as tp
import tp_switch as ts
from marsh import sha,save,clock,HERE,MC,CASES
from node_recheck import trace,gate_pair
from node197_geometry import normalize


def equivalent(c,arm):
    other=arm+"swap"
    m=gate_pair(c,arm,other,arm.endswith("minimum"))
    _,prescribed=design.design(c)
    with ts.repeat(c,arm) as d,ts.repeat(c,other) as e:
        np.testing.assert_array_equal(d["times"],e["times"])
        for what in ("applied","effective"):
            lhs,rhs=(x[what].astype(float) for x in (d,e))
            diff=abs(lhs-rhs)
            forces=(lhs<0)!=(rhs<0)
            rated=(lhs==prescribed)!=(rhs==prescribed)
            m[what]=dict(peak_m3s=diff.max(),gross_volume_gap_m3=300.*diff.sum(),
                   net_volume_gap_m3=300.*(lhs-rhs).sum(),
                   changed_steps=(diff>0).any(axis=1).sum(),
                   changed_above_1em10=(diff>1.e-10).any(axis=1).sum(),
                   active_switch=forces.any(axis=1).sum(),rated_switch=rated.any(axis=1).sum())
    return m


def hydration(c,a):
    t,withdraw=design.design(c)
    with ts.repeat(c,a) as d:
        np.testing.assert_array_equal(d["times"],t)
        ask=-withdraw
        command=-d["applied"]
        actual=-d["effective"].astype(float)
        stages=d["levels"][:,:2]
        assert np.min(command)>=0 and np.min(ask-command)>-1.e-9
    first,end=clock(c)
    assert t[-1]==end
    results={}
    for label,u in (("warm",t<=first),("forecast",t>first)):
        def volume(x):return 300*x[u].sum(axis=0)
        q=command[u]
        z=stages[u]
        transitions=(q[1:]>0)!=(q[:-1]>0)
        actualq=actual[u]
        total=actualq.sum(axis=1)
        # A second difference locates controller chatter. Count changes
        # separately from the natural variation in a nonzero schedule.
        center=q[1:-1]>0
        double=((q[:-2]>0)!=center)&((q[2:]>0)!=center)
        results[label]=dict(n=u.sum(),toggle=transitions.sum(axis=0),
           isolated=double.sum(axis=0),on=(q>0).sum(axis=0),
           part=((q>0)&(q<ask[u])).sum(axis=0),rated_m3=volume(ask),
           end_m3=volume(command),effective_m3=volume(actual),
           active_days=(total>0).sum()/288,total_delivery_m3=300*total.sum(),
           signed_flow_m3s=total.mean(),sd_m3s=total.std(),peak_m3s=total.max(),
           peak_between_m3s=np.max(abs(np.diff(total))),
           level_ft=dict(mean=z.mean(axis=0),low=z.min(axis=0),high=z.max(axis=0)))
    return results


def locations(c,arms):
    issue,end=clock(c)
    obs=op.PRIOR/(c+"-observed.npz")
    with np.load(obs) as y:
        col=y["names"].tolist().index(ts.ci.TP)
        measured=y["actual"][:,col]
        hold=y["hold"][col]
        t=y["t"]
    dx,points=op.projections()
    mask=np.isfinite(measured)
    u=(t-issue)/3600.
    reports=dict(count=mask.sum(),hold=float(hold) if np.isfinite(hold) else None,rows={})
    for a in arms:
        r=trace(c,a)
        with ts.repeat(c,a) as d:
            control,node,cell=d["ec"].T
            with np.load(MC/(c+"-"+a+".npz")) as f:
                np.testing.assert_array_equal(t,f["t"])
                np.testing.assert_allclose(f["y"][:,col],control,rtol=1.e-10)
        fields=dict(cell=cell,junction=node)
        for k,position in points.items():
            assert 0<=position<=dx*.5
            weight=1.-2*position/dx
            fields[k]=node*weight+(1.-weight)*cell
        np.testing.assert_allclose(fields["legacy"],control,rtol=1.e-10)
        level=tp.gauge(c,a,tp.water.obs(c))
        record=reports["rows"][a]=dict(
            signature=sha(HERE/(c+"-"+a+"-trace.json")),aliases=r["arm"],salt_clock=sha(obs),
            demand=hydration(c,a),stage151=level["measurements"]["151"],
            stageTPP=level["measurements"].get("TPP"),
            water_issue=r["initial_tp"],window={})
        if a==arms[0]:base=fields
        for label,ok in (("whole",mask),("five",mask&(u<=120.)),("week2",mask&(u>168)),
                         ("hourly",mask&(t%3600==0))):
            if ok.sum()<24:continue
            y=measured[ok]
            band=record["window"][label]=dict(n=len(y),positions={})
            if np.isfinite(hold):band["held"]=op.error(np.full(len(y),hold),y)
            for k,signal in fields.items():
                v=signal[ok]
                baseline=base[k][ok]
                band["positions"][k]=dict(**op.error(v,y),
                   gain=op.rmse(baseline-y)-op.rmse(v-y),shifted_gain=op.perturb(v,baseline,y),
                   influence=op.influential(v,baseline,y,t[ok]))
    return reports


def run(name,dates,arms):
    summary={}
    for c in dates.split(","):
        assert c in CASES
        info=summary[c]=locations(c,arms)
        for a,row in info["rows"].items():
            window=row["window"].get("whole",{}).get("positions",{})
            print(c,a,row["demand"]["forecast"]["toggle"],*[round(window[k]["rmse"],2)
                    for k in ("legacy","platform","cell","junction") if k in window])
    save(name+"-delivery.json",normalize(summary))


if __name__=="__main__":
    if sys.argv[1]=="paired":
        name,c=sys.argv[2:4]
        result={k:equivalent(c,k) for k in sys.argv[4:]}
        save(name+"-paired.json",normalize(result))
        for k,v in result.items():print(c,k,v["passes"],v["largest_ec"],v["applied"])
    else:
        run(sys.argv[1],sys.argv[2],sys.argv[3:])
