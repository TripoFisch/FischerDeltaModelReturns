"""Read the fixed DCC schedule and save the control actually handed to the operated solver."""
from pathlib import Path
from unittest.mock import patch
import json
import sys

import h5py
import numpy as np

import audit_river as river
from audit_river import (CASES,DAYS,ARCHIVE,GATE,NAMES,CHANNELS,read,digest,opened,origin,project)
from fdmr_plugins.dsm2 import operate

HERE = Path(__file__).resolve().parent


def extract(base,ticks):
    tf = base/ARCHIVE
    rules = operate.tables(tf)
    matches = [row for row in rules.series if row[0]=="dcc_op"]
    assert len(matches)==1
    row = matches[0]
    assert row[1]=="last" and row[-1].lower()=="/hist+gate/rsac128/pos//ir-year/dwr-dms-dsm2/"
    file = Path(row[2]).resolve()
    assert file.parent==(base/"dss").resolve()
    with h5py.File(tf,"r") as h:
        rules = [r for r in h["hydro/input/operating_rule"][:] if b"delta_cross_channel" in bytes(r).lower()]
        assert len(rules)==1
        code,action,condition = [s.decode().lower().strip() for s in rules[0]]
        assert code=="dcc_gate_op" and condition=="true"
        both = " while ".join(
            f"set gate_op(gate=delta_cross_channel,device=cross_channel_gates,direction={name}) to ts(name=dcc_op)/2"
            for name in ("from_node","to_node"))
        assert action==both
    request = operate.series_on_steps(row,ticks,str(base/"runtime/dsstool"))
    assert np.isfinite(request).all() and request.min()>=0. and request.max()<=2.
    meta = dict(file=digest(file),action=action,series=row[-1],fill=row[1],condition=condition)
    return request,meta


def collect(base,history,work,cross,day,method):
    assert day in DAYS and method in NAMES
    cross.mkdir(mode=0o700,exist_ok=True)
    file = cross/(day+"-"+method+".npz")
    report = file.with_suffix(".json")
    assert not file.exists() and not report.exists()
    archive = work/file.name
    t = np.arange(CASES[day]["issue"],CASES[day]["last"]+1,300)
    request,rule = extract(base,t)
    settings = []
    holder = {}
    standard = operate.Operated.gate_settings
    archive_fields = river.read_fields

    def log(op,name):
        value = standard(op,name)
        if name.lower()==GATE:
            settings.append(value)
        return value

    def capture(*args):
        result = archive_fields(*args)
        np.testing.assert_array_equal(t,result[2])
        holder["flow"] = result[3][:,CHANNELS.index(365)]
        return result

    with patch.object(operate.Operated,"gate_settings",log),patch.object(river,"read_fields",capture):
        if method in ("paired","coupled"):
            if archive.exists():
                capture(base,day,method)
            else:
                river.run(base,history,work,day,method)
        elif method=="base":
            ticks,grid,prior,z = opened(day)
            net,_,w,p,*_ = project(base,ticks,grid)
            for k in ("flow","volume","opening_flow"):
                np.testing.assert_array_equal(getattr(w,k),getattr(prior,k))
            for a,b in zip(z,p.z,strict=True):
                np.testing.assert_array_equal(a,b)
            start = np.searchsorted(ticks,t[0])
            np.testing.assert_array_equal(ticks[start:],t)
            holder["flow"] = w.flow[start:,net.channel_ids.index(365)].astype(float)
        else:
            assert origin(base/ARCHIVE,t)>=0
            capture(base,day,method)
    rate = holder["flow"]
    proof = read(archive.with_suffix(".json"))
    assert proof["digest"]==digest(archive) and proof["method"]==method
    with np.load(archive,allow_pickle=False) as z:
        col = river.STATIONS_USED.index("DLC")
        np.testing.assert_array_equal(z["midpoint"][:,col],rate[3::3].mean(axis=1))
        np.testing.assert_array_equal(z["t"],t[3::3])
    data = dict(t=t[1:],request=request[1:],flow=rate[1:])
    meta = dict(day=day,method=method,archive=proof["digest"],rule=rule,water=proof["water"])
    if method!="dsm":
        assert len(settings)==6048
        cfg = np.asarray(settings)[-len(t)+1:]
        assert cfg.shape==(len(t)-1,9)
        assert np.all(cfg[:,:7]==cfg[0,:7]) and np.all(cfg[:,7]==cfg[:,8])
        assert np.all(cfg[:,0]==1.) and np.all(cfg[:,4]==2.)
        data["gate"] = 2.*cfg[:,7]
        meta["device"] = cfg[0,:7].tolist()
        meta["different"] = int(np.count_nonzero(data["request"]!=data["gate"]))
    with file.open("xb") as f:
        np.savez_compressed(f,**data)
    meta["digest"] = digest(file)
    with report.open("x") as f:
        json.dump(meta,f,allow_nan=False,indent=2)
        f.write("\n")
    print(day,method,len(t)-1,meta.get("different"),flush=True)


if __name__=="__main__":
    for pair in sys.argv[5:]:
        collect(*(Path(p) for p in sys.argv[1:5]),*pair.split(":"))
