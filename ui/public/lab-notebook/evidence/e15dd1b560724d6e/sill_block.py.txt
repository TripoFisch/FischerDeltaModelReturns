"""Private unmodified grid kernel. Record exact build and per-condition receipts."""
import itertools
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from marsh import MC,HERE,save,sha
from sill_step import N,config
from sill_grid import FLOW,mesh


WORK=MC/"sill"/"block"
KERNEL=Path(os.environ["ROOT"])/"crates"/"fdmr-math"/"src"/"shallow2d.rs"
VARIANTS=("direct","direct-face","grouped","grouped-face","weighted","weighted-face")
METHODS=("semi","explicit")
CASES=("full","expansion","A1","D1")
FIELDS=("seconds","steps","inlet","main","side","reverse","head","range","swing","peak",
        "closure","minimum","drift","traffic","lowest_outflow")


def build():
    WORK.mkdir(exist_ok=True,parents=True)
    assert WORK.resolve().is_relative_to(MC.resolve())
    source=HERE/"sill_block.rs"
    lib=(KERNEL.parent/"lib.rs").read_text()
    assert "pub const G: f64 = 9.81;" in lib
    for p in (KERNEL,source):
        (WORK/p.name).write_bytes(p.read_bytes())
        assert sha(p)==sha(WORK/p.name)
    cmd=["rustc","--edition=2024","-C","opt-level=3","-C","codegen-units=1",source.name,"-o","model"]
    subprocess.run(cmd,cwd=WORK,check=True,timeout=120)
    receipt=dict(rust=subprocess.check_output(["rustc","-V"],text=True).strip(),
                 kernel=sha(KERNEL),harness=sha(source),command=cmd,
                 binary=sha(WORK/"model"),generator=sha(Path(__file__)))
    save("sill-block-build.json",receipt)
    print(receipt)


def fixture(case):
    q,h=FLOW["1"]
    if case=="rest":q=0.
    if case=="D1":
        g=mesh(case,.1,.1,True,False,False)[0]
    else:g=config(case if case!="rest" else "A1")[0]
    assert g[0:2]==(120,26)
    dest=WORK/(case+".dat")
    data=" ".join(str(x) for x in (*g[:3],q,h,N,*g[3]))+"\n"
    if not dest.exists():dest.write_text(data)
    assert dest.read_text()==data
    return dest


def collect(payload):
    out={}
    for line in payload.splitlines():
        fields=[float(x) for x in line.split()]
        r=dict(zip(FIELDS,fields,strict=True))
        x=r["main"]+r["side"]
        if x>0:
            r.update(share=r["side"]/x,steadiness=abs(x/r["inlet"]-1),
                     imbalance=r["closure"]/r["traffic"])
            r["accepted"]=bool(r["minimum"]>=-1.e-9 and r["imbalance"]<1.e-6
               and r["range"]<1.e-4 and r["swing"]<.002 and r["steadiness"]<.001
               and r["main"]>0 and r["side"]>0 and r["lowest_outflow"]>0)
        out[str(int(r["seconds"]))]=r
    return out


def run(program,root,case,method,mode,ts,end=960):
    filename=root/(case+"-"+method+"-"+mode+"-"+str(ts)+".json")
    file=fixture(case)
    keys=dict(case=case,method=method,mode=mode,ts=ts,stop=end,
              program=sha(program),data=sha(file))
    if filename.exists():
        cached=json.loads(filename.read_bytes())
        assert all(cached[k]==v for k,v in keys.items())
        return cached
    args=[str(program),file.name,method,mode,str(ts),str(end)]
    start=time.perf_counter()
    p=subprocess.run(args,cwd=WORK,text=True,capture_output=True,timeout=380)
    data=collect(p.stdout)
    result=dict(**keys,windows=data,returncode=p.returncode,elapsed=time.perf_counter()-start)
    if p.returncode:
        result["error"]=p.stderr.replace(str(WORK),"scratch")[:225]
    filename.write_text(json.dumps(result,allow_nan=False))
    z=data.get(str(end),{})
    print(case,method,mode,ts,p.returncode,z.get("share"),z.get("accepted"),round(result["elapsed"],2),flush=True)
    return result


def tasks():
    yield from (("rest",m,"direct",10,20) for m in METHODS)
    for ts,cases in ((10,CASES),(40,("A1","expansion"))):
        for case in cases:
            for mode,method in itertools.product(VARIANTS,METHODS):
                yield case,method,mode,ts,960


def batches(items,limit):
    prior=json.loads((HERE/"sill-block-build.json").read_bytes())
    assert sha(KERNEL)==prior["kernel"] and sha(WORK/"model")==prior["binary"]
    assert sha(HERE/"sill_block.rs")==prior["harness"]
    start=time.perf_counter()
    for c,m,mode,t,end in items:
        if time.perf_counter()-start>=limit:
            print("Continue",c,m,mode,t)
            return
        run(WORK/"model",WORK,c,m,mode,t,end)


if __name__=="__main__":
    tag=sys.argv[1]
    if tag=="build":build()
    else:
        assert tag in ("all","semi","explicit")
        batches([a for a in tasks() if a[1]==tag or tag=="all"],int(sys.argv[2]))
