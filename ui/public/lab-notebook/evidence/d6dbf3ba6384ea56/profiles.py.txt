"""Read only prior development windows and retain both instrument components."""
from zipfile import ZipFile
import numpy as np
import pandas as pd
from observation import checked, stamp
from usgs_read import clock, name
from acquire import RAW
from observed import layers
import fortnight


DAY=96
N=28*DAY


def read(z,site,starts):
    t=clock(z,site)
    use=np.zeros(len(t),bool)
    for issue in starts:
        use|=(t>=issue-28*1440)&(t<issue+14*1440)
    assert (t[use]<stamp("2023-01-01")).all() and (t[use]%15==0).all()
    for m in fortnight.SKIP:
        s=stamp(m+"-01")
        assert not (use&(t>=s)&(t<s+28*1440)).any()

    def part(field):
        with z.open(name(site,field)) as fp:
            rows=[line for i,line in enumerate(fp) if use[i]]
        assert len(rows)==use.sum()
        return np.loadtxt(rows,delimiter=",")

    h=np.loadtxt(z.open(name(site,"Ranges")),delimiter=",")
    d=part("Water Surface")
    v=-part("Along-Channel Velocity")
    w=part("Cross-Channel Velocity")
    assert (abs(np.diff(h)-.3)<1.e-6).all() and v.shape==w.shape==(len(d),len(h))
    ok=(d[:,None]>0)&(h<.85*d[:,None])&(abs(v)<6)&(abs(w)<6)
    return t[use],np.where(ok[:,:,None],np.stack([v,w],-1),np.nan)


def half(v):
    return np.stack([layers(v[:,:,j]) for j in range(2)],-1)


def valid(v):
    return np.isfinite(v).all((1,2))


def cases():
    checked("observed.zip")
    d=pd.read_csv("../projections/coverage.csv").query('status=="usable"').copy()
    assert len(d)==27 and not d.month.isin(fortnight.SKIP).any()
    d["issue"]=[stamp(m+"-15") for m in d.month]
    with ZipFile(RAW/"observed.zip") as z:
        for site,subset in d.groupby("site"):
            t,x=read(z,site,subset.issue)
            for row in subset.itertuples():
                grid=row.issue+15*np.arange(-N,14*DAY)
                use=(t>=grid[0])&(t<=grid[-1])
                v=np.full((len(grid),x.shape[1],2),np.nan)
                v[np.searchsorted(grid,t[use])]=x[use]
                train=v[:N,:,0]
                active=np.isfinite(train).any(1)
                b=np.flatnonzero(np.isfinite(train[active]).mean(0)>=.90)
                bins=max(np.split(b,np.flatnonzero(np.diff(b)>1)+1),key=len)
                assert bins[0]+1==row.first_bin and bins[-1]+1==row.last_bin and len(bins)>=5
                data=v[:,bins]
                counts=[valid(a).sum() for a in np.split(data,3)]
                assert counts==[row.early,row.late,row.actual]
                yield site,row.month,grid,data


def modes(v,k):
    # Cell-centred orthonormal cosine basis with the constant mode removed.
    n=v.shape[1]
    assert 0<=k<n
    C=np.sqrt(2./n)*np.cos((np.arange(n)[:,None]+.5)*np.arange(1,k+1)*np.pi/n)
    if k:
        assert abs(C.T@C-np.eye(k)).max()<1e-12 and abs(C.sum(0)).max()<1e-12
    mean=v.mean(1,keepdims=True)
    return mean+C@(C.T@(v-mean))


def code(v,c):
    return np.where((v[...,0]>=c)&(v[...,1]<=-c),1,
                    np.where((v[...,1]>=c)&(v[...,0]<=-c),-1,0))


def events(a,b):
    return dict(actual=(a!=0).sum(),hits=((a!=0)&(a==b)).sum(),
                false=((b!=0)&(a!=b)).sum(),wrong=((a!=0)&(a==-b)).sum())


def diagnostic():
    summary=[]
    for site,month,t,v in cases():
        y=v[N:][valid(v[N:])]
        x=half(y)
        mean=y.mean(1,keepdims=True)
        energy=((y-mean)**2).sum((1,2))
        for k in (0,1,2,4):
            z=modes(y,k)
            a=half(z)
            e=((z-mean)**2).sum((1,2))
            closure=abs(z.mean(1)-mean[:,0]).max()
            assert closure<1e-12 and (e-energy).max()<1e-12
            nz=energy>1.e-18
            fraction=e[nz]/energy[nz]
            for c in (1,2,4):
                summary.append(dict(site=site,month=month,n=len(y),bins=y.shape[1],modes=k,cm=c,
                           energy=energy.sum(),retained=e.sum(),positive=nz.sum(),closure=closure,
                           average=fraction.mean(),q05=np.quantile(fraction,.05),q95=np.quantile(fraction,.95),
                           axial=np.sqrt(np.mean((a[:,:,0]-x[:,:,0])**2)),
                           **events(code(x[:,:,0],c/100),code(a[:,:,0],c/100))))
    df=pd.DataFrame(summary)
    df.to_csv("measured.csv",index=False)


if __name__=="__main__":
    diagnostic()
