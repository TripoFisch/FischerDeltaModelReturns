"""Compare acoustic variants independent of measured branch fractions."""
import json
import numpy as np

from sill_acoustic import local,scenarios
from sill_block_score import read_trials
from sill_block import HERE,CASES,sha,save
from sill_modes import VARIANTS,INTERVALS


def label(r):
    return "/".join(str(r[k]) for k in ("case","method","mode","ts"))


def row(r):
    last=str(r["stop"])
    if last not in r["windows"]:
        return dict(error=r.get("error"),accepted=False)
    d=r["windows"][last]
    return d


def unchanged(x,y):
    # Accept exact numerical equivalence of every retained window,
    # regardless of source path and recorded wall-clock time.
    return x["returncode"]==y["returncode"]==0 and x["windows"]==y["windows"]


def main():
    basepath=HERE/"sill-block-windows.json"
    ref={label(r):r for r in json.loads(basepath.read_bytes())}
    builds=json.loads((HERE/"sill-acoustic-build.json").read_bytes())
    modes=json.loads((HERE/"sill-modes.json").read_bytes())
    digest={}
    records={}
    for kind in VARIANTS:
        trials=read_trials(local(kind),scenarios(kind),builds[kind]["binary"])
        records[kind]={label(r):r for r in trials}
        assert len(records[kind])==len(trials)
        keep={k:row(r) for k,r in records[kind].items()}
        def select(c,ts=10,mode="direct",method="explicit"):
            return keep["/".join([c,method,mode,str(ts)])]
        def duplicate(c,m,t):
            k="/".join([c,m,"direct",str(t)])
            return unchanged(records[kind][k],ref[k])
        c=select("rest")
        # Reduced-limit dt=0.025 needs further substeps at finite
        # velocities. Only original/equal coincide in that case.
        ok={"stationary":c.get("drift")==0 and c.get("peak")==0,
            "rectangle":abs(select("full").get("share",0.)-10/26)<.0005,
            "semi":duplicate("A1","semi",10)}
        if kind in ("original","equal"):
            for tag in ("A1","expansion"):
                ok["no_sub_"+tag]=duplicate(tag,"explicit",40)
        differences={}
        stability={}
        for tag in ("A1","D1","expansion"):
            direct=select(tag)
            prior=row(ref[tag+"/semi/direct/10"])
            comparisons=[v for t in INTERVALS for v in
                    [keep.get(tag+"/explicit/direct/"+str(t))] if v is not None]
            shares=[v["share"] for v in comparisons if "share" in v]
            width=np.ptp(shares) if len(shares)==len(comparisons) and len(shares)>1 else None
            diff=direct["share"]-prior["share"] if "share" in direct else None
            steady=all(v.get("accepted",False) for v in comparisons)
            stable=bool(steady and diff is not None and abs(diff)<.01 and
                    (width is None and len(comparisons)==1 or width is not None and width<.01))
            x=differences[tag]=dict(direct=direct.get("share"),semi=prior["share"],offset=diff,
                n_times=len(comparisons),swing=width,steady=steady,passed=stable)
            if tag!="D1":
                x.update(weighted=select(tag,mode="weighted").get("share"),
                         weighted_face=select(tag,mode="weighted-face").get("share"))
            stability[tag]=stable
        good=all(ok.values()) and all(stability.values())
        digest[kind]=dict(controls=ok,comparisons=differences,
             linear=modes["summary"][kind],pass_screen=good,n=len(trials),
             failures=sum(v["returncode"]!=0 for v in trials),
             steady=sum(v.get("accepted",False) for v in keep.values()))
        print(kind,ok,good,differences)
    save("sill-acoustic-windows.json",records)
    save("sill-acoustic-summary.json",dict(windows=sha(HERE/"sill-acoustic-windows.json"),
       original=sha(basepath),diagnostic=sha(HERE/"sill-modes.json"),variants=digest))


if __name__=="__main__":main()
