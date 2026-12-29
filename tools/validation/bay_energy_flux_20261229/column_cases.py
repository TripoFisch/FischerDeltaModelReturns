"""Apply the registered column to the previous, unchanged face solver and scoring code."""
from pathlib import Path
import subprocess
import json
import sys
import numpy as np
import pandas as pd


old=Path("../projected-tide")
laws=("common","full","molecular","drift","volume","overturn","slabs","work","bulk_work","bulk_drift")
extra=("energy_defect","integrated_loss","max_ratio","energy_ledger","supply","storage","dissipation","net_export","donor_work","uniform","drift_error","retained","negative")


def replace(txt, before, after):
    assert txt.count(before)==1,before
    return txt.replace(before,after)


def build():
    Path("case.cpp").write_bytes(Path("drift.cpp.txt").read_bytes())
    subprocess.run(["g++","-O3","-std=c++17","-fPIC","-shared","case.cpp","-o","flux.so"],check=True)
    driver=(old/"flume.py").read_text()
    driver=replace(driver,'("common","full","lateral","slab","combined")',repr(laws))
    driver=replace(driver,'"pressure","traction")','"pressure","traction")+'+repr(extra))
    driver=replace(driver,"np.zeros(12)","np.zeros(25)")
    driver=replace(driver,"assert abs(p-ref).max()<1.e-12","if law in ('common','full'): assert abs(p-ref).max()<1.e-12")
    driver=replace(driver,"assert rc==0","assert audit[21]<1.e-10 and audit[22]<1.e-10 and audit[24]>=-1.e-12 and abs(audit[16]+audit[20]-audit[18]-audit[19]-audit[23])<1.e-10, audit\n    assert rc==0")
    driver=replace(driver,"assert rc==0","assert audit[12]<1.e-10 and audit[13]>=0 and audit[14]>=0 and audit[15]<1.e-10 and abs(audit[16]-audit[17]-audit[18])<1.e-10\n    assert rc==0")
    driver=replace(driver,'    Path("invariants.json")','''    for law in MODES:
        v0=np.zeros_like(v)
        grid0,_=project(use,.006,v0)
        base,ledger=model(law,v0,grid0,sub=4,limit=.1,**args)
        assert not base.any() and ledger["supply"]==ledger["storage"]==ledger["dissipation"]==0.
        report[law]["zero"]=True
    Path("invariants.json")''')
    Path("driver.py").write_text(driver)


def collect():
    s=replace((old/"report.py").read_text(),"==8).all()","==13).all()")
    Path("collate.py").write_text(s)
    subprocess.run([sys.executable,"-B","collate.py"],check=True)
    for tab,last in [("scores","cut"),("turns","toward")]:
        def view(f):
            d=pd.read_csv(f)
            cols=["run","steps","zone","law",last]
            return d[d.law.isin(laws[:3])].set_index(cols).sort_index()
        path="tank-"+tab+".csv"
        a,b=view(path),view(Path("../turn-transfer")/path)
        assert a.index.equals(b.index)
        np.testing.assert_allclose(a,b,rtol=1.e-9,atol=1.e-12,equal_nan=True)
    d=pd.read_csv("tank-balance.csv")
    q=d[~d.law.isin(laws[:2])]
    # Storage is the signed stress contribution only. With external
    # import or donor work the positive final energy is retained instead.
    assert (q[["supply","retained","dissipation"]]>0.).all().all()
    fixed=q[q.law.isin(["molecular","volume"])]
    assert (abs(fixed.retained-fixed.storage)<1.e-10).all()
    assert (abs(q.supply-q.storage-q.dissipation)<1.e-10).all()
    assert (abs(q.supply+q.donor_work-q.dissipation-q.net_export-q.retained)<1.e-10).all()
    assert (q.retained>=0.).all()
    assert (q.donor_work>0.).equals(q.law.isin(["work","bulk_work"]))
    assert (d.energy_defect<1.e-10).all()
    assert (d.query('law not in ["common","full"]').integrated_loss>0).all()
    assert len(json.loads(Path("invariants.json").read_bytes()))==len(laws)
    print(pd.read_csv("tank-scores.csv").query('zone=="near" and steps==8 and cut==.05').to_string(index=False))


if __name__=="__main__":
    {"build":build,"collect":collect}[sys.argv[1]]()
