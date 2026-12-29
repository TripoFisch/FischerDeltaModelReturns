"""Replace the two archived radial commands only during warm-up or throughout."""
import inspect
import json
import sys
from unittest.mock import patch
import numpy as np
import breach

import gate_response as gr
import gate_response_review as rr
from marsh import HERE,MC,save,sha

MAP={"gcpreback":("barct","gcbase",True),"gcpresend":("base","gcpair",True),
     "gclong":gr.ARMS["gclong"],"gcfrom":gr.ARMS["gcfrom"]}


def inventory(t,g):
    n=list(g.channel_ids)
    total={}
    for j,k in enumerate(n):
        sl=slice(g.net.first[j],g.net.last[j]+1)
        volume=t.v[sl].sum()
        mass=t.c[sl]@t.v[sl]
        total[str(k)]=dict(volume=float(volume),mass=float(mass),ec=float(mass/volume) if volume>0. else None)
    assert min(t.c)>=0 and np.isfinite(t.c).all()
    return dict(reach=total,volume=float(t.v.sum()),mass=float(t.mass()),
                 concentration_sha=gr.fingerprint(t.c),node_sha=gr.fingerprint(t.cn),
                 volumes_sha=gr.fingerprint(t.v),pool_sha=gr.fingerprint(t.cp))


def run(c,a):
    assert a in MAP
    if c!="nov02":
        key="pre" if a.startswith("gcpre") else "through"
        assert gr.trace("nov02","gcpreback")["response"]["warm"]
        admission=json.loads((HERE/"nov02-warm-command.json").read_bytes())["admission"]
        assert admission[key]
    f=gr.simulate
    txt=inspect.getsource(f)
    if a.startswith("gcpre"):
        for old,new in [
           ("if warm or t>start:","if t<=start:"),
           ("active=t>start if not warm else np.ones(t.size,bool)","active=t<=start"),
           # After releasing the prelaunch override, this trajectory's own
           # natural feedback may differ from the untouched control.
           ('pre["applied"][~active]', 'natural[~active,-2:]')]:
            assert txt.count(old)==1
            txt=txt.replace(old,new)
    own={}
    exec(compile(txt,"<warm-commands>","exec"),f.__globals__,own)
    live=breach.initialize
    snapshots={}
    def record(cfg,g,w,t,*args):
        assert "before" not in snapshots
        snapshots["before"]=inventory(t,g)
        receipt=live(cfg,g,w,t,*args)
        snapshots["after"]=inventory(t,g)
        return receipt
    with patch.dict(gr.ARMS,MAP),patch.object(breach,"initialize",record):
        own["simulate"](c,a)
    assert "after" in snapshots
    x=gr.commands(c,a)
    d=gr.trace(c,a)
    m=d["response"]
    original=gr.commands(c,{"base":"gcbase","barct":"gcpair"}[m["receiver"]])
    delivered=x["applied"]
    earlier=x["time"]<=m["launch"]
    later=~earlier
    if a.startswith("gcpre"):
        np.testing.assert_array_equal(delivered[later],x["natural"][later,-2:])
    snapshots.update(scope="warm only" if a.startswith("gcpre") else "all",
                 changes_after_issue=np.sum((delivered[later]!=original["applied"][later]).any(axis=1)),
                 prelaunch=gr.fingerprint(delivered[earlier]))
    snapshots=json.loads(json.dumps(snapshots,default=lambda a:a.item()))
    if a in ("gclong","gcfrom"):
        other={"gclong":"gcpreback","gcfrom":"gcpresend"}[a]
        o=gr.trace(c,other)["inventories"]
        for key in ("prelaunch","before","after"):
            assert snapshots[key]==o[key]
        snapshots["identical_through"]=other
    if c=="nov02" and a=="gcpreback":
        failed=MC/(c+"-gcprehold-radial.npz")
        status=MC/(c+"-gcprehold.npz")
        with np.load(failed) as old,np.load(status) as former,np.load(MC/(c+"-"+a+".npz")) as fresh:
            for field in ("applied","time","natural"):
                np.testing.assert_array_equal(x[field],old[field])
            np.testing.assert_array_equal(fresh["y"],former["y"])
            changed=np.flatnonzero((old["applied"]!=original["applied"]).any(axis=1)&later)
            assert len(changed)==2
            snapshots.update(preflight=dict(commands=sha(failed),series=sha(status),
                   unchanged=True,minutes=((old["time"][changed]-m["launch"])/60.).tolist()))
    d.update(inventories=snapshots)
    save(c+"-"+a+"-trace.json",d)
    print(c,a,snapshots["changes_after_issue"],snapshots["before"]["mass"],snapshots["after"]["mass"])


def summary(c,mode):
    f=rr.compare
    txt=inspect.getsource(f)
    for old,new in [
        ('if full:arms+=["gclong","gcfrom"]',
         'if mode in ("joint","through"):arms+=["gclong","gcfrom"]\n    if mode in ("joint","pre"):arms+=["gcpreback","gcpresend"]'),
        ('("through","gclong","gcfrom")',
         '("through","gclong","gcfrom"),("pre","gcpreback","gcpresend")'),
        ('save(c+"-gate-response"+("-full" if full else "")+".json",digest)',
         'return digest,primary')]:
        assert txt.count(old)==1
        txt=txt.replace(old,new)
    namespace={}
    exec(compile(txt,"<warm-comparison>","exec"),dict(f.__globals__,mode=mode),namespace)
    digest,primary=namespace["compare"](c,True)
    admitted={}
    for key in ("pre","through"):
        if key not in primary["whole"]:continue
        admitted[key]=all(p["mse_change"]>0 and min(p[key].values())>=.5 for p in primary.values())
    digest["admission"]=admitted
    for band,x in primary.items():print(c,band,{k:x.get(k) for k in ("after","pre","through")})
    for a in MAP:
        if a not in digest["histories"]:continue
        d=gr.trace(c,a)
        assert "inventories" in d
        if mode=="joint" and a in ("gclong","gcfrom"):
            assert d["inventories"]["identical_through"]
    digest.update(sources={a:sha(HERE/(c+"-"+a+"-trace.json")) for a in digest["histories"]})
    digest["qualifies_post_only"]=digest.pop("qualifies")
    save(c+"-warm-command.json",digest)


if __name__=="__main__":
    if sys.argv[2] in ("joint","pre","through"):summary(*sys.argv[1:])
    else:run(*sys.argv[1:])
