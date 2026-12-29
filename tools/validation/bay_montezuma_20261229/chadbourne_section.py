"""Conservative competing parameterizations for a mapped parallel arm."""
from hashlib import sha256
import json
from math import sqrt
import numpy as np

from marsh import HERE,package,sha,save
from marsh_axis import FT,LEVELS

PHOTO=HERE/"chadbourne-photo.json"
PROFILE=HERE/"chadbourne-support.json"
TRACE=HERE/"chadbourne-paths.json"
SOURCE=HERE/"chadbourne-section.json"
G=9.80665
KINDS=("twin","short","banks","curve")


def inspect(c):
    import h5py
    p=package(c)/("run" if c=="aug19" else "20261119T1200Z-asof")/"output/hist_fc_mss.h5"
    def words(k):
        if isinstance(k,bytes):return k.decode().strip()
        return k.item()
    with h5py.File(p,"r") as d:
        data=d["hydro/input"]
        channels=data["channel"][:]
        j=list(channels["chan_no"]).index(477)
        _,L,n,const,a,b,_=channels[j]
        assert (a,b)==(390,388)
        ctrls={}
        for k,ids,cols in (("boundary_flow",("node",),("name","node")),
                   ("source_flow",("node",),("name","node","sign")),
                   ("gate",("from_identifier","to_node"),("name","from_obj","from_identifier","to_node")),
                   ("transfer",("from_identifier","to_identifier"),("name","from_identifier","to_identifier")),
                   ("output_channel",("chan_no",),("name","variable","distance")),
                   ("reservoir_connection",("node",),("res_name","node"))):
            targets={"477"} if k=="output_channel" else {"390","388","477"}
            ctrls[k]=[{f:words(q[f]) for f in cols} for q in data[k][:] if
                 any(str(words(q[m])) in targets for m in ids)]
        g=d["hydro/geometry"]
        pts=g["hydro_comp_point"][:]
        cp=np.sort(pts["distance"][pts["channel"]==j+1])*FT
        assert len(cp)==2 and cp[0]==0 and cp[-1]==L*FT
        tab=g["virtual_xsect"]
        rows=[]
        for i in range(0,len(tab),2400):
            portion=tab[i:i+2400]
            rows.append(portion[portion["chan_no"]==j+1])
        v=np.concatenate(rows)
        h=sha256(b"".join(v[field].tobytes() for field in v.dtype.names)).hexdigest()
        parts=[]
        for m in (1,2,3):
            r=v[v["vsecno"]==m]
            z=r["elevation"]*FT
            keep=np.r_[True,np.diff(z)>1.e-6]
            assert np.all(np.diff(z[keep])>1.e-6)
            parts.append((z[keep],np.maximum(0.,r["width"][keep])*FT,np.maximum(0.,r["wet_p"][keep])*FT))
    return parts,dict(up=a,down=b,length=L*FT,n=n,dispersion_ft2_s=const,points=cp.tolist(),
                section_sha256=h,source_rows=len(v),controls=ctrls)


def scaled(sec,f,bank):
    z,w,p=map(np.asarray,sec)
    assert 0<f<1 and 0<=bank<1
    return z,w*f,p*f+bank*(z-z[0])


def fields(sec,h):
    z,w,p=sec
    top=np.interp(h,z,w,left=0.)
    perimeter=np.interp(h,z,p,left=0.)
    q=np.maximum(0,np.minimum(h-z[:-1],np.diff(z)))
    area=np.sum(w[:-1]*q+.5*np.diff(w)*q*q/np.diff(z))
    return np.array([top,area,perimeter])


def cost(section,h,n):
    w,A,P=fields(section,h)
    assert min(w,A,P,n)>0
    return A*(A/P)**(2/3)/n


def split(radius,n,L,k,arm,short):
    # Match chosen extra head per unit squared speed in SI.
    friction=short/L if arm!="twin" else 1.
    excess=k*radius**(4/3)/(2*G*L) if arm=="curve" else 0.
    return sqrt(n*n*friction+excess)


def route_inputs():
    from bend_memory import response
    from chadbourne_lidar import locations,FT as FOOT
    p=locations()
    x=json.loads(PROFILE.read_bytes())
    assert x["wet_screen"]
    y=json.loads(PHOTO.read_bytes())
    a=np.asarray(y["native_axes"]["477"]["xy"])
    from shapely.geometry import LineString,Point
    from chadbourne_lidar import project
    axis=LineString(project(a))
    sides={}
    for key in ("north","south"):
        source=x["arms"][key]
        stats={}
        for lev in LEVELS:
            wm=source["levels"][str(lev)]["sections"]
            stats[str(lev)]=np.mean([m["median"] for m in wm.values()])
        width=stats["1.0"]
        seg=np.diff(p[key],axis=0)*FOOT
        ds=np.linalg.norm(seg,axis=1)
        t=seg/ds[:,None]
        at=np.r_[0.,np.cumsum(ds)]
        block=list(zip(at,at[1:],t))
        single=np.sum(np.diff(t,axis=0)**2,axis=1)
        memory=[response(block,f*width)[0] for f in (.5,1.,2.)]
        sides[key]=dict(length=at[-1],widths=stats,proxies=memory,spread=np.ptp(memory)/np.mean(memory),
                         dominant=max(single)/sum(single))
        np.testing.assert_allclose(at[-1],source["length"])
    cuts=[axis.project(Point(p["north"][i]))*FOOT for i in (0,-1)]
    return sides,cuts


def mids(parts,L):
    weights=np.array([.25,.50,.25])
    out={}
    for h in LEVELS:
        at=np.array([fields(sec,h) for sec in parts])
        out[str(h)]=dict(top=at[:,0].tolist(),area=at[:,1].tolist(),perimeter=at[:,2].tolist(),
                 prism_m3=L*(at[:,1]@weights))
    return out

def simulate(sec,L,n,routes,share,arm):
    variants=[]
    old=np.unique(np.concatenate([p[0] for p in sec]+[np.array(LEVELS)]))
    normals=np.array([[fields(s,h) for h in old] for s in sec])
    total=np.zeros_like(normals)
    combined=np.zeros((3,len(LEVELS)))
    ref=np.array([[cost(q,h,n) for h in LEVELS] for q in sec])
    for key,f in (("north",1-share),("south",share)):
        length=routes[key]["length"]
        d=L-routes["north"]["length"]+length
        bank=length/L if arm=="banks" else 0.
        sections=[scaled(k,f,bank) for k in sec]
        trial=np.array([[fields(s,h) for h in old] for s in sections])
        assert np.all(trial>=0.) and np.all(trial[:,:,0][normals[:,:,0]>0]>0)
        total+=trial
        _,A,P=fields(sections[1],1.)
        val=split(A/P,n,L,routes[key]["proxies"][1],arm,d)
        assert val>0
        K=np.array([[cost(q,h,val) for h in LEVELS] for q in sections])
        combined+=K
        variants.append(dict(path=key,share=f,bank=bank,dynamic_n=val,friction_length=d if arm!="twin" else L,
                             conveyance=K.tolist()))
    area=np.max(abs(total[:,:,1]-normals[:,:,1]))/np.max(normals[:,:,1])
    width=np.max(abs(total[:,:,0]-normals[:,:,0]))/np.max(normals[:,:,0])
    weights=np.array([.25,.50,.25])
    new_volume=L*(weights@total[:,:,1])
    old_volume=L*(weights@normals[:,:,1])
    volume=np.max(abs(new_volume-old_volume))/np.max(old_volume)
    assert max(width,area,volume)<1.e-12
    if arm=="twin":np.testing.assert_allclose(ref,combined,rtol=1.e-12)
    return dict(arms=variants,area_error=area,width_error=width,volume_error=volume,
          conveyance_ratio=(combined/ref).tolist())


def main():
    routes,cuts=route_inputs()
    base,meta=inspect("aug19")
    later,other=inspect("nov19")
    assert meta["section_sha256"]==other["section_sha256"]
    for key in ("length","up","down","n"):assert meta[key]==other[key]
    L,n=meta["length"],meta["n"]
    data=mids(base,L)
    assert cuts[0]<.5*L<cuts[1]
    compare={}
    for h in LEVELS:
        a,b=[r["widths"][str(h)] for r in routes.values()]
        f=b/(a+b)
        w=data[str(h)]["top"][1]
        compare[str(h)]=dict(north=a,south=b,total=a+b,existing_midpoint=w,south_fraction=f,
                 relative_width_error=w/(a+b)-1.,
                 tests={k:simulate(base,L,n,routes,f,k) for k in KINDS})
    geometry=all(abs(z["relative_width_error"])<.25 for z in compare.values())
    obstacles=any(any(x["controls"][k] for k in ("gate","output_channel","reservoir_connection"))
                  for x in (meta,other))
    turns=all(r["dominant"]<.5 and r["spread"]<.25 for r in routes.values())
    decision=dict(three_level_geometry=geometry,unresolved_control=bool(obstacles),
                  bend_support=bool(turns),extra_banks_verified=False)
    save(SOURCE.name,dict(august=meta,november=other,routes=routes,cuts=cuts,
             sections=data,compare=compare,screen=decision,
             input={k.name:sha(k) for k in (PHOTO,PROFILE,TRACE)}))
    print("Section",data)
    print("Source",meta,other["controls"])
    print("Response",routes)
    print(cuts,decision)


if __name__=="__main__":main()
