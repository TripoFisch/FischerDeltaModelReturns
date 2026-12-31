"""Measure prefix invariance before encoding and after writing floating fields."""
from contextlib import closing
from pathlib import Path
import sys
import json
import numpy as np
import fdmr_py
from fdmr_store import Store

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"tidal_network_fortnight_20261231"))
sys.path.insert(0,"/opt/sturgeon-compute/216-a")
import trial
import bay_network
from fdmr_runner import network_run

KEEP = {"flow_down","flow_up","area","level","salinity","depth"}


def test_run(folder, runner, region, store):
    fields = {}
    original = fdmr_py.write_field_file
    simulate = network_run.open_network.simulate
    response = []
    def measure(d, every=1, watch=None, salt=None, series=None, channels=False):
        shapes = bay_network._layout(d,every,bool(salt))
        response.append(bay_network._nbytes(shapes))
        return simulate(d,every=every,watch=watch,salt=salt,series=series,channels=channels)
    def intercept(path, reach, dims, n, layers, steps, stamp, step, values):
        new = []
        for field, unit, compact, v in values:
            if field in KEEP:
                fields.setdefault((field,stamp), np.array(v,dtype=np.float64).reshape(steps,n))
                compact = False
            new.append((field,unit,compact,v))
        original(path,reach,dims,n,layers,steps,stamp,step,new)
    fdmr_py.write_field_file = intercept
    network_run.open_network.simulate = measure
    try:
        result = trial.outcome(runner, region, store, folder)
    finally:
        fdmr_py.write_field_file = original
        network_run.open_network.simulate = simulate
    result["protocolBytes"] = response
    result["fieldBytes"] = sum(p.stat().st_size for p in folder.rglob("*.fdf"))
    traces = {name:np.concatenate([fields[k] for k in sorted(fields) if k[0]==name])
              for name in result["fields"]}
    return result,traces


def check_bytes(old, new, short):
    rows = {}
    days = json.loads((old/"latest/reach.json").read_bytes())["time"]["days"]
    split = (short["last"]//86400*86400-short["first"])//900
    for f in short["fields"]:
        kind = "quality" if f in ("depth","salinity") else "flow"
        start,step,x = trial.cycle_fields.read_days(old/"latest","tidal",days,[f],kind)
        delta = np.abs(x[f]-short["fields"][f])
        rows[f] = [float(np.nanmax(delta[:split])),float(np.nanmax(delta[split:]))]
    return dict(short=rows, longBytes=sum(p.stat().st_size for p in new.rglob("*.fdf")))


def main(base, name, folder):
    dest = base/folder/name
    dest.mkdir(parents=True)
    region = HERE.parents[2]/"regions"/name
    with closing(Store(base/"fdmr.sqlite")) as store:
        a,x = test_run(dest/"control",network_run.run,region,store)
        b,y = test_run(dest/"candidate",trial.candidate(),region,store)
    native = {}
    for k,v in x.items():
        w = np.ascontiguousarray(y[k][:len(v)])
        mask = v.view(np.uint64)!=w.view(np.uint64)
        bad = np.argwhere(mask)
        native[k] = dict(changed=int(mask.sum()), max=float(np.nanmax(np.abs(v-w))),
                         times=[(int(a["first"]+900*i),int(j)) for i,j in bad[:4]])
    short = base/"attempt2"/name
    compression = check_bytes(short/"control", short/"candidate", a)
    results = trial.compare(a,b)
    results.update(native=native,compression=compression)
    (dest/"summary.json").write_text(json.dumps(results,indent=2,allow_nan=False)+"\n")
    print(name,b["protocolBytes"],{k:v["changed"] for k,v in native.items()})


if __name__=="__main__":
    main(Path(sys.argv[1]),*sys.argv[2:])
