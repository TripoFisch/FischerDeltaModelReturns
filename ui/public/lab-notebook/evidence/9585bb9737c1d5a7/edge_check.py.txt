"""Recreate the failed wall assumption only on the invariant test field."""
import ctypes
import json
from pathlib import Path
import subprocess
import tempfile
import numpy as np
import flow


def main():
    gradient = """const double grad=(q[r]-q[l]).component(axis)*.5*inverse[f];
                            balance[l]+=grad;
                            balance[r]+=grad;"""
    source = Path("transport.cpp.txt").read_text()
    assert source.count(gradient)==1
    with tempfile.TemporaryDirectory() as d:
        path = Path(d)/"edge.cpp"
        path.write_text(source.replace(gradient,"balance[l]+=u; balance[r]-=u;"))
        dest = path.with_suffix(".so")
        subprocess.run(["g++","-std=c++17","-O3","-shared","-fPIC",str(path),"-o",str(dest)],check=True)
        lib = ctypes.CDLL(str(dest))
        lib.advance.argtypes = flow.advance.argtypes
        lib.advance.restype = ctypes.c_int
        flow.advance = lib.advance
        use = np.ones((5,6),bool)
        use[2,2] = False
        q = np.linspace(0,4*np.pi,54)[:,None]
        v = .01*np.stack([np.sin(q),np.cos(q)],axis=-1)
        mean = np.broadcast_to(v,(54,use.sum(),2))
        args = dict(h=.023,z=np.linspace(.003,.0195,12),dt=2.,nu=1.e-6,dx=.006,dy=.006)
        ref,_ = flow.predict("fixed",mean,use,**args)
        test,_ = flow.predict("return",mean,use,**args)
        err = abs(test-ref)
        assert err.max()>1.e-12
        result = dict(samples=int(err.size),failures=int((err>1.e-12).sum()),max_mps=float(err.max()))
        Path("edge.json").write_text(json.dumps(result,indent=2)+"\n")
        print(result)


if __name__=="__main__":
    main()
