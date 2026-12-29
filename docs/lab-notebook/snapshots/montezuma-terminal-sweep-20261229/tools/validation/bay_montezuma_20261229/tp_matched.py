"""Hold transport subdivision fixed, without changing the water, tracer or observation operators."""
from contextlib import contextmanager
import gc
import inspect
import json
from pathlib import Path
import sys
import textwrap
from unittest.mock import patch
import numpy as np

import fdmr_plugins.transport as transport
import tp_resolution as solve
import tp_operator as op
from marsh import HERE,MC,clock,sha,save
from node197_geometry import normalize


@contextmanager
def matching(need,used,force):
    # Preserve the water-driven rule verbatim, then permit only upward overrides.
    fn=transport.Transport._advance
    old="self.substeps = max(self.substeps, s)"
    code=textwrap.dedent(inspect.getsource(fn))
    assert code.count(old)==1
    def choose(s):
        minimum=int(s)
        need.append(minimum)
        result=max(minimum,int(force[len(used)])) if force is not None else minimum
        used.append(result)
        return result
    env={**vars(transport),"choose":choose}
    exec(compile(code.replace(old,"s = choose(s)\n    "+old),"<record-substeps>","exec"),env)
    run=inspect.getsource(solve.run)
    # A coarser clock is checked against its own reference only when not
    # overridden. A matched-clock result is a new run, not that reference.
    condition='assert q["valid"] and (f>1 or q["control_ok"])'
    assert run.count(condition)==1
    changed={}
    exec(compile(run.replace(condition,'assert q["valid"]'),"<forced-count-run>","exec"),
         vars(solve),changed)
    with patch.object(transport.Transport,"_advance",env["_advance"]),patch.dict(
             solve.RATIO,{"kfine":10,"kmatch":1}):
        yield changed["run"]


def record(c,a):
    r=HERE/(c+"-"+a+"-trace.json")
    file=MC/(c+"-"+a+".npz")
    meta=json.loads(r.read_bytes())
    assert meta["valid"] and sha(file)==meta["clock"]
    with np.load(file) as data:rows={k:data[k] for k in data.files}
    return rows,meta,sha(r)


def parts(case,a):
    schedule=MC/(case+"-"+a+"-steps.npz")
    receipt=HERE/(case+"-"+a+"-steps.json")
    if receipt.exists():
        assert sha(schedule)==json.loads(receipt.read_bytes())["file"]
        with np.load(schedule) as s:return s["used"]
    force=None if a=="kfine" else parts(case,"kfine")
    used=[]
    need=[]
    with matching(need,used,force) as driver:
        driver(case,a)
    gc.collect()
    x,meta,key=record(case,a)
    previous="tj10" if a=="kfine" else "tjbase"
    y,prior,source=record(case,previous)
    assert prior["history"]==meta["history"]
    both={k:bool(np.array_equal(x[k],y[k])) for k in x}
    if a=="kfine":assert all(both.values())
    else:
        assert prior["control_ok"] and len(used)==len(force)
        np.testing.assert_array_equal(used,force)
    assert len(used)==len(need) and max(used)==meta["steps"]
    used=np.array(used,dtype=int)
    need=np.array(need,dtype=int)
    np.savez_compressed(schedule,used=used,need=need)
    save(receipt.name,normalize(dict(file=sha(schedule),run=key,previous=source,same=both,
            records=len(used),reservations=int((used>need).sum()),extra=(used-need).sum(),
            used=used.sum(),original=need.sum(),maximum=used.max(),
            histogram=np.bincount(used),requires=np.bincount(need))))
    return used


def statistic(old,matched,fine):
    d=fine-old
    a=matched-old
    b=fine-matched
    den=np.sum(d*d)
    out=dict(total_peak=np.abs(d).max(),clock_peak=np.abs(a).max(),remaining_peak=np.abs(b).max(),
             total_ss=den,clock_ss=np.sum(a*a),remaining_ss=np.sum(b*b))
    if out["total_peak"]>1.e-5:
        out.update(clock_ss_fraction=out["clock_ss"]/den,remaining_ss_fraction=out["remaining_ss"]/den)
    return out


def compare(c):
    used=parts(c,"kmatch")
    arms=("tjbase","kmatch","kfine")
    packs=[record(c,a) for a in arms]
    y=[v[0]["y"] for v in packs]
    w=[v[0]["west"] for v in packs]
    j=packs[0][1]["target"]
    assert all(v[1]["target"]==j for v in packs)
    start,end=clock(c)
    t=packs[0][0]["t"]
    assert (t[0],t[-1])==(start+900,end)
    with np.load(op.PRIOR/(c+"-observed.npz")) as d:
        np.testing.assert_array_equal(t,d["t"])
        names=d["names"].tolist()
        actual=d["actual"]
        hold=d["hold"]
    result=dict(target=statistic(*(m[:,j] for m in y)),west=statistic(*w),
                other=statistic(*(np.delete(m,j,axis=1) for m in y)),
                by_site={name:statistic(*(m[:,k] for m in y)) for k,name in enumerate(names)},
                date=c,hashes=[v[2] for v in packs],used=used.sum(),
                required=sha(HERE/(c+"-kmatch-steps.json")))
    h=(t-start)/3600.
    result["bands"]={}
    for label,(lo,hi) in op.WINDOWS.items():
        rows={}
        for k,name in enumerate(names):
            m=(h>lo)&(h<=hi)&np.isfinite(actual[:,k])
            if m.sum()<24:continue
            scores={a:op.rmse(v[m,k]-actual[m,k]) for a,v in zip(arms,y)}
            if np.isfinite(hold[k]):scores["hold"]=op.rmse(hold[k]-actual[m,k])
            rows[name]=scores
        if rows:result["bands"][label]=rows
    print(c,"target",result["target"],"other",result["other"],flush=True)
    save(c+"-kclock.json",normalize(result))


def review(cases):
    data={c:json.loads((HERE/(c+"-kclock.json")).read_bytes()) for c in cases}
    rows=[r for c,q in data.items() for r in q["bands"]["whole"].values()]
    table={}
    for a in ("tjbase","kmatch","kfine"):
        bad=[[c,band,k,x[a]/x["tjbase"]-1.] for c,q in data.items()
                 for band,t in q["bands"].items() for k,x in t.items() if x[a]>1.05*x["tjbase"]]
        table[a]=dict(whole=np.mean([r[a] for r in rows]),records=len(rows),
                 hold=sum("hold" in r and r[a]<r["hold"] for r in rows),
                 comparison=sum("hold" in r for r in rows),vetoes=bad)
    save("tp-clock-results.json",normalize(dict(table=table,experiments={
            c:{k:q[k] for k in ("target","west","other","used")} for c,q in data.items()},
            individual={c:sha(HERE/(c+"-kclock.json")) for c in data})))


if __name__=="__main__":
    if sys.argv[1]=="review":review(sys.argv[2:])
    else:compare(sys.argv[1])
