"""Clock and datum checks plus a first comparison on the actual threshold site."""
from itertools import groupby
import json
from unittest.mock import patch
import sys

import numpy as np
import discovery_check
from tp_hydro_sources import ROOT
from marsh import HERE,MC,CASES,clock,save,sha
from discovery_gauges import alignment

STATIONS=("TPP","TPS","TPI")
DATES={"whole":(0,336),"five":(0,120),"week2":(168,336)}


def support(c,requests):
    meta={}
    records={}
    for site in STATIONS:
        with patch.object(discovery_check,"ROOT",ROOT):
            t,y,j=discovery_check.read(site,c,"json",requests)
            u,x,v=discovery_check.read(site,c,"csv",requests)
        np.testing.assert_array_equal(t,u)
        ok=np.isfinite(y+x)
        assert ok.sum()>=400
        diff=np.max(abs(y[ok]-x[ok]))
        assert diff<.0001
        z=np.where(ok,y,np.nan)
        lengths=np.array([sum(1 for _ in members) for value,members in groupby(z)])
        first=np.r_[0,np.cumsum(lengths)[:-1]]
        withheld=[]
        for i,n in zip(first,lengths):
            if np.isfinite(z[i]) and n>=48:
                z[i:i+n]=np.nan
                withheld.append([int(t[i]),int(n)])
        live=np.isfinite(z)
        gaps=max([sum(1 for _ in seq) for bit,seq in groupby(live) if not bit] or [0])
        repeated=max([sum(1 for _ in seq) for val,seq in groupby(z) if np.isfinite(val)] or [0])
        leaps=np.abs(np.diff(z))
        steps=np.diff(np.unique(z[live]))
        print(c,site,"n",live.sum(),"range",np.nanmin(z),np.nanmax(z),"repeat",repeated,
              "stuck",withheld[:3],"jump",np.nanmax(leaps))
        assert live.sum()>=400 and np.ptp(t[live])>=2*86400
        meta[site]=dict(json=j,csv=v,pairs=live.sum(),missing=(~live).sum(),max_gap=gaps,
           unsupported=np.sum(np.isfinite(x)!=np.isfinite(y)),held=withheld,
           max_difference=diff,longest_repeat=repeated,smallest_increment=steps[steps>1.e-8].min(),
           mean=np.nanmean(z),sd=np.nanstd(z),minimum=np.nanmin(z),maximum=np.nanmax(z),
           jumps_1ft=np.sum(leaps>1),peak_jump=np.nanmax(leaps),peak_end=t[1+np.nanargmax(leaps)])
        records[site]=z
    path=ROOT/(c+"-checked.npz")
    np.savez(path,t=t,**records)
    return dict(gauges=meta,sha256=sha(path))


def main():
    requests=json.loads((HERE/"tp-hydro-gauges.json").read_bytes())
    for c in CASES:
        for site in STATIONS:
            for fmt in ("json","csv"):
                requests[c+"-"+site+"."+fmt]["utc"]=clock(c)
    by_case={c:support(c,requests) for c in CASES}
    save("tp-hydro-screen.json",by_case)


if __name__=="__main__":main()
