"""Apply the registered column to the previous, unchanged face solver and scoring code."""
from pathlib import Path
import subprocess
import json
import sys
import numpy as np
import pandas as pd


old=Path("../projected-tide")
laws=("common","full","open","memory","molecular","nearest","slab_memory","bulk_memory")
extra=("energy_defect","integrated_loss","max_ratio","energy_ledger","supply","storage","dissipation")


def replace(txt, before, after):
    assert txt.count(before)==1,before
    return txt.replace(before,after)


def build():
    src=(old/"flux.cpp.txt").read_text()
    src=replace(src,'extern "C" int transport',Path("stress.cpp.txt").read_text()+'\nextern "C" int transport')
    src=replace(src,"mode>4","mode>7")
    src=replace(src,"const bool slab=mode>=3;","const bool slab=mode==6;\n    const bool moving=mode!=0 && mode!=7;")
    assert src.count("if(mode)")==2
    src=src.replace("if(mode)","if(moving)")
    src=replace(src,"(mode==2 || mode==4) ? nu/(spacing*spacing) : 0.","0.")
    src=replace(src,"Column column(m,nu*dt/sub/(dz*dz),wt);",
        "int law = mode<2 ? 0 : mode==2 ? 1 : mode==3 ? 2 : mode==5 ? 4 : 3;\n"
        "    Stress column(m,nu*dt/sub/(dz*dz),wt,dz,nu,law,cells);")
    assert src.count("column.solve(x,")==2
    src=src.replace("column.solve(x,speed[a])","column.solve(x,speed[a],a)").replace("column.solve(x,target)","column.solve(x,target,a)")
    src=replace(src,"audit[11]=drag;","audit[11]=drag;\n    audit[12]=column.worst; audit[13]=column.loss/cells; audit[14]=column.high;\n    audit[15]=column.ledger; audit[16]=column.input/size; audit[17]=column.stored/size; audit[18]=column.spent/size;")
    Path("case.cpp").write_text(src)
    subprocess.run(["g++","-O3","-std=c++17","-fPIC","-shared","case.cpp","-o","flux.so"],check=True)
    driver=(old/"flume.py").read_text()
    driver=replace(driver,'("common","full","lateral","slab","combined")',repr(laws))
    driver=replace(driver,'"pressure","traction")','"pressure","traction")+'+repr(extra))
    driver=replace(driver,"np.zeros(12)","np.zeros(19)")
    driver=replace(driver,"assert abs(p-ref).max()<1.e-12","if law in ('common','full'): assert abs(p-ref).max()<1.e-12")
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
    s=replace((old/"report.py").read_text(),"==8).all()","==11).all()")
    Path("collate.py").write_text(s)
    subprocess.run([sys.executable,"-B","collate.py"],check=True)
    for tab,last in [("scores","cut"),("turns","toward")]:
        def view(f):
            d=pd.read_csv(f)
            cols=["run","steps","zone","law",last]
            return d[d.law.isin(laws[:3])].set_index(cols).sort_index()
        path="tank-"+tab+".csv"
        a,b=view(path),view(Path("../tidal-vector")/path)
        assert a.index.equals(b.index)
        np.testing.assert_allclose(a,b,rtol=1.e-9,atol=1.e-12,equal_nan=True)
    d=pd.read_csv("tank-balance.csv")
    q=d[~d.law.isin(laws[:3])]
    assert (q[["supply","storage","dissipation"]]>0.).all().all()
    assert (abs(q.supply-q.storage-q.dissipation)<1.e-10).all()
    assert (d.energy_defect<1.e-10).all()
    assert (d.query('law not in ["common","full"]').integrated_loss>0).all()
    assert len(json.loads(Path("invariants.json").read_bytes()))==len(laws)
    print(pd.read_csv("tank-scores.csv").query('zone=="near" and steps==8 and cut==.05').to_string(index=False))


if __name__=="__main__":
    {"build":build,"collect":collect}[sys.argv[1]]()
