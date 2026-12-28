"""Observe the actual advective end fluxes without changing transport state."""
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import chdir
from unittest.mock import patch
import numpy as np

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/"bay_marsh_restart_20261228"
sys.path.insert(0,str(PRIOR))
import solve
from initialize import apply

CHANNELS=(489,490)


def watch(grid,tr,series,summary):
    pocket=tr.tidal_return
    net=tr.net
    assert pocket is not None and tr.split is None
    indices=np.array([grid.channel_ids.index(i) for i in CHANNELS])
    ends=np.column_stack((indices,indices+len(net.n)))
    nodes=np.column_stack((net.up[indices],net.down[indices]))
    assert pocket.branch not in ends and pocket.approach not in ends
    summary["nodes"]=[[int(grid.node_ids[j])for j in pair]for pair in nodes]
    assert summary["nodes"]==[[373,398],[398,399]]
    buffers=[slice(net.first[j],net.last[j]+1) for j in indices]
    def sample():
        series["mass"].append([float(tr.c[b]@tr.v[b]) for b in buffers])
        series["volume"].append([float(tr.v[b].sum()) for b in buffers])
    sample()
    original=pocket.route
    advance=pocket.advance
    counters=np.zeros((2,2,4))
    seconds=0.
    def route(rate,flow,total,face,dt):
        nonlocal seconds
        # Positive solver flow enters the node, hence leaves the channel.
        into_node=flow[ends]
        incoming=np.maximum(-into_node,0)*dt
        outgoing=np.maximum(into_node,0)*dt
        counters[:,:,0]+=incoming
        counters[:,:,1]+=outgoing
        counters[:,:,2]+=incoming*tr.cn[nodes]
        counters[:,:,3]+=outgoing*face[ends]
        seconds+=dt
        return original(rate,flow,total,face,dt)
    def step(block,w):
        nonlocal seconds
        assert block is tr
        seconds=0.
        counters.fill(0.)
        status=advance(block,w)
        assert abs(seconds-grid.dt)<1e-6
        series["flux"].append(counters.copy())
        sample()
        return status
    pocket.route=route
    pocket.advance=step


def run(base,case,mode):
    name="wetstart-"+case+"-"+mode
    path=PRIOR/(name+".json")
    expected=json.loads(path.read_bytes())
    series=dict(volume=[],mass=[],flux=[])
    info=dict(case=case,mode=mode,dt=300,channels=CHANNELS)
    def wrapped(grid,tr,*args):
        result=apply(grid,tr,*args)
        watch(grid,tr,series,info)
        return result
    with TemporaryDirectory(dir=Path.cwd())as tmp:
        with chdir(tmp),patch.object(solve,"apply",wrapped):
            solve.run(base,case,mode)
            actual=json.loads(Path(name+".json").read_bytes())
            digest=actual["sources"].pop(name+".npz")
            actual["sources"][name+".npz"]=expected["sources"][name+".npz"]
            assert actual==expected
            with np.load(name+".npz",allow_pickle=False) as y,np.load(path.with_suffix(".npz"),allow_pickle=False)as ref:
                assert y.files==ref.files
                for key in y.files:
                    np.testing.assert_array_equal(y[key],ref[key])
    n=(expected["end"]-expected["origin"])//300
    assert len(series["mass"])==n+1 and len(series["flux"])==n
    assert all(np.isfinite(v).all()for v in series.values())
    p=Path("flux-"+case+"-"+mode+".npz")
    assert not p.exists() and not p.with_suffix(".json").exists()
    np.savez_compressed(p,**series)
    info["replay_digest"]=digest
    info["sources"]={f.name:solve.driver.file_digest(f)for f in
        (Path(__file__),path,path.with_suffix(".npz"),p,PRIOR/"solve.py",PRIOR/"initialize.py",
         HERE.parents[2]/"python/fdmr_plugins/transport/__init__.py")}
    p.with_suffix(".json").write_text(json.dumps(info,allow_nan=False,indent=2)+"\n")


if __name__=="__main__":
    run(Path(sys.argv[1]).resolve(),*sys.argv[2:])
