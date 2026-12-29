"""Rebuild the cycle analysis without access to individual observations."""
import math

WINDOWS={"tide":(0,100),"offset":(50,100),"day":(0,96)}
PAIRS=("DGL_GLE","ORX_DGL","GLE_GLC")


def group(items):
    terms={k:{q:sum(v[k][q] for v in items.values()) for q in ("fixed","slow","fast","total")}
           for k in ("shared","difference")}
    n=sum(v["shared"]["n"] for v in items.values())
    assert n>0
    s=terms["shared"]
    d=terms["difference"]
    total=s["total"]+d["total"]
    energy=s["fixed"]+s["slow"]
    fast=s["fast"]+d["fast"]
    return dict(n=n,starts=len(items),blocks=sum(v["shared"]["blocks"] for v in items.values()),
                total=total,period=s["fixed"]/total,drift=s["slow"]/total,
                common_level=energy/total,level_in_common=energy/s["total"],
                common_in_fast=s["fast"]/fast,fast=fast/total,
                difference_level=(d["fixed"]+d["slow"])/total,
                fast_rms=math.sqrt(fast/n),level_rms=math.sqrt(energy/n))


def report(levels,ledger):
    assert set(levels)==set(ledger)
    out={}
    for pair in PAIRS:
        out[pair]={}
        for key,(start,size) in WINDOWS.items():
            use={}
            for c,details in levels.items():
                time=ledger[c]
                block=details[pair][key]
                common,contrast=block["shared"],block["difference"]
                assert common["n"]==contrast["n"]<=time["same"][pair]["n"]
                assert common["blocks"]==contrast["blocks"]<=(time["total"]-start)//size
                assert .8*size*common["blocks"]<=common["n"]<=size*common["blocks"]
                if common["n"]==0:
                    continue
                for term,x in block.items():
                    assert min(x["fixed"],x["slow"],x["fast"])>=0.
                    assert math.isclose(x["bias"]**2*x["n"],x["fixed"])
                    assert math.isclose(x["total"],x["fixed"]+x["slow"]+x["fast"],rel_tol=1.e-12)
                    assert x["total"]<=time["same"][pair][term]+1.e-6
                use[c]=block
            pooled=group(use)
            prior={c:group({k:v for k,v in use.items() if k!=c}) for c in use}
            assert math.isclose(pooled["common_level"]+pooled["difference_level"]+pooled["fast"],1.)
            out[pair][key]=dict(pooled=pooled,without=prior)
    return out
