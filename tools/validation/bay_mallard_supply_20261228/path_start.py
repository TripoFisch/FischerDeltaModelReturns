"""Test two spatial tapers of the second-branch conductivity start."""
from pathlib import Path
from contextlib import chdir
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/"bay_marsh_restart_20261228"


def correction(channel,arm,first,second,original,v):
    if arm not in ("short","long")or channel not in (491,522):
        raise ValueError("invalid path")
    position=(np.arange(len(v))+.5)/len(v)
    if channel==491:
        target=second+(first-second)*position if arm=="short" else second
    else:
        target=(second if arm=="long"else first)*(1-position)
    return original+np.where(v>0,np.clip(.9*target,-2*original/3,2*original),0.)


def run(base,case,arm):
    sys.path.insert(0,str(PRIOR))
    import solve
    from initialize import apply
    prior=PRIOR/("wetstart-"+case+"-double.json")
    reference=json.loads(prior.read_bytes())
    def wrapped(grid,tr,*args):
        before=tr.mass()
        original=tr.c.copy()
        result=apply(grid,tr,*args)
        assert result==reference["start"]
        assert result["received_checks"] and all("skipped"in z for z in result["received_checks"])
        first=result["gauges"][0]["difference"]
        second=result["second"]["difference"]
        memory=tr.tidal_return
        assert memory and tr.split is None
        assert memory.host==grid.channel_ids.index(522)
        change={}
        for channel,up,down in [(490,398,399),(491,399,425),(522,425,428)]:
            j=grid.channel_ids.index(channel)
            assert grid.node_ids[tr.net.up[j]]==up and grid.node_ids[tr.net.down[j]]==down
            if channel==490:
                continue
            sl=slice(tr.net.first[j],tr.net.last[j]+1)
            y=correction(channel,arm,first,second,original[sl],tr.v[sl])
            if channel==522 and arm=="short":
                np.testing.assert_allclose(y,tr.c[sl],atol=1e-9,rtol=0)
                continue
            change[str(channel)]=float((y-tr.c[sl])@tr.v[sl])
            tr.c[sl]=y
        net=sum(change.values())
        tr.added+=net
        memory.edge=tr.c[memory.cells].copy()
        result["path_delta"]=change
        result["added"]+=net
        result["independent"]=float((tr.c-original)@tr.v)
        assert abs(tr.mass()-before-result["added"])<=1.e-11*before
        assert abs(result["independent"]-result["added"])<=1.e-11*before
        assert np.isfinite(tr.c).all()and (tr.c>=0).all()
        return result

    p=Path.cwd()/("supply-"+case+"-"+arm+".npz")
    assert not p.exists() and not p.with_suffix(".json").exists()
    with TemporaryDirectory(dir=Path.cwd())as temp:
        with chdir(temp),patch.object(solve,"apply",wrapped):
            solve.run(base,case,"double")
            raw=Path(prior.stem+".npz")
            info=json.loads(Path(prior.name).read_bytes())
            info["arm"]=arm
            assert info["water"]==reference["water"]
            assert info["before"]==reference["before"]
            for k,v in info["sources"].items():
                if k!=raw.name:
                    assert reference["sources"][k]==v
            p.write_bytes(raw.read_bytes())
            assert solve.driver.file_digest(p)==info["sources"].pop(raw.name)
            info["sources"].update({f.name:solve.driver.file_digest(f)for f in (p,Path(__file__),prior)})
            p.with_suffix(".json").write_text(json.dumps(info,allow_nan=False,indent=2)+"\n")


if __name__=="__main__":
    run(Path(sys.argv[1]).resolve(),*sys.argv[2:])
