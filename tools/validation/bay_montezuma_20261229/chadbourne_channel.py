"""Force only 477 with its original endpoint levels. No fitted data or rule changes."""
import json
import sys
import numpy as np
import fdmr_py
from chadbourne_section import inspect,scaled
from marsh import HERE,MC,save,sha,clock,CASES

F=json.loads((HERE/"oct03-chtwin-trace.json").read_bytes())["fraction"]


def reach(sections,x,h,dt,tol,f):
    z=x["z_initial"]
    q=np.asarray(x["q_initial"])
    N=round(300/dt)
    times=np.arange(1,N*len(h)+1,dtype=float)/N
    levels=np.stack([np.interp(times,np.arange(len(h)+1),np.r_[start,series])
                     for start,series in zip(z,h.T)]).T
    np.testing.assert_array_equal(levels[N-1::N],h)
    flows=[]
    geometry=[]
    middle=[]
    for a in ([1.] if f is None else [1-f,f]):
        values=sections if a==1 else [scaled(s,a,0.) for s in sections]
        u,m,v=[tuple(np.asarray(k).tolist() for k in y) for y in values]
        geometry.append((0,1,x["length"],x["n"],[u,v]))
        middle.append([m])
        flows.append((z,(q*a).tolist()))
    stage=[(i,row.tolist()) for i,row in enumerate(levels.T)]
    sv=fdmr_py.SaintVenant(2,geometry,[],[],[],(z,flows,[]),dt,len(times),x["theta"],
             tol,stage,[],[],midpoints=middle)
    parts=np.empty(len(times),int)
    samples=np.empty((len(times)+1,len(geometry)*7))
    samples[0]=sv.points()
    for i in range(len(times)):
        parts[i]=sv.step([],[])
        samples[i+1]=sv.points()
    shape=samples.reshape(len(samples),len(geometry),7)
    assert np.isfinite(shape).all() and np.all(shape[:,:,6]>0)
    stage_error=np.max(abs(shape[1:,:,:2]-levels[:,None,:]))
    water=shape[:,:,6].sum(axis=1)
    flow=shape[:,:,2:4].sum(axis=1)
    weighted=flow[1:]*x["theta"]+(1-x["theta"])*flow[:-1]
    closure=abs(np.diff(water)-dt*(weighted[:,0]-weighted[:,1]))
    count=int((parts>1).sum())
    proof=dict(length=len(times),subdivided=count,maximum_parts=max(parts),
         stage_error=stage_error,low=water.min(),high=water.max(),
         max_flow=np.abs(flow).max(),net=dt*np.sum(weighted[:,1]),
         continuity=closure.sum()/(dt*np.abs(weighted).sum()) if not count else None,
         peak_closure=closure.max() if not count else None)
    if f is not None:
        proof.update(internal=np.abs(shape[:,1,2:4]-flow*f).max())
    return proof,flow,water


def difference(x,y):
    d=np.abs(x-y)
    if d.ndim==2:d=d.max(axis=1)
    return dict(peak=d.max(),mean=d.mean(),peak_fraction=d.max()/np.abs(y).max(),step=int(np.argmax(d)))


def main(c):
    assert c in CASES
    key=c+"-icurr"
    origin=HERE/(key+"-trace.json")
    proof=json.loads(origin.read_bytes())
    path=MC/(key+"-history.npz")
    assert proof["history"]==sha(path)
    x=proof["geometry"]
    with np.load(path) as data:
        z,q=data["heads"],data["raw"]
    assert len(z)==len(q)==proof["last"]
    sec,src=inspect("nov19" if c=="nov19" else "aug19")
    assert abs(x["length"]-src["length"])<1.e-6 and abs(x["n"]-src["n"])<1.e-6
    outcome={}
    for tol in (1.e-4,1.e-6,1.e-8):
        base=None
        for dt in (300,150,75):
            row=outcome[str(tol)+"/"+str(dt)]={}
            try:
                v,flow,vol=reach(sec,x,z,dt,tol,None)
            except (RuntimeError,ValueError) as e:
                row["error"]=str(e)[:240]
                continue
            stride=300//dt
            if dt==300:base=flow
            row.update(solo=v,regional=difference(flow[stride::stride],q))
            if base is not None:row.update(temporal=difference(flow[::stride],base))
            for k,f in {"direct":F,"switched":1-F,"half":.5,"dummy":.002}.items():
                try:
                    d,flo,water=reach(sec,x,z,dt,tol,f)
                    row[k]=dict(check=d,flow=difference(flo,flow),water=difference(water,vol))
                except (RuntimeError,ValueError) as e:
                    row[k]=dict(error=str(e)[:240])
            print(c,tol,dt,row["regional"]["peak_fraction"],
                 row["direct"].get("flow",{}).get("peak_fraction"),v["subdivided"])
    save(c+"-ichan.json",dict(source=sha(origin),raw=sha(path),cross_section=src,
                     geometry=x,outcome=outcome))


if __name__=="__main__":
    for case in sys.argv[1:]:main(case)
