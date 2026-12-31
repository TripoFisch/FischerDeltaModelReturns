"""Read back an entire historical exchange run and check the floats actually written."""
from pathlib import Path
import json
import sys
from tempfile import TemporaryDirectory
import time

import numpy as np

from qdiag import (boundary, correct, edge_flux, edge_normals, exchange, fdmr_py,
                   load_inputs, summaries)


def replay(root,issue):
    m,f,grid,obs,direct,covered,support = load_inputs(root,issue)
    assert direct.all()
    before,_,_,_ = boundary(m,f)
    target = obs - correct.tidal_mean(before,3600/support["step_s"])
    out = {"support":support}
    join = edge_normals(m, m.edges["delta"])
    sea = edge_normals(m, m.edges["coast"])
    errors = []
    times = []
    original = []
    n = len(m.x)
    with TemporaryDirectory() as scratch:
        start = time.process_time()
        days = exchange.history(m,root/"bay/sf-bay-delta",Path(scratch),180,2,12,(grid,obs))
        out["cpu_s"] = time.process_time()-start
        out["days_written"] = len(days)
        for file in days:
            _,_,nodes,_,steps,t0,step,fields = fdmr_py.read_field_file(str(file))
            assert nodes==n
            data = {k:np.array(x,dtype=float).reshape(steps,n) for k,_,x in fields}
            for j in range(steps):
                i = len(times)
                assert t0+j*step == grid[i]
                times.append(grid[i])
                z = data["level"][j]
                np.testing.assert_array_equal(z,f["level"][i])
                raw = f["u"][i].astype(float),f["v"][i].astype(float)
                change = data["u"][j]-raw[0],data["v"][j]-raw[1]
                q = -edge_flux(m,join,*raw,z).sum()
                original.append(q)
                errors.append([-edge_flux(m,join,*change,z).sum()-target[i],
                               edge_flux(m,sea,*change,z).sum()-target[i]])
    assert len(times)==len(grid)
    d = np.asarray(errors).T
    out["max_element_flux_discrepancy_m3_s"] = float(np.max(abs(before-original)))
    out["join_max_error_m3_s"],out["ocean_max_error_m3_s"] = np.max(abs(d),1).tolist()
    out["frames_outside_limit"] = (abs(d)>.01+2e-6*abs(target)).sum(1).tolist()
    corrected = correct.tidal_mean(np.asarray(original)+target+d[0],3600/support["step_s"])
    out["tidal_mean"] = summaries(corrected)
    out["target_error_m3_s"] = summaries(corrected[covered]-obs[covered])
    return out


if __name__=="__main__":
    root,dest = map(Path,sys.argv[1:3])
    report = replay(root,"20261230T2100Z")
    with dest.open("x") as fp:
        json.dump(report,fp,indent=2,allow_nan=False)
        fp.write("\n")
