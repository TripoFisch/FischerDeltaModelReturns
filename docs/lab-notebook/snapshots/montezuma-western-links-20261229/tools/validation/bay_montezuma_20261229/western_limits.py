"""Locate where access tests first fail under high-water and uncertainty checks."""
import json
import numpy as np
from rasterio.features import rasterize
from scipy.ndimage import label,binary_erosion
from shapely import Point
from shapely.geometry import mapping
import rasterio
from pyproj import Transformer
from western_corridor import prepare,FT,RES
from marsh import HERE,save


def section(k,high,margin):
    with rasterio.Env(GDAL_CACHEMAX=4194304):
        s,line,z,xy,info=prepare(k)
        mask=lambda g:rasterize([(mapping(g),1)],out_shape=z.shape,transform=xy,dtype="uint8").astype(bool)
        r=max(35.,s["width_m"])/FT
        begin=np.where(mask(Point(line.coords[0]).buffer(r)))
        end=np.where(mask(Point(line.coords[-1]).buffer(r)))
        q=(z<high)&mask(line.buffer(75/FT))
        if margin:
            d=np.arange(-5,6)*FT*RES
            disk=d[:,None]**2+d[None,:]**2<=margin**2
            q=binary_erosion(q,structure=disk)
        cc,_=label(q)
        left=set(cc[begin])-{0}
        right=set(cc[end])-{0}
        assert (left&right)==set()
        result=dict(channel=k,water=high,narrowing=margin)
        for first in (True,False):
            groups=left if first else right
            choices=[]
            for index in sorted(groups):
                rr,cols=np.where(cc==index)
                # Furthest connected cell along the reach. Restrict the point
                # search to the boundary of the region via an erosion.
                if not len(rr):continue
                q=cc==index
                y,x=np.where(q&~binary_erosion(q))
                target=[]
                for i,j in zip(y,x):
                    pt=xy*(j+.5,i+.5)
                    u=line.project(Point(pt))*FT
                    target.append((u,pt))
                a=max(target) if first else min(target)
                choices.append((len(rr),a))
            if not choices:continue
            n,(distance,p)=max(choices)
            key="from_start" if first else "from_end"
            ll=Transformer.from_crs(6418,4326,always_xy=True).transform(*p)
            result[key]=dict(pixels=n,station_m=distance,xy_ft=list(p),lonlat=list(ll))
        print(k,high,margin,[(key,round(r["station_m"]),list(map(round,r["xy_ft"]))) for key,r in result.items() if isinstance(r,dict)])
        return result


if __name__=="__main__":
    save("western-limits.json",[section(*a) for a in ((476,1.5,2),(479,1.5,4),(479,1.,0))])
