"""Compare the official source cards with the actual forcing and QUAL records."""
from pathlib import Path
import json
import h5py
import numpy as np

import gate_cases
from fdmr_plugins.dsm2 import driver,operate
from gate_audit import series_digest
from marsh import CASES,HERE,package,clock,save,sha
from node197_geometry import normalize


def text(v):
    if isinstance(v,bytes):return v.split(b"\x00")[0].decode().strip()
    return str(v).strip()


def check(c):
    old=HERE/(c+"-tp-input.json")
    previous=json.loads(old.read_bytes())
    root=package(c)
    folder=root/("run" if c!="nov19" else "20261119T1200Z-asof")
    hy=folder/"output/hist_fc_mss.h5"
    qc=folder/"qual_ec.inp"
    ids={v for _,a,b in previous["codes"] for v in (a,b)}
    labels=set(previous["external"])
    cdf={}
    with h5py.File(hy) as h:
        for family in ("source_flow","boundary_flow"):
            if family not in h["hydro/input"]:continue
            for row in h["hydro/input"][family][:]:
                k=text(row["name"]).lower()
                if k not in labels:continue
                d={key:text(row[key]) for key in ("node","path","fillin","file","sign") if key in row.dtype.names}
                d["file"]=Path(d.get("file","").replace(chr(92),"/")).name
                assert int(d["node"]) in ids
                cdf[k]=dict(family=family,**d)
    tables=driver.read(qc)
    clockdata,_=gate_cases.historical(c)
    w,src,g,i,end,stamp,times,*_=clockdata
    assert (times[i],times[end])==clock(c)
    entries={}
    for row in tables.rows("NODE_CONCENTRATION"):
        k=row["NAME"].lower()
        if row["VARIABLE"].lower()!="ec" or k not in labels:continue
        file=tables.path(row["FILE"])
        info={}
        if k in ("bc_151","dicu_drain_152"):
            units=[]
            candidate=operate.series_on_steps((k,row["FILLIN"].lower(),file,row["PATH"]),
                     times,root/"runtime/dsstool",units)
            matches=np.array_equal(candidate[i+1:end+1],src.conc[k][i+1:end+1])
            all_matches=np.array_equal(candidate[:end+1],src.conc[k][:end+1])
            info.update(units=sorted(set(units)),series_sha=series_digest(candidate),file_sha=sha(file),
                        match=matches,whole=all_matches,peak=abs(candidate[:end+1]-src.conc[k][:end+1]).max())
        entries[k]=dict(path=row["PATH"],fill=row["FILLIN"],source=Path(str(file)).name,
                        unused=k not in src.conc,**info)
    print(c,cdf.get("bc_151"),cdf.get("dicu_drain_152"),entries["bc_151"],flush=True)
    out=dict(receipt=sha(old),hydro=sha(hy),qual=sha(qc),prescriptions=cdf,observations=entries,
            absent=sorted(labels-set(cdf)),unassigned=sorted(set(entries)-labels),
            gates=[dict(name=q.name,node=q.node,object=q.obj) for q in operate.tables(hy).gates if q.node in ids])
    return out


if __name__=="__main__":
    data={k:check(k) for k in ("aug19","nov19","oct03","sep03","nov02","oct18")}
    save("tp-source-cards.json",normalize(data))
