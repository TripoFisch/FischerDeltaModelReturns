"""Recreate the failed transposition checks on synthetic data only."""
from pathlib import Path
import subprocess
import sys
import json
from tempfile import TemporaryDirectory
import pandas as pd

from column_cases import replace


def versions(complete):
    head=complete[:complete.index('    static double factor(')]
    tail=complete[complete.index('    void adjust('):]
    tail=replace(tail,'double floor=separate ? 0. : std::max({c.pos.x,c.pos.y,c.neg.x,c.neg.y});','double floor=0.;')
    discrete='''
    static double factor(const Budget& b,Pair d) {
        if(std::abs(d.x)<=1.e-14) d.x=0.;
        if(std::abs(d.y)<=1.e-14) d.y=0.;
        return std::min(d.x>0 ? b.pos.x : d.x<0 ? b.neg.x : 1.,
                        d.y>0 ? b.pos.y : d.y<0 ? b.neg.y : 1.);
    }
'''
    yield 'raw',head+discrete.replace('1.e-14','0.')+tail
    yield 'deadband',head+discrete+tail
    for name,scale in [('hundredth','.01*'),('sixth','(1./6.)*')]:
        src=replace(complete,'double span=std::max','double span='+scale+'std::max')
        yield name,replace(src,'separate ? 0. : std::max','separate ? 0. : '+scale+'std::max')


def main():
    data=[]
    original=Path("driver.py").read_text()
    # Measure the defect on every law even when the first case fails.
    # Never use this reporting driver for the laboratory experiments.
    audit=replace(original,'assert report[law]["swap"]<1.e-12','pass')
    with TemporaryDirectory(dir=Path.cwd()) as work:
        path=Path(work)
        lib=path/"scratch.so"
        result=path/"scratch.json"
        audit=replace(audit,'Path("flux.so")',f'Path("{lib}")')
        audit=replace(audit,'Path("invariants.json")',f'Path("{result}")')
        script=path/"diagnose.py"
        script.write_text(audit)
        for name,src in versions(Path("limited.cpp.txt").read_text()):
            subprocess.run(["g++","-O3","-std=c++17","-fPIC","-shared","-x","c++","-","-o",str(lib)],
                           input=src.encode(),check=True)
            subprocess.run([sys.executable,"-B",str(script),"check"],check=True)
            for law,row in json.loads(result.read_text()).items():
                if law!="component":
                    data.append(dict(method=name,law=law,error=row["swap"]))
    for law,row in json.loads(Path("invariants.json").read_text()).items():
        data.append(dict(method="final",law=law,error=row["swap"]))
    d=pd.DataFrame(data)
    d["passed"]=d.error<1.e-12
    d.to_csv("transposition.csv",index=False)
    print(d.groupby("method").error.max())


if __name__=="__main__":
    main()
