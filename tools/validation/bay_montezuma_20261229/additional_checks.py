"""Side checks on fixed operation and pressure trajectories. No feedback to the solver."""
import json
import sys

import numpy as np

import gate_scores as gs
from marsh import MC, HERE, CASES, clock, save, sha
from november_check import evidence, ARCHIVE
from beldon_check import names,sensitivity


def freeze(group,arms):
    out={}
    for c in CASES:
        rows=out[c]={}
        for a in arms:
            n=c+"-"+gs.actual(c,a)
            data=MC/(n+".npz")
            trace=json.loads((HERE/(n+"-trace.json")).read_bytes())
            r=json.loads((MC/(n+".json")).read_bytes())
            assert r["minimum"]>=0 and r["residual"]<1.e-6 and r["water_continuity"]<1.e-6
            assert trace["monitor_sha256"]==sha(MC/c/(n+"-monitor.npz"))
            rows[a]=dict(run=n,sha256=sha(data),monitor=trace["monitor_sha256"],
                         residual=r["residual"],continuity=r["water_continuity"],minimum=r["minimum"])
    save(group+"-saved.json",out)
    return out


def check(group,arms):
    saved=freeze(group,arms)
    t,sites,old,combined=evidence()
    hh=(t-clock("nov19")[0])/3600
    out=dict(source=sha(ARCHIVE),models=sha(HERE/(group+"-saved.json")),november={},beldon={})
    for c in CASES:
        obsfile=MC/(c+"-verification-324.npz")
        j=names(c)[1].index("BDL")
        with np.load(obsfile) as z:
            times=z["t"]
            hours=(times-clock(c)[0])/3600
            y=z["E"]
        predictions={}
        for a in arms:
            assert saved[c][a]["sha256"]==sha(MC/(saved[c][a]["run"]+".npz"))
            with gs.get(c,a) as r:
                np.testing.assert_array_equal(r["t"],times)
                predictions[a]=r["y"]
                assert np.isfinite(predictions[a]).all()
        bands=out["beldon"][c]=dict(source=sha(obsfile))
        for band,h in (("whole",0),("week2",168)):
            bands[band]={a:sensitivity(y,p[:,j],predictions["base"][:,j],hours>h) for a,p in predictions.items()}
        if c!="nov19":
            continue
        np.testing.assert_array_equal(t,times)
        for s in ("HUN","NSL","MSL","SSI","CSE"):
            j=sites.index(s)
            observed=combined[:,j]
            available=np.isfinite(old[:,j])
            periods=out["november"][s]={}
            for band,mask in (("whole",hh>0),("d3-5",(hh>48)&(hh<=120)),("d14",hh>312)):
                records=periods[band]={}
                for k,m in (("prior",mask&available),("added",mask&~available),("all",mask)):
                    row=records[k]={a:sensitivity(observed,r[:,j],predictions["base"][:,j],m)
                                    for a,r in predictions.items()}
                    assert row["base"]["n"]==(m&np.isfinite(observed)).sum()
                assert records["prior"]["base"]["n"]+records["added"]["base"]["n"]==records["all"]["base"]["n"]
    save(group+"-additional.json",out)


if __name__=="__main__":
    if sys.argv[1]=="season":
        import season_cases
        season_cases.install()
        check("season",["base","mode","issuegate",*season_cases.POLICY])
    else:
        raise ValueError(sys.argv[1])
