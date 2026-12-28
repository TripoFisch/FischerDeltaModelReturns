"""Two local variations on the pre-registered Feather reservoir chain."""
import sys
from pathlib import Path
import json
import numpy as np

HERE=Path(__file__).resolve().parent
REF=HERE.parent/"bay_feather_storage_20261227"
sys.path.insert(0,str(REF))
import routing as r
from routing import n, H, DT, ORIGIN

KEYS=(*r.KEYS,"differential","joined")


def differential(geometry,means,stages):
    x,_,length,fit=geometry
    def storage(part,station,q):
        f=fit[station]
        return r.reservoir.storage_time(length[part],f,f,q)
    mid=storage("feather_bear_to_sacramento","gridley_historical",means[n.L]+means[n.R])
    return {n.L:[storage("feather_fsb_to_bear","gridley_historical",means[n.L]),mid,stages[n.L][2]],
            n.R:[storage("bear_gauge_to_feather","bear",means[n.R]),mid,stages[n.R][2]]}


def join(past,t,site,grid,ks):
    """Move only the flow at upstream distances. Then disperse through shared storage."""
    from fdmr_plugins.river_routing.causal import delayed
    q=past[site]
    assert q[-1,0]==t and np.all(q[:,0]<=t)
    targets=np.minimum(grid,t+ks[0])
    forced=delayed(*q.T,targets,ks[0],DT)
    forced[grid>=t+ks[0]]=q[-1,1]
    inputs=np.c_[forced,np.zeros(len(grid))]
    data,checks=r.reservoir.cascade(grid,inputs,ks[1:])
    return data[:,-1],checks["max_exterior_interval_conservation_error_m3"]


def chunk(period,index,total):
    raw,geometry=n.inputs()
    source=raw[period]
    saved=json.loads((REF/"matched.json").read_bytes())["sha256"]
    old=REF/f"storage-{period}-{index}.npz"
    assert n.digest(old)==saved[old.name]
    with np.load(old,allow_pickle=False) as f:
        issues=f["issues"]
        rows=f["rows"]
    first,last=n.BOUNDS[period]
    expected=[t for t in range(first+7*24*H,last,6*H) if t+H<=last][index::total]
    np.testing.assert_array_equal(issues,expected)
    output=[]
    checks=[]
    for t in issues:
        past,means=n.history(source,t)
        lag,_=n.times(geometry,means)
        block=rows[rows[:,0]==t]
        if n.L not in lag or n.R not in lag:
            assert not len(block)
            continue
        h=np.arange(1,1+min(336,(last-t)//H))
        np.testing.assert_array_equal(block[:,1],h)
        np.testing.assert_array_equal(block[:,3],n.signals.observe(source[n.V],t+h*H))
        first=n.verona(past,t,h*H,lag)
        for i,k in enumerate(("wilkins","all"),5):
            np.testing.assert_allclose(block[:,i],past[n.V][-1,1]+first[k],atol=1e-8,rtol=0,equal_nan=True)
        grid=t+np.arange(-ORIGIN,4*h[-1]+1)*DT
        central=r.paths(geometry,means,lag)
        shape=differential(geometry,means,central)
        predictions=[]
        maximum=0.
        for func,config in ((r.fixed,shape),(join,central)):
            trial=block[:,5].copy()
            for site,ks in config.items():
                values,residual=func(past,t,site,grid,ks)
                maximum=max(maximum,residual)
                trial+=values[ORIGIN+4*h]-values[ORIGIN]
            predictions.append(trial)
        output.append(np.column_stack(predictions))
        checks.append([t,maximum,*[sum(shape[s])/sum(central[s]) for s in (n.L,n.R)]])
    new=np.vstack(output)
    assert len(new)==len(rows)
    path=Path(f"feather-{period}-{index}.npz")
    assert not path.exists()
    np.savez_compressed(path,trial=new,checks=np.asarray(checks),source=n.digest(old))


if __name__=="__main__":
    chunk(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
