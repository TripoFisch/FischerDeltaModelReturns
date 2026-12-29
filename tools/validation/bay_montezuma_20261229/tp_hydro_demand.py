"""What is scheduled and what can a modeled switch potentially remove?"""
from pathlib import Path as Path
import json as json
import sys as sys
import numpy as np

from fdmr_plugins.dsm2 import operate
from marsh import CASES,clock,save,sha,package,HERE as HERE,MC
from tp_switch import NAMES
from gate_audit import series_digest


def read(c):
    issue,end=clock(c)
    home=package(c)
    p=home/("run" if c!="nov19" else "20261119T1200Z-asof")/"output/hist_fc_mss.h5"
    t=operate.tables(p)
    times=np.arange(issue-7*86400+300,end+1,300)
    fields=[k+"_flow" for k in NAMES]+["tom_paine_pipeop"]
    assert len(fields)==5
    diagnostics={}
    coverage={}
    records={"t":times}
    for row in t.series:
        k,method,path,source=row
        if k not in fields:continue
        assert method=="last"
        units=[]
        y=operate.series_on_steps(row,times,home/"runtime/dsstool",units)
        assert np.isfinite(y).all()
        records[k]=y
        entries={"input_sha":sha(path),"data_sha":series_digest(y),"unit":sorted(set(units)),
                   "max":y.max(),"min":y.min(),"zero":np.sum(y==0),"fill":method}
        if k=="tom_paine_pipeop":
            j=np.r_[0,np.flatnonzero(np.diff(y)!=0)+1]
            entries.update(changes=[[int(times[i]-issue),float(y[i])] for i in j])
        diagnostics[k]=entries
    assert set(fields)<=set(records)
    flow=np.column_stack([records[k] for k in fields[:-1]])*.3048**3
    for name,mask in (("warm",times<=issue),("whole",times>issue),("week2",times>issue+7*86400)):
        coverage[name]=dict(n=mask.sum(),scheduled_m3=(300*flow[mask].sum(axis=0)).tolist(),
          gate_open=np.sum(records["tom_paine_pipeop"][mask]>0),peak_m3s=flow[mask].sum(axis=1).max())
    path=MC/"tom-paine"/(c+"-flow.npz")
    np.savez(path,**records)
    print(c,diagnostics["tom_paine_pipeop"]["changes"][:6],coverage["whole"])
    return dict(archive=sha(p),settings=diagnostics,coverage=coverage,signature=sha(path))


if __name__=="__main__":save("tp-hydro-demand.json",{c:read(c) for c in CASES})
