"""Extract true hydraulic cross section widths before examining mapped bank widths."""
import h5py
import numpy as np
from marsh import CASES,HERE,save,package,sha
from flow_truth import channels

ROUTE=(474,476,479,480,481,469)
LEVELS=(.5,1.,1.5)


def profile(c):
    path=package(c)/("run" if c!="nov19" else "20261119T1200Z-asof")/"output/hist_fc_mss.h5"
    geo=channels()
    with h5py.File(path) as f:
        rows=f["hydro/input/channel"][:]
        lookup={int(v["chan_no"]):i+1 for i,v in enumerate(rows)}
        sec=f["hydro/geometry/virtual_xsect"]
        points=f["hydro/geometry/hydro_comp_point"][:]
        chosen={k:[] for k in ROUTE}
        for first in range(0,len(sec),1800):
            z=sec[first:first+1800]
            for k in ROUTE:
                which=z["chan_no"]==lookup[k]
                if which.any():chosen[k].append(z[which].copy())
        location={}
        for k in ROUTE:
            model=geo[k][0]
            r=rows[lookup[k]-1]
            d=np.sort(points[points["channel"]==lookup[k]]["distance"]*.3048)
            assert d[0]==0 and abs(d[-1]-r["length"]*.3048)<1e-4
            assert r["upnode"]==model["up"] and r["downnode"]==model["down"]
            assert abs(d[-1]-model["end_m"])<1e-5
            sec=np.concatenate(chosen[k])
            ws=[]
            for j in sorted(set(sec["vsecno"])):
                v=sec[sec["vsecno"]==j]
                ws.append([np.interp(h,v["elevation"]*.3048,v["width"]*.3048) for h in LEVELS])
            assert len(ws)==2*len(d)-1
            x=np.interp(np.arange(len(ws)),np.arange(len(d))*2,d)
            location[k]=dict(up=model["up"],down=model["down"],reference_width=model["width_m"],
                             hydraulic_m=x.tolist(),width_m=ws)
            print(c,k,len(ws),np.round(np.mean(ws,axis=0),2))
        return location


if __name__=="__main__":
    one=profile("aug19")
    two=profile("nov19")
    assert one==two
    assert all(package(c)==package("aug19") for c in CASES[:-1])
    save("west-transects.json",dict(first_five_equal_to_last=True,levels_m=LEVELS,stations=one))
