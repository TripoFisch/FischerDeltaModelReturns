"""Hydraulic command alternatives, with the same first step from the original run-up."""
import inspect
import json
import sys
from unittest.mock import patch

import numpy as np
import tp_switch as ts
from marsh import MC,HERE,CASES,clock,save,sha
from tp_hydro_stage import ROOT,models

MODES=("dref","dlower","dnodes","dfraction","dcommon")
CFS=.3048**3


def design(c):
    p=ROOT/(c+"-flow.npz")
    expected=json.loads((HERE/"tp-hydro-demand.json").read_bytes())[c]
    if c=="nov19":
        p=ROOT/"nov19-full-flow.npz"
        expected=json.loads((HERE/"tp-demand-nov19.json").read_bytes())
    assert sha(p)==expected["signature"]
    with np.load(p) as data:
        t=data["t"]
        y=np.column_stack([data[k+"_flow"] for k in ts.NAMES])
        gate=data["tom_paine_pipeop"]
    assert np.all(y>=0.) and np.all(gate==1.)
    return t,-y*CFS


def fraction(previous,z,mode):
    """Previous and next active share at 151,152,151,152."""
    assert mode in MODES
    h=z[[0,1,0,1]] if mode in ("dnodes","dfraction") else np.full(4,z[0])
    if mode in ("dcommon","dfraction"):return np.clip((h-2.)/.2,0.,1.)
    lo,hi=(1.,1.3) if mode=="dlower" else (2.,2.2)
    return np.where(h<=lo,0.,np.where(h>hi,1.,previous))


def commands(z,demand,initial,mode):
    use=initial.copy()
    result=np.zeros_like(demand)
    for i,row in enumerate(demand):
        if i:use=fraction(use,z[i-1],mode)
        result[i]=use*row
    return result


def initial_state(a,d):
    assert a.shape==d.shape==(4,)
    # Use the recorded initial activity of each nonzero diversion. The
    # seepage only has to agree where a series is nonzero.
    on=(a!=0.).astype(float)
    if d[2]==0:on[2]=on[0]
    if d[3]==0:on[3]=on[1]
    np.testing.assert_array_equal(d*on,a)
    return on


def fixed(c,arm,override=False):
    h=ts.trace(c,arm)
    start,end=clock(c)
    t,q=design(c)
    with ts.repeat(c,arm) as x:
        np.testing.assert_array_equal(t,x["times"])
        y=x["applied"]
        z=x["levels"][:,:2]
    active=initial_state(y[0],q[0])
    top=commands(z,q,active,"dref")
    diff=abs(top-y)
    row=dict(case=c,arm=arm,reference=sha(ts.path(c,arm)),initial=active.tolist(),
             n=len(y),difference=float(diff.max()),mismatch=(diff>0.).any(axis=1).sum(),
             mismatch_above_roundoff=(diff>1e-10).any(axis=1).sum())
    if row["mismatch"]:
        changes=np.flatnonzero(np.max(diff,axis=1)>0)[:4]
        row["examples"]=[dict(i=i,z=z[i-1].tolist(),q=q[i].tolist(),pred=top[i].tolist(),
                                 old=y[i].tolist()) for i in changes]
        print(c,row)
        return row
    row["trials"]={}
    for k in MODES:
        suggested=commands(z,q,active,k)
        changed=(suggested!=y).any(axis=1)
        a=row["trials"][k]=dict(changed=changed.sum(),warm=(changed&(t<=start)).sum(),
                exact=not changed.any(),first=(t[changed][0]-start) if changed.any() else None,
                volume_m3=-300*suggested[t>start].sum(),effect={})
        for feet in (.0001,.001,.005):
            probes=[commands(z+drift,q,active,k) for drift in (-feet,feet)]
            m=abs(probes[1]-probes[0])
            a["effect"][str(feet)]=dict(changed=(m>0.).any(axis=1).sum(),peak=m.max(),
                                               volume=300*m.sum())
    print(c,arm,[(k,v["changed"],round(v["volume_m3"])) for k,v in row["trials"].items()])
    return row


def screen(keys):
    result={c:fixed(c,"nbase") for c in (keys or CASES)}
    save("tp-demand-fixed"+("-partial" if keys else "")+".json",result)
    assert all(v["mismatch"]==0 for v in result.values())



def dynamic(c,arm,original=ts.run):
    mode=arm
    share=ts.ci.F
    crossed=False
    if arm.endswith("swap"):
        mode=arm[:-4]
        share=1.-share
        crossed=True
    low=mode.endswith("minimum")
    if low:mode=mode[:-7]
    assert mode in MODES
    screens=json.loads((HERE/"tp-demand-fixed.json").read_bytes())
    assert set(screens)==set(CASES) and all(q["mismatch"]==0 for q in screens.values())
    if arm!="dref" or c!="aug19":assert ts.trace("aug19","dref")["demand"]["identity"]
    reference="vmin" if low else "nbase"
    if crossed:
        assert ts.trace(c,mode+("minimum" if low else ""))["demand"]["reproduced"]
    start,end=clock(c)
    ticks,withdraw=design(c)
    # All instruments and channels retain the positions declared in the
    # source study, including the 222-m upstream attachment gap at 194.
    packet=[]
    applied=np.full_like(withdraw,np.nan)
    current=np.zeros(4)
    step=-1
    seen=0
    def use(op,i,name,given):
        nonlocal current,step,seen
        if name not in ts.NAMES:return given
        j=ts.NAMES.index(name)
        if i==0:
            current[j]=float(given!=0.)
            applied[i,j]=given
            assert given==current[j]*withdraw[i,j]
            if withdraw[i,j]==0:current[j]=current[j%2]
            step=0
            seen+=1
            return given
        if i!=step:
            assert seen==4 and i==step+1 and ticks[i]==op.rules.model.time
            assert len(packet)==i
            previous=np.asarray(packet[-1][1:3])
            current=fraction(current,previous,mode)
            applied[i]=current*withdraw[i]
            step=i
            seen=0
        seen+=1
        if mode=="dref":assert applied[i,j]==given
        return float(applied[i,j])

    def extra(w):
        level151=w.at(185,0.)[0]
        level152=w.at(185,w.length(185))[0]
        pin=w.at(185,19.769616011439098/.3048)[0]
        inner,through=w.at(194,w.length(194))
        outside=w.at(183,0.)[0]
        packet.append((w.time,level151,level152,pin,inner,outside,through*CFS))

    source=inspect.getsource(original)
    replacements={
        "_apply(i,name,given)":"_apply(op,i,name,given)",
        '"_apply":assign':'"_apply":_use',
        '            watch(j,w)':'            _extra(w)\n            watch(j,w)',
    }
    for u,v in replacements.items():
        assert source.count(u)==1
        source=source.replace(u,v)
    # Verify the applied, step-end withdrawals against this alternative
    # after simulation. Keep the controller's native values separately.
    lhs=source.index('        np.testing.assert_array_equal(applied,ref')
    rhs=source.index('        keys=list(op.controlled)',lhs)
    source=source[:lhs]+'        np.testing.assert_array_equal(applied,_given)\n'+source[rhs:]
    # Wrapping externally must also place the untouched commands in
    # the original logger before the alternative is delivered.
    source=source.replace('"_apply":_use','"_apply":lambda op,i,n,v:_use(op,i,n,assign(i,n,v))')
    scope={}
    exec(compile(source,"<per-node-withdrawals>","exec"),dict(original.__globals__,_given=applied,
                 _use=use,_extra=extra),scope)
    with (patch.dict(ts.POLICY,{arm:(crossed,None)}),patch.object(ts.ci,"F",share),
          patch.dict(ts.ci.REFS,{1.e-4:mode+("minimum" if low else "")})):
        scope["run"](c,arm)

    result=ts.trace(c,arm)
    assert result["valid"] and result["prescribed_equal"] and result["minimum"]>=0.
    assert seen==4 and len(packet)==len(withdraw)
    assert np.min(applied-withdraw)>=-1.e-10 and np.max(applied)<=1.e-10
    values=np.asarray(packet)
    assert np.isfinite(values).all()
    np.testing.assert_array_equal(ticks,values[:,0])
    with ts.repeat(c,arm) as history:
        np.testing.assert_array_equal(applied,history["applied"])
        np.testing.assert_array_equal(history["levels"][:,:2],values[:,1:3])
        on=initial_state(applied[0],withdraw[0])
        fresh=commands(values[:,1:3],withdraw,on,mode)
        np.testing.assert_array_equal(applied,fresh)
        effective=history["effective"]
        assert np.isfinite(effective).all()
    origin=MC/(c+"-"+arm+"-pins.npz")
    np.savez(origin,series=values)
    identity=None
    if mode=="dref" and not crossed:
        for suffix in ("","-operations","-history","-checks"):
            before=MC/(c+"-"+reference+suffix+".npz")
            after=MC/(c+"-"+arm+suffix+".npz")
            with np.load(before) as left,np.load(after) as right:
                assert left.files==right.files
                for k in left.files:np.testing.assert_array_equal(left[k],right[k])
        identity=True
    use=ticks>start
    data=dict(mode=mode,original=reference,split=crossed,share=share,identity=identity,reproduced=True,
             readings=sha(origin),fields=["UTC","151_ft","152_ft","TPP_ft","194_ft","149_ft","194_flow_m3s"],
             prescribed_m3=(-300*withdraw[use].sum(axis=0)).tolist(),
             actual_m3=(-300*effective[use].sum(axis=0)).tolist(),
             instantaneous_m3=(-300*applied[use].sum(axis=0)).tolist(),
             lower_ft=values[use,1].min(),inside_ft=values[use,4].mean(),
             outside_ft=values[use,5].mean(),change_count=ts.changed(applied[1:],applied[:-1]).size)
    result.update(demand=data)
    save(c+"-"+arm+"-trace.json",result)
    print(c,arm,data)


if __name__=="__main__":
    if sys.argv[1]=="screen":screen(sys.argv[2:])
    else:dynamic(*sys.argv[1:])
