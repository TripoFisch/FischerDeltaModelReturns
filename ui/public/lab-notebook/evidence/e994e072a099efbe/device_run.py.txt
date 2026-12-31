"""Operate the six permitted cases with byte-verified private extensions only."""
from functools import partial
from pathlib import Path
import hashlib
import json
import os
import sys
import time


CONTROLS = {"baseline_matched":"matched","baseline_crest":"crest","active_matched":"matched"}
METHODS = ("guarded","direct","local")


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def select(build,mode):
    if mode not in (*CONTROLS,*METHODS):
        raise ValueError(mode)
    compiled = "baseline" if mode.startswith("baseline_") else "diagnostic"
    name = "guarded" if mode=="active_matched" else "original" if mode in CONTROLS else mode
    assert "fdmr_py" not in sys.modules
    os.environ["STURGEON_PRIVATE_CREST"] = name
    location = (build/compiled/"fdmr_py.so").resolve()
    receipt = read(build/(compiled+".json"))
    assert sha(location)==receipt["binary"]
    sys.path.insert(0,str(location.parent))
    import fdmr_py
    assert Path(fdmr_py.__file__).resolve()==location
    return receipt["binary"]


def reproduction(data,prior,name):
    import numpy as np
    expected = read(prior.with_suffix(".json"))
    assert sha(prior)==expected["projection"]
    assert expected["solver"] and expected["balances"]==data["balances"]
    assert data["projection"]==expected["projection"]
    if name=="crest":
        previous = prior.with_name(prior.stem+"-heads.npz")
        assert sha(previous)==previous.with_suffix(".sha256").read_text().strip()
        with np.load(previous,allow_pickle=False) as c:
            for k in ("river","wetland","t"):
                assert data[k+"_digest"]==hashlib.sha256(c[k].tobytes()).hexdigest()
    return expected["projection"]


def run(base,reference,prior,out,mode,binary,day):
    import numpy as np
    from control import CASES,DAYS,opened,project
    from native_spur import projected
    from precision import inspect,plain_check,add_lip,attach,datum
    from overflow import ideal,CREST
    assert day in DAYS
    proof = read(reference/"receipt.json")[day]
    assert proof["water"]==CASES[day]["water_sha256"] and "stage" in proof["matching"]
    assert datum(base)["design_m"]==CREST
    record = out/(day+"-"+mode+".json")
    projection = record.with_suffix(".npz")
    internal = out/(day+"-"+mode+"-water.npz")
    assert not any(p.exists() for p in (record,projection,internal))
    if mode in METHODS:
        for d in DAYS:
            for k in CONTROLS:
                c = read(out/(d+"-"+k+".json"))
                assert c["reproduced"]==c["projection"] and c["solver"]
    gate = CONTROLS.get(mode,"crest")=="crest"
    modify = partial(add_lip,mode="crest") if gate else partial(attach,mode="mapped")

    def initialize(net,plan,op,specs):
        modify(net,plan,op,specs)
        found = []
        for i,j,devices,_ in specs["pool_gates"]:
            for shape,width,level,height,count,c1,c2,on1,on2 in devices:
                if shape==0 and count==1. and min(on1,on2)==max(on1,on2)==1. and max(
                       abs(c-np.sqrt(4./27.)) for c in (c1,c2))<1.e-12:
                    found.append((net.pool_names[i],j))
        assert found==([("prospect_north",2)] if gate else [])

    clock,grid,_,_ = opened(day)
    result = dict(mode=mode,day=day,binary=binary,water=proof["water"],tolerance_m=.0001)
    t0,c0 = time.perf_counter(),time.process_time()
    try:
        net,plan,w,p,e,z,sizes = project(base,clock,grid,initialize)
    except (ValueError,RuntimeError) as error:
        if mode in CONTROLS or not any(k in str(error).lower() for k in ("step","converg","dry","singular")):
            raise
        result.update(solver=False,failure=str(error))
    else:
        result.update(solver=True,cpu_s=time.process_time()-c0,wall_s=time.perf_counter()-t0,
                      subdivisions=len(p.flow_parts),minimum_m3=float(w.volume.min()))
        assert np.isfinite(w.flow).all() and np.isfinite(z).all() and w.volume.min()>0.
        if gate:
            result.update(inspect(net,plan,p,e,z,sizes,w,clock,day,"crest"))
            offset = sum(k+1 for k in sizes[:-2])
            above = z[:,net.node_ids.index(307)]
            inside = e[:,offset]
            discharge = e[:,offset+3]
            expected = ideal(above,inside,CREST)[0]
            peak = float(abs(discharge-expected).max())
            result.update(peak_law_m3s=peak)
            if mode in METHODS:
                result["balances"] = bool(result["balances"] and peak<=1.e-7)
            mask = clock[1:]>CASES[day]["issue"]
            series = dict(t=clock[1:][mask],river=above[mask],wetland=inside[mask],q=discharge[mask])
            result.update({k+"_digest":hashlib.sha256(v.tobytes()).hexdigest() for k,v in series.items()})
            with internal.open("xb") as f:
                np.savez(f,**series)
            result.update(internal=sha(internal))
        else:
            result.update(plain_check(net,plan,p,e,z,sizes,w))
        ticks,field = projected(net,w,p,clock,day,"mapped")
        with projection.open("xb") as f:
            np.savez(f,t=ticks,values=field)
        result.update(projection=sha(projection))
        if mode in CONTROLS:
            name = CONTROLS[mode]
            result["reproduced"] = reproduction(result,prior/(day+"-"+name+".npz"),name)
    if "cpu_s" not in result:
        result.update(cpu_s=time.process_time()-c0,wall_s=time.perf_counter()-t0)
    with record.open("x") as f:
        json.dump(result,f,indent=2,allow_nan=False)
        f.write("\n")
    print(day,mode,result["solver"],result.get("balances"),flush=True)


if __name__=="__main__":
    mode = sys.argv[6]
    binary = select(Path(sys.argv[4]),mode)
    for day in sys.argv[7:]:
        run(*(Path(sys.argv[i]) for i in (1,2,3,5)),mode,binary,day)
