"""Nominal, sensitivity and mesh checks on the six Dutch cylinder arrays."""
from collections import Counter
import json
import numpy as np

from marsh import HERE,save,sha
from vegetation_balance import layers,profile,PROFILES


INPUT=HERE/"vegetation-source.json"
ASSIGN=HERE/"vegetation-coverage.json"
SENS=dict(reference={},coarser_bed={"ks":.0029},smoother_bed={"ks":.0017},walls={"walls":True},
          smaller_cd={"cd":.8},larger_cd={"cd":1.2},flatter={"factor":.9},steeper={"factor":1.1})


def read():
    data=json.loads(INPUT.read_bytes())
    geometry=json.loads(ASSIGN.read_bytes())
    assert geometry["summary"]["initial"]==sha(INPUT)
    pairs=[]
    for row,dim in zip(data["cases"],geometry["cases"],strict=True):
        assert row["row"]==dim["row"] and dim["from_both"]==1
        params=dict(h=row["h"],slope=row["s"],width=3.,diam=.008,m=dim["stems"],k=dim["k"])
        pairs.append((row["row"],params,row["u"],dim["test"] is not None))
    assert len(pairs)==48 and sum(v for i,p,u,v in pairs)==46
    return pairs


def mechanical(style):
    records=[]
    def U(k,m,S,h):
        return profile(style,h,S,3.,m,.008,k)["speed"]
    for k in (.45,.90,1.50):
        for m in (64,256):
            still=U(k,m,0.,k)
            a=U(k,m,.001,k-1.e-7)
            b=U(k,m,.001,k+1.e-7)
            reverse=abs(U(k,m,-.001,k+1.e-7)+b)
            records.append(dict(height=k,stems=m,rest=still,reverse=reverse,step=abs(a-b)/b))
    return records


def run():
    observations=read()
    raw={}
    review={}
    for case,d in SENS.items():
        counts=Counter()
        records=raw[case]=[]
        for i,p,obs,verified in observations:
            a=dict(p,**d)
            a["slope"]*=d.get("factor",1.)
            group=str(p["m"])+"_"+str(p["k"])
            r=dict(row=i,args=a,outcome=obs,identified=verified,group=group,
                   predicted=layers(**a),profile={})
            for style in PROFILES:
                try:
                    col=profile(style,**a)
                    if case=="reference":
                        finer=profile(style,n=128,**a)
                        dense=profile(style,**dict(a,m=256))
                        sparse=profile(style,**dict(a,m=64))
                        col.update(fine=finer["speed"],fine_imbalance=finer["imbalance"],
                                refinement=abs(col["speed"]/finer["speed"]-1),
                                ordered=bool(dense["speed"]<=sparse["speed"]))
                    r["predicted"][style]=col["speed"]
                except ArithmeticError as err:
                    col=dict(failure=str(err))
                    counts[style]+=1
                r["profile"][style]=col
            records.append(r)
        print(case,"incomplete",dict(counts),flush=True)
        review[case]=scores(records)
    note={}
    for style in PROFILES:
        cols=[x["profile"][style] for x in raw["reference"]]
        if any("failure" in x for x in cols):
            note[style]=dict(passed=False,numerical_failure=True)
            continue
        try:mechanism=mechanical(style)
        except ArithmeticError as err:
            note[style]=dict(passed=False,numerical_failure=str(err))
            continue
        refine=max(c["refinement"] for c in cols)
        balance=max(max(c["imbalance"],c["fine_imbalance"]) for c in cols)
        physical=all(r["rest"]==0 and r["reverse"]<1.e-10 and r["step"]<.0001 for r in mechanism)
        ordered=all(c["ordered"] for c in cols)
        guard=review["reference"][style]
        best=max(p["percentage"] for p in guard["groups"].values())
        stable=all(case.get(style,{}).get("beats",False) for case in review.values())
        passed=guard["beats"] and best<=25 and refine<.02 and balance<1.e-7 and physical and ordered
        note[style]=dict(refinement=refine,max_imbalance=balance,worst_group=best,
                         stable=stable,ordered=ordered,physics=physical,checks=mechanism,passed=bool(passed))
        print(style,bool(passed),float(refine),stable,ordered,physical,round(best,3))
    save("vegetation-profiles.json",raw)
    save("vegetation-current.json",dict(input=sha(INPUT),assignments=sha(ASSIGN),
             statistics=review,checks=note))


def scores(records):
    methods=sorted(set.intersection(*(set(x["predicted"]) for x in records)))
    out={}
    for key in methods:
        def collect(rows):
            error=np.array([x["predicted"][key]-x["outcome"] for x in rows])
            actual=np.array([x["outcome"] for x in rows])
            return dict(count=len(rows),mae=np.mean(abs(error)),bias=np.mean(error),rmse=np.mean(error**2)**.5,
                        percentage=np.mean(abs(error/actual))*100)
        group={g:collect([x for x in records if x["group"]==g]) for g in sorted(set(x["group"] for x in records))}
        out[key]=dict(all=collect(records),confirmed=collect([x for x in records if x["identified"]]),groups=group)
    controls=[t for t in methods if (t.startswith(("depth","radius")) and not t.endswith("0.012")) or t=="single"]
    assert len(controls)==7
    for key,item in out.items():
        item["beats"]=all(item[name]["rmse"]<out[c][name]["rmse"]
            for name in ("all","confirmed") for c in controls)
        item["difference_to_huthoff"]=item["all"]["rmse"]-out["huthoff"]["all"]["rmse"]
    return out


if __name__=="__main__":run()
