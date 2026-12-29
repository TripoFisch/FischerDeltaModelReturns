"""Check the complete model map and independently verify the registered grid safeguards."""
from zipfile import ZipFile
import json

import numpy as np
from scipy.ndimage import label
from fdmr_plugins.flooded import ground
import shapely as sh

from revised_grid import IN,CH,load_footprint,vectors,outline,VARIANTS,AREA_MAX,KX,KY
from marsh import HERE,CASES,save,package,clock,sha
from datetime import datetime,timezone


def main():
    from map_survey import source
    _,at,utm=load_footprint()
    with ZipFile(IN/"extract.zip") as z:
        river=json.loads(z.read("geometry.json"))
    poly=outline(at,utm,json.loads((HERE/"design-location.json").read_bytes()))
    _,classes=source(poly)
    out={}
    for tag in VARIANTS:
        grid=json.loads((HERE/("grid-"+tag+".json")).read_bytes())
        bed=np.array(grid["bounds"]["shallow"]["bed"],float).reshape(grid["ny"],grid["nx"])
        keep=np.isfinite(bed)
        lower=np.array(grid["bounds"]["lower"]["bed"],float).reshape(keep.shape)
        assert np.array_equal(keep,np.isfinite(lower))
        assert (lower[keep]<=bed[keep]).all() and lower[keep].min()>=-.3048-1.e-12
        assert label(keep)[1]==1 and keep.sum()==grid["active"]
        dx=grid["dx"]
        assert keep.sum()*dx**2<=AREA_MAX
        j,i=np.where(keep)
        def points(a,b):
            return np.column_stack(utm.transform(grid["lon0"]+(i+a)*dx/KX,grid["lat0"]+(j+b)*dx/KY))
        box=sh.polygons(np.stack([points(0,0),points(0,1),points(1,1),points(1,0)],axis=1))
        area=sh.union_all(box)
        outside=area.difference(poly).area
        assert outside<1.e-5
        distances={}
        no_width={}
        for row,xy in zip(river["elements"],river["lines"],strict=True):
            if row["id"] in CH:
                continue
            reach=sh.LineString(list(zip(*utm.transform(*np.asarray(xy).T))))
            if "width_m" not in row:
                d=area.distance(reach)
                assert row["river"]=="cosumnes" and d>10000
                no_width[row["id"]]=d
                continue
            gap=area.distance(reach)-float(row["width_m"])/2
            if gap<1000:
                distances[row["id"]]=gap
            assert gap>10
        print(tag,"unmapped remaining offsets",distances)
        existing={}
        for c in CASES:
            when=datetime.fromtimestamp(clock(c)[0],timezone.utc).date()
            active={}
            for n,b in ground.load(package(c)/"region",on=when):
                q=sh.box(*utm.transform(b.lon0,b.lat0),*utm.transform(
                    b.lon0+b.nx*b.dx/KX,b.lat0+b.ny*b.dx/KY))
                active[n]=q.distance(area)
                assert active[n]>1000
            existing[c]=active
        other={k:area.intersection(g).area for k,g in classes.items()}
        out[tag]=dict(sha256=sha(HERE/("grid-"+tag+".json")),horizontal_m2=area.area,
                      active=keep.sum(),outside_m2=outside,active_map_m2=other,
                      remaining_axes_within_km=distances,other_blocks_m=existing,unprovided_width_axis_distance_m=no_width,
                      coarse_area_m2=keep.sum()*dx**2,
                      openings=grid["spots"],accept=grid["admit"],
                      static={k:{n:y for n,y in row.items() if n!="bed"}
                              for k,row in grid["bounds"].items()})
        print(tag,round(area.area),{k:round(v) for k,v in other.items()})
    save("grid-review.json",out)


if __name__=="__main__":
    main()
