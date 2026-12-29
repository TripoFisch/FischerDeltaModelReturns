"""Apply the registered clocks, identity conditions and seven pressure differences."""
import json
import numpy as np
from delft_grid import candidates,ROOT,sha,HERE,save,SOURCE,BASELINE,KERNELS

def measurements():
    result={}
    for row in candidates():
        k="-".join(map(str,row))
        key=ROOT/(k+".json")
        data=json.loads(key.read_bytes())
        assert data["key"]==k and data["observations"]==sha(SOURCE)
        if "output" in data:
            assert sha(ROOT/(k+".npz"))==data["output"]
        if "error" not in data:
            d=data["final"]
            data["mass_guard"]=bool(data["mass_error"]<1.e-6 and d["min_depth"]>0)
            data["steady"]=bool(data["mass_guard"] and abs(data["discharge"]/BASELINE-1.)<.02 and
                             data["gauge_swing_mm"]<1 and data["reverse"]<.001*BASELINE)
            data["pressure_guard"]=bool(data["steady"] and data["pressure_rmse_mm"]<1)
        result[k]=data
    return result


def main():
    rows=measurements()
    save("delft-grid-cases.json",rows)
    def record(k,hz=10,mm=100,n=11,r=0,on=1,mode="explicit"):
        return rows["-".join(map(str,(k,mode,mm,hz,n,r,on)))]
    def equal(a,b):
        if "error" in a or "error" in b:return False
        with np.load(ROOT/(a["key"]+".npz")) as x,np.load(ROOT/(b["key"]+".npz")) as y:
            return all(np.array_equal(x[k],y[k]) for k in x.files)
    def twin(**args):
        return equal(*[record(k,**args) for k in KERNELS])
    ident=dict(semi=twin(mode="semi"),still=twin(on=0),still_semi=twin(on=0,mode="semi"))
    shared=[]
    for h in (10,20,40,80):
        if all(record(k,h).get("final",{}).get("most")==1 and "error" not in record(k,h) for k in KERNELS):
            shared.append(h)
            ident[f"whole_{h}"]=twin(hz=h)
    ident["no_division"]=bool(shared)
    for k in KERNELS:
        ident[k+"_repeats"]=all(equal(record(k),record(k,r=r)) for r in (1,2))
        ident[k+"_rest"]=all("error" not in record(k,on=0,mode=m) and
               record(k,on=0,mode=m)["final"]["max_speed"]<1.e-10 for m in ("explicit","semi"))
    prior=json.loads((HERE/"delft-pressure.json").read_bytes())
    assert prior["source"]==sha(SOURCE)
    old=prior["series"][prior["nominal"]]["cases"]
    analytical={k:v["all"]["transverse"]["rmse"] for k,v in old.items()}
    def vary(a,b):
        if "error" in a or "error" in b:return None
        levels=np.subtract(a["average"][:21],b["average"][:21])*1000.
        rise=np.subtract(a["pressure_mm"],b["pressure_mm"])
        return dict(level_mm=np.max(abs(levels)),peak_mm=np.max(abs(rise)),rms_mm=np.sqrt(np.mean(rise**2)))
    summary={}
    for k in KERNELS:
        base=record(k)
        x=record(k,80)
        stable=[record(k,h) for h in (5,10,20,40,80) if record(k,h).get("steady")]
        comparisons={str(h):vary(record(k,h),x) for h in (5,10,20,40)}
        logs=[record(k,r=r) for r in (0,1,2)]
        r=dict(steady=len(stable),delta=comparisons,checks={},timing={})
        for mm in (85,100,170):
            r["checks"][str(mm)]=dict(at_host=vary(record(k,10,mm),record(k,40,mm)),
                    error_100=record(k,10,mm).get("pressure_rmse_mm"),
                    error_025=record(k,40,mm).get("pressure_rmse_mm"))
        for rp in ("cpu","runtime"):
            r["timing"][rp]=[v[rp] for v in logs]
            r["timing"][rp+"_median"]=float(np.median(r["timing"][rp]))
        r["status"]={str(h):{key:record(k,h).get(key) for key in
            ("pressure_rmse_mm","absolute_rmse_mm","gauge_swing_mm","pressure_guard","error","steady")}
                   for h in (5,10,20,40,80)}
        r["roughness"]={str(n):record(k,n=n).get("pressure_rmse_mm") for n in (9,11,13)}
        r["converged"]=bool(comparisons["40"] and comparisons["40"]["peak_mm"]<.25
                     and comparisons["40"]["level_mm"]<.25)
        r["accepted"]=bool(base.get("pressure_guard") and r["converged"] and x.get("pressure_guard"))
        summary[k]=r
        print(k,r["status"],r["timing"],r["converged"])
    bad={k:[r["key"] for r in rows.values() if r["kernel"]==k and not r.get("mass_guard")]
                    for k in KERNELS}
    ratio=None
    if all("error" not in record(k) for k in KERNELS):
        ratio=summary["equal"]["timing"]["cpu_median"]/summary["original"]["timing"]["cpu_median"]
    improved=[]
    for h in ("5","10","20","40"):
        a,b=[summary[k]["delta"][h] for k in KERNELS]
        if a is not None and b is not None and a["rms_mm"]>1.e-9:
            improved.append(b["rms_mm"]<a["rms_mm"])
    verdict=bool(all(ident.values()) and not bad["equal"] and ratio is not None and ratio<=1.25
          and len(improved)>=2 and all(improved))
    print(ident,bad,ratio,improved,verdict)
    save("delft-grid-review.json",dict(cases=sha(HERE/"delft-grid-cases.json"),n=len(rows),
              analytical=analytical,integrity=ident,failures=bad,summary=summary,cpu_ratio=ratio,
              times_improved=improved,clock_case=verdict))


if __name__=="__main__":main()
