"""Apply the registered column to the previous, unchanged face solver and scoring code."""
from pathlib import Path
import subprocess
import json
import sys
import numpy as np
import pandas as pd


old=Path("../projected-tide")
laws=("common","full","one","two","four","full2","one2","common2")
extra=("energy_gain","energy_defect","donor_loss","mix_loss","energy_export","modal_mean","modal_gain","rejected")


def replace(txt, before, after):
    assert txt.count(before)==1,before
    return txt.replace(before,after)


def build():
    Path("case.cpp").write_bytes(Path("modes.cpp.txt").read_bytes())
    subprocess.run(["g++","-O3","-std=c++17","-fPIC","-shared","case.cpp","-o","flux.so"],check=True)
    driver=(old/"flume.py").read_text()
    driver=replace(driver,'("common","full","lateral","slab","combined")',repr(laws))
    driver=replace(driver,'"pressure","traction")','"pressure","traction")+'+repr(extra))
    driver=replace(driver,"np.zeros(12)","np.zeros(20)")
    driver=replace(driver,"assert abs(p-ref).max()<1.e-12","if law in ('common','full'): assert abs(p-ref).max()<1.e-12")
    driver=replace(driver,"assert rc==0","assert audit[12]<1.e-10 and audit[13]<1.e-10 and audit[17]<1.e-12 and audit[18]<1.e-12, audit\n    assert rc==0")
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
              ("full2","one2","four","two","one","full","common2","common")}
    for law in MODES:
        p,a=jobs[law].result()
''')
    Path("driver.py").write_text(driver)


def collect():
    s=replace((old/"report.py").read_text(),"==8).all()","==11).all()")
    Path("collate.py").write_text(s)
    subprocess.run([sys.executable,"-B","collate.py"],check=True)
    for tab,last in [("scores","cut"),("turns","toward")]:
        def view(f):
            d=pd.read_csv(f)
            cols=["run","steps","zone","law",last]
            return d[d.law.isin(laws[:2])].set_index(cols).sort_index()
        path="tank-"+tab+".csv"
        a,b=view(path),view(Path("../paired-survey")/path)
        assert a.index.equals(b.index)
        np.testing.assert_allclose(a,b,rtol=1.e-9,atol=1.e-12,equal_nan=True)
    d=pd.read_csv("tank-balance.csv")
    assert (d.donor_loss>0.).all()
    assert (d.query('law in ["common","full","one","two","four"]').mix_loss==0.).all()
    assert (d.query('law in ["common2","full2","one2"]').mix_loss>0.).all()
    assert len(json.loads(Path("invariants.json").read_bytes()))==len(laws)
    print(pd.read_csv("tank-scores.csv").query('zone=="near" and steps==8 and cut==.05').to_string(index=False))


if __name__=="__main__":
    {"build":build,"collect":collect}[sys.argv[1]]()
