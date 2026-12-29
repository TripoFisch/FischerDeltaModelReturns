"""Independent low-bed support. Never use a missing sounding as an elevation."""
import json
import numpy as np
import shapely as sh

from axis_profile import records,shapes,draw
from tp_hydro_sources import HERE,ROOT,save,sha


def source(name):
    return json.loads((HERE/name).read_bytes())


def raw(key,files):
    pending=key+".json"
    rows=[]
    n=1
    while True:
        path=ROOT/pending
        assert sha(path)==files[pending]["sha256"]
        d=json.loads(path.read_bytes())
        assert d["spatialReference"]["wkid"]==26910 and d["hasZ"]
        for x in d["features"]:
            a=x["attributes"]
            b=x["geometry"]
            rows.append((a["OBJECTID"],b["x"],b["y"],a["Z"],b["z"]))
        if not d.get("exceededTransferLimit"):break
        pending=key+"-more"+str(n)+".json"
        n+=1
    if not rows:return np.empty((0,5))
    values=np.asarray(rows,dtype=float)
    assert np.isfinite(values).all() and (np.diff(values[:,0])>0).all()
    return values


def profiles(x,p,r,w):
    xy=sh.points(x[:,1:3])
    at=sh.line_locate_point(r,xy)
    center=sh.line_locate_point(r,sh.Point(p["center_m"]))
    mid=sh.get_coordinates(sh.line_interpolate_point(r,at))
    delta=x[:,1:3]-mid
    b=sh.get_coordinates(sh.line_interpolate_point(r,np.minimum(r.length,at+2.)))
    a=sh.get_coordinates(sh.line_interpolate_point(r,np.maximum(0.,at-2.)))
    sign=(b[:,0]-a[:,0])*delta[:,1]-(b[:,1]-a[:,1])*delta[:,0]
    width=sh.distance(r,xy)
    mask=(np.abs(at-center)<=40)&(width<=max(.75*w,20.))&(at>0.)&(at<r.length)
    n=mask.sum()
    out=dict(selected=n,bins=[],center=center,distance=r.distance(sh.Point(p["center_m"])))
    if not n:return out
    positions=at[mask]-center
    sides=width[mask]*np.sign(sign[mask])
    z=x[mask,3]
    y=x[mask,4]
    for k in range(-4,4):
        keys=(positions>=10*k)&(positions<10*(k+1))
        if not keys.any():continue
        left,right=sides[keys].min(),sides[keys].max()
        count=len(np.unique(x[mask][keys,1:3],axis=0))
        valid=count>=8 and right-left>=.5*w and left<0<right
        out["bins"].append(dict(start_m=10*k,n=int(keys.sum()),locations=count,valid=bool(valid),
              left=left,right=right,low_10=np.quantile(z[keys],.1),minimum=np.min(z[keys]),
              geometry_10=np.quantile(y[keys],.1),difference=np.max(abs(y[keys]-z[keys]))))
    legal=[e for e in out["bins"] if e["valid"]]
    out.update(raw_10=np.quantile(z,.1),min_all=z.min(),max_all=z.max(),valid_bins=len(legal))
    if legal:out.update(bottom_10=np.median([v["low_10"] for v in legal]),
                       minimum=min(v["minimum"] for v in legal),
                       geometry_10=np.median([v["geometry_10"] for v in legal]))
    return out


def main():
    files={}
    inputs=["tp-bathy-"+n+".json" for n in ("small","more","pages1","pages2","fields")]
    for name in inputs:files.update(source(name))
    data=source("tp-bathy-sites.json")
    maps=records()
    g=shapes()
    result={}
    assembled={}
    points={}
    for k,p in data["points"].items():
        j=p["channel"]
        width=maps[j][0]["width_m"]
        target=result[k]={}
        spec,axes=draw(j,maps,*g)
        for layer in (57,29,25):
            key="point-"+str(layer)+"-"+k
            if key+".json" not in files:continue
            values=raw(key,files)
            item=target[layer]=dict(rows=len(values))
            if not len(values):continue
            shift=values[:,4]-values[:,3]
            sections={a:profiles(values,p,r,width) for a,r in axes.items() if a in ("native","reduced")}
            item.update(offset=[shift.min(),np.median(shift),shift.max()],axes=sections,
                  duplicate_locations=len(values)-len(np.unique(values[:,1:3],axis=0)))
            keep=assembled.setdefault(layer,{})
            for q in values:
                oid=int(q[0])
                old=keep.setdefault(oid,q)
                np.testing.assert_allclose(old,q,rtol=0.,atol=1.e-8)
            p0=sections["native"]
            print(k,layer,len(values),p0.get("valid_bins"),round(p0.get("bottom_10",99.),2),
                  round(p0.get("geometry_10",99.),2),round(p0.get("raw_10",99.),2),
                  round(np.median(shift),2),sections.get("reduced",{}).get("valid_bins"))
    for k,m in assembled.items():
        a=np.array(list(m.values()))
        dz=a[:,4]-a[:,3]
        print("Unique",k,len(a),"disagreement",(abs(dz)>.01).sum(),np.quantile(dz,[.1,.5,.9]))
        points[k]=dict(unique=len(a),difference_over_001=(abs(dz)>.01).sum(),
                       geometry_minus_attr=[dz.min(),np.median(dz),dz.max()])
    save("tp-bathy-check.json",dict(receipts={k:sha(HERE/k) for k in inputs},
         unique=points,measurements=result))


if __name__=="__main__":main()
