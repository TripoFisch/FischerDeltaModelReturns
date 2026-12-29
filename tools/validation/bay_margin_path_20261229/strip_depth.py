"""Convert surveyed waterline curves to a two-speed moment closure."""
from pathlib import Path
import json
import hashlib
import numpy as np
from admittance import area_at, package, readnet

IDS = (205,206,213,297)


def moment(z, width, level, exponent):
    # A linear widening between successive contours contributes a uniform
    # distribution of bed heights. The level valley floor supplies the rest.
    h = np.maximum(level[:,None]-z[None,:],0.)
    dm = -np.diff(h**(exponent+1),axis=1)/(exponent+1)
    return width[0]*h[:,0]**exponent + dm@(np.diff(width)/np.diff(z))


def profile(sec,area):
    z, width = (np.asarray(x,dtype=float) for x in sec[:2])
    assert np.diff(z).min()>0 and width.min()>=0
    if (np.diff(width)<0.).any():
        return "narrow"
    if area[0]<=0 or area[-1]>area_at(sec,z)[-1]:
        return "outside"
    lo = np.full(len(area),z[0])
    hi = np.full(len(area),z[-1])
    for _ in range(54):
        mid = .5*(lo+hi)
        le = area_at(sec,mid)<area
        lo[le]=mid[le]
        hi[~le]=mid[~le]
    level=.5*(lo+hi)
    m1=moment(z,width,level,1.)
    np.testing.assert_allclose(m1,area,rtol=1.e-10)
    ratio=moment(z,width,level,5/3)**2/(m1*moment(z,width,level,7/3))
    assert ratio.max()<=1.+1.e-10 and ratio.min()>0
    return np.maximum(1.-ratio,0.)


def calculate(c,w,g,i,shapes):
    folder=package(c)/("20261119T1200Z-asof" if c=="nov19" else "run")
    survey,_=readnet(folder/"output/hist_fc_mss.h5",100,4)
    curves={}
    records={}
    for uid in IDS:
        a=g.channel_ids.index(uid)
        assert uid==survey.channel_ids[a]
        _,_,length,rough,sections=survey.channels[a]
        assert abs(length-g.net.length[a])<1.e-7 and rough>0
        v=w.volume[i-299:i+1,a].astype(float)
        x=np.linspace(v.min(),v.max(),257)
        s=shapes[uid]
        info=dict(sections=len(sections),used=0,narrow=0,outside=0,
                  rough=rough,length=length,depth=s["depth"],width=s["width"],
                  low=x[0],mean=v.mean(),high=x[-1])
        records[str(uid)]=info
        ff=[]
        pp=[]
        for sec in sections:
            value=profile(sec,x/length)
            if isinstance(value,str):
                info[value]+=1
                continue
            info["used"]+=1
            ff.append(value)
            pp.append(np.interp(v/length,area_at(sec,np.asarray(sec[0])),sec[2]))
        if not ff:
            continue
        f=np.median(ff,axis=0)
        radius=(v/length/np.median(pp,axis=0)).mean()
        assert radius>0 and np.isfinite(radius)
        err=abs(f-np.interp(x,x[::2],f[::2]))
        check=hashlib.sha256(np.column_stack([x,f]).astype("<f8").tobytes()).hexdigest()
        info.update(fraction_low=f[0],fraction_high=f[-1],fraction=np.interp(v.mean(),x,f),
                    radius=radius,grid_gap=err.max(),checksum=check)
        curves[uid]=(x,f,info)
    file=Path(c+"-depth.json")
    data=json.dumps(records,allow_nan=False,default=lambda x:x.item(),separators=(",",":"))+"\n"
    if file.exists():
        assert file.read_bytes()==data.encode()
    else:
        file.write_bytes(data.encode())
    return curves


def inventory(curve,volumes,law):
    x,f,info=curve
    if law=="depth_3":
        return volumes*info["fraction"]
    full=volumes*np.interp(volumes,x,f)
    if law=="depth_2":
        return np.maximum(full-x[0]*f[0],0.)
    return full


def diffusion(w,g,a,i,last,curve,law):
    n=last-i+1
    if law.startswith("depth") or curve is None:
        return np.zeros(n)
    s=curve[2]
    u=abs(w.flow[i:last+1,a].astype(float).mean(axis=1))*s["length"]/w.volume[i:last+1,a]
    shear=np.sqrt(9.80665)*s["rough"]*u/s["radius"]**(1./6.)
    K=.15*s["depth"]*shear
    exponent=(4. if law=="shear_2" else 1.)*np.pi**2*K/s["width"]**2
    return -np.expm1(-g.dt*exponent)
