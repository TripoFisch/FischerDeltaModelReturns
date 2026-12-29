"""Cross two simulated radial command histories without touching the real controls."""
import hashlib
import inspect
import json
import sys
from unittest.mock import patch

import numpy as np
from fdmr_plugins.dsm2 import operate
import bend45
import pressure_cases
from marsh import GATE,HERE,MC,clock,save,sha

# Receiver network, donor controller, replay the whole warm-up?
ARMS={"gcbase":("base",None,False),"gcpair":("barct",None,False),
      "gchold":("barct","gcbase",False),"gcsend":("base","gcpair",False),
      "gclong":("barct","gcbase",True),"gcfrom":("base","gcpair",True)}


def fingerprint(a):
    return hashlib.sha256(a.astype("<f8").tobytes()).hexdigest()


def trace(c,a):
    return json.loads((HERE/(c+"-"+a+"-trace.json")).read_bytes())


def standard(c,a):
    """Use the pressure study's monitors but skip its geometric resistance edit."""
    fn=pressure_cases.trial
    s=inspect.getsource(fn)
    assert s.count('assert arm in ("bend","sections","rim","north")')==1
    s=s.replace('assert arm in ("bend","sections","rim","north")','assert arm.startswith("gc")')
    i=s.index('        if not new_land:')
    j=s.index('        return check',i)
    out={}
    exec(compile(s[:i]+s[j:],"<no-bend-edit>","exec"),fn.__globals__,out)
    out["trial"](c,a)


def commands(c,a):
    p=MC/(c+"-"+a+"-radial.npz")
    assert trace(c,a)["response"]["log"]==sha(p)
    with np.load(p) as raw:
        return {k:raw[k] for k in raw.files}


def simulate(c,a):
    assert c in ("nov02","aug19")
    origin,source,warm=ARMS[a]
    target="gcbase" if origin=="base" else "gcpair"
    start,finish=clock(c)
    issued=np.arange(start+300,finish+1,300)
    key=c+"-"+a
    raw=[]
    if source:
        pre=commands(c,target)
        ref=commands(c,source)
        np.testing.assert_array_equal(ref["time"],pre["time"])
        np.testing.assert_array_equal(ref["natural"][:,:-2],pre["natural"][:,:-2])
        assert ref["time"][-1]==finish

    def operation(op,i,name):
        natural=op.gate_settings(name)
        if name.lower()!=GATE:return natural
        if not i:
            device=next(g for g in op.tables.gates if g.name==GATE)
            assert device.obj=="512" and int(device.node)==418
            assert [d.name for d in device.devices]==["boat_lock","flashboards","modified_flashboard","radial_gates"]
            assert len(natural)==33
        t=op.rules.model.time
        assert i==len(raw)
        used=list(natural)
        if source:
            assert t==ref["time"][i]
            if warm or t>start:
                used[-2:]=ref["applied"][i]
            if natural[:-2]!=ref["natural"][i,:-2].tolist():
                raise ValueError("Collateral lock or device change")
        raw.append((t,natural,used[-2:]))
        return used

    f=operate.simulate
    s=inspect.getsource(f)
    cmd='params += [(e, k, v) for k, v in enumerate(op.gate_settings(name))]'
    assert s.count(cmd)==1
    s=s.replace(cmd,cmd.replace("op.gate_settings(name)","_cmd(op,i,name)"))
    out={}
    exec(compile(s,"<radial-positions>","exec"),dict(f.__globals__,_cmd=operation),out)
    with patch.object(operate,"simulate",out["simulate"]):
        if origin=="barct":
            with patch.dict(bend45.PROFILES,{a:"bank45"}):
                bend45.trial(c,a)
        else:standard(c,a)

    t=np.array([x for x,_,_ in raw],dtype=np.int64)
    assert (np.diff(t)==300).all() and t[0]<=start
    mask=t>start
    np.testing.assert_array_equal(t[mask],issued)
    natural=np.array([x for _,x,_ in raw],float)
    applied=np.array([x for _,_,x in raw],float)
    assert np.isfinite(natural).all() and applied.min()>=0 and applied.max()<=1
    log=MC/(key+"-radial.npz")
    np.savez_compressed(log,time=t,natural=natural,applied=applied)
    result=trace(c,a)
    own=json.loads((MC/(key+".json")).read_bytes())
    transfer=result["transfer"]
    closure=abs(transfer["unaccounted"])/transfer["mass_start"]
    assert max(closure,own["water_continuity"],own["residual"])<1e-6 and own["minimum"]>=0
    info=result["response"]=dict(receiver=origin,donor=source,warm=warm,
                               transfer=closure,continuity=own["water_continuity"],
                               remainder=own["residual"],minimum=own["minimum"],
                               log=sha(log),requested=fingerprint(natural[:,-2:]),
                               delivered=fingerprint(applied),time=fingerprint(t),
                               static_and_other=fingerprint(natural[:,:-2]),launch=start,
                               first=int(t[0]),n=t.size)
    if origin=="barct":
        assert result["island"]["gross_fraction"]<1.e-6 and result["minimum_island_ec"]>=0
    if source:
        active=t>start if not warm else np.ones(t.size,bool)
        np.testing.assert_array_equal(applied[active],ref["applied"][active])
        np.testing.assert_array_equal(applied[~active],pre["applied"][~active])
        changed=(applied!=pre["applied"]).any(axis=1)
        first=t[changed][0]
        info.update(first_changed=first,n_changed=changed.sum(),
                    prior_changes=(changed&~mask).sum(),
                    changes_sec=(t[changed]-start).tolist(),
                    compared_with_feedback=(applied!=natural[:,-2:]).any(axis=1).sum())
    else:
        first=finish+300
        np.testing.assert_array_equal(applied,natural[:,-2:])
    # Compare actual states and the instrument only until feedback has been replaced.
    refname=c+"-"+origin
    with np.load(MC/(key+".npz")) as y,np.load(MC/(refname+".npz")) as old:
        np.testing.assert_array_equal(y["t"],old["t"])
        early=y["t"]<first
        np.testing.assert_array_equal(y["y"][early],old["y"][early])
        info.update(ec_exact=int(early.sum()),ec_max=float(abs(y["y"]-old["y"]).max()))
    with np.load(MC/c/(key+"-monitor.npz")) as m,np.load(MC/c/(refname+"-monitor.npz")) as old:
        early=issued<first
        np.testing.assert_array_equal(m["flow"][early],old["flow"][early])
        np.testing.assert_array_equal(m["stages"][early,:7],old["stages"][early,:7])
        np.testing.assert_array_equal(m["other"][early[2::3]],old["other"][early[2::3]])
        info.update(water_exact=int(early.sum()),
                    post_vs_requested=(natural[mask,-2:]!=m["stages"][:,7:9]).any(axis=1).sum(),
                    post_vs_delivered=(applied[mask]!=m["stages"][:,7:9]).any(axis=1).sum())
    save(key+"-trace.json",result)
    print(key,"feedback",info.get("n_changed"),info["ec_max"],info["post_vs_requested"])


if __name__=="__main__":simulate(*sys.argv[1:])
