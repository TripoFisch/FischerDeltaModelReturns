"""Apply the registered column to the previous, unchanged face solver and scoring code."""
from pathlib import Path
import subprocess
import json
import sys
import numpy as np
import pandas as pd


old=Path("../projected-tide")
laws=("half1","half2","edge1","edge2")
extra=("energy_gain","energy_defect","donor_loss","mix_loss","energy_export","modal_mean","modal_gain","rejected","residual","orthogonal","excess","vertical2","removed2","iterations","raw_error")


def replace(txt, before, after):
    assert txt.count(before)==1,before
    return txt.replace(before,after)


def build():
    Path("adjust.cpp").write_bytes(Path("pressure.cpp.txt").read_bytes())
    subprocess.run(["g++","-O3","-std=c++17","-fPIC","-shared","adjust.cpp","-o","adjust.so"],check=True)
    driver=(old/"flume.py").read_text()
    driver=replace(driver,'Path("flux.so")','Path("adjust.so")')
    driver=replace(driver,'prefix = f"r{','prefix = f"p{')
    driver=replace(driver,'("common","full","lateral","slab","combined")',repr(laws))
    driver=replace(driver,'"pressure","traction")','"pressure","traction")+'+repr(extra))
    driver=replace(driver,"np.zeros(12)","np.zeros(27)")
    driver=replace(driver,"assert abs(p-ref).max()<1.e-12","assert abs(p-ref).max()<1.e-12")
    driver=replace(driver,"assert rc==0","assert audit[12]<1.e-10 and audit[13]<1.e-10 and audit[17]<1.e-12 and audit[18]<1.e-12 and audit[20]<1.e-9 and audit[21:23].max()<1.e-10, audit\n    assert rc==0")
    driver=replace(driver,'    Path("invariants.json")','''    for law in MODES:
        v0=np.zeros_like(v)
        grid0,_=project(use,.006,v0)
        base,ledger=model(law,v0,grid0,sub=4,limit=.1,**args)
        assert not base.any() and ledger["donor_loss"]==ledger["mix_loss"]==0.
        report[law]["zero"]=True
    Path("invariants.json")''')
    # Each law is independent. Run the slower two-stage laws first.
    driver=replace(driver,'''    for law in MODES:
        p,a = model(law,v,grid,sub=sub,limit=10*params["scale"],**geom)
''','''    from concurrent.futures import ThreadPoolExecutor
    def trial(law):
        result=model(law,v,grid,sub=sub,limit=10*params["scale"],**geom)
        print(prefix,"done",law,flush=True)
        return result
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs={law:pool.submit(trial,law) for law in
              ("half2","edge2","half1","edge1")}
    for law in MODES:
        p,a=jobs[law].result()
''')
    driver=driver.replace('Path("invariants.json")','Path("projection.json")')
    flat=replace(driver,repr(laws),repr(("flat1","flat2")))
    flat=replace(flat,"assert abs(p-ref).max()<1.e-12","pass")
    flat=replace(flat,'Path("projection.json")','Path("flat.json")')
    Path("sealed_rim.py").write_text(flat.split("def run(run,sub)")[0]+"check()\n")
    driver=replace(driver,"transport(MODES.index(name)","transport((6,7,2,3)[MODES.index(name)]")
    Path("projected.py").write_text(driver)
    # A separate synthetic-only driver measures the failed energy check,
    # including the work done at an edge with prescribed anomalous flow.
    trial=replace(driver,repr(laws),repr(("fixed1","fixed2")))
    trial=replace(trial,"transport((6,7,2,3)[MODES.index(name)]","transport(4+MODES.index(name)")
    trial=replace(trial,"audit[21:23].max()<1.e-10","audit[21]<1.e-10")
    trial=replace(trial,'Path("projection.json")','Path("fixed.json")')
    trial=trial.split("def run(run,sub)")[0]+"check()\n"
    Path("prescribed.py").write_text(trial)


def collect():
    s=(old/"report.py").read_text()
    s=replace(s,'prefix = f"r{','prefix = f"p{')
    s=replace(s,'f"r{r}-s{s}', 'f"p{r}-s{s}')
    s=replace(s,'==8).all()','==7).all()')
    s=s.replace('"tank-"','"pressure-"')
    Path("gather.py").write_text(s)
    subprocess.run([sys.executable,"-B","gather.py"],check=True)
    d=pd.read_csv("pressure-balance.csv")
    assert len(d)==16 and (d.donor_loss>0.).all()
    assert (d.mix_loss==0.).all()
    assert len(json.loads(Path("projection.json").read_bytes()))==len(laws)
    for table,axis,value in [("scores","cut","actual"),("turns","toward","observed")]:
        base=pd.read_csv("tank-"+table+".csv")
        trial=pd.read_csv("pressure-"+table+".csv")
        x=pd.concat([base,trial])
        assert (x.groupby(["run","zone","steps",axis])[value].nunique()==1).all()
    np.testing.assert_array_less(d.residual,1.e-9)


if __name__=="__main__":
    {"build":build,"collect":collect}[sys.argv[1]]()
