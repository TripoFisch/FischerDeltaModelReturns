"""Non-admitting physical/numerical audit of rejected full-cohort intervals."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy import sparse

from tools.validation.coastal_flux_e3.method import interpolate_psi, split_float32
from tools.validation.coastal_join_cubic.diagnostics import diagnostics
from tools.validation.coastal_join_cubic.method import Constrained
from tools.validation.coastal_join_cubic.model import Inputs
from tools.validation.coastal_join_cubic.probe import sha, write


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path);p.add_argument('results',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args();a.output.mkdir(exist_ok=False)
    source=json.loads((a.results/'results.json').read_text())
    assert source['completed'] and source['solver_failures']
    plan=json.loads((a.results/'declaration.json').read_text())['plan']
    i=Inputs(a.root);c=Constrained(i,plan);rows=[]
    for label in sorted(source['solver_failures']):
        folder=a.results/'tasks'/label
        receipt=json.loads((folder/'result.json').read_text())
        assert receipt['kind']=='interval'
        index=receipt['index'];z=np.load(folder/'unaccepted.npz')
        bubble=z['original_lift']+c.free@z['returned_free']
        left=np.load(a.results/'tasks'/f'hour-{index:03d}'/'solution.npz')['psi']
        right=np.load(a.results/'tasks'/f'hour-{index+1:03d}'/'solution.npz')['psi']
        np.savez_compressed(a.output/f'{label}-returned.npz',left=left,right=right,bubble=bubble)
        packed=[sum(v.astype(float) for v in split_float32(part)) for part in (left,right,bubble)]
        row={'label':label,'index':index,'original_status':receipt['status'],'admitted':False,'fractions':[],
            'original_receipt_sha256':sha(folder/'result.json'),'iterations':receipt['iterations']}
        for fraction in (.25,.5,.75):
            fields=i.fields(index,fraction)
            row['fractions'].append({'fraction':fraction,'float64':diagnostics(i,fields,interpolate_psi(left,right,bubble,fraction)),
                'serialized_hi_lo':diagnostics(i,fields,interpolate_psi(*packed,fraction))})
        problem=np.load(folder/'failed-cone.npz')
        matrix=sparse.csc_matrix((problem['A_data'],problem['A_indices'],problem['A_indptr']),shape=problem['A_shape'])
        residual=matrix@problem['x']+problem['s']-problem['b'];actual=problem['b']-matrix@problem['x']
        dims=problem['cone_dims'];starts=np.r_[0,np.cumsum(dims)[:-1]];violations=[]
        for dim in np.unique(dims):
            values=actual[starts[dims==dim,None]+np.arange(dim)[None]]
            violations.append(float(np.max(np.linalg.norm(values[:,1:],axis=1)-values[:,0])))
        nonzero=np.abs(problem['A_data']);nonzero=nonzero[nonzero>0]
        row['numerical']={'actual_guarded_cone_max_violation':max(violations),
            'slack_equation_max_abs_residual':float(np.abs(residual).max()),
            'max_abs_scaled_y':float(np.abs(problem['x']).max()),'max_abs_unscaled_x':float(np.abs(z['returned_free']).max()),
            'A_nonzero_abs_quantiles':np.quantile(nonzero,[0,.01,.5,.99,1]).tolist(),
            'not_iteration_limit':receipt['iterations'][-1]['iterations']<plan['solver']['maximum_iterations']}
        rows.append(row)
    report={'admitted':False,'source_sha256':sha(__file__),'original_results_sha256':sha(a.results/'results.json'),
        'scope':'All failed intervals, exact endpoint+returned bubble arrays, decode components before interpolation; cannot override original Solved-only admission.','rows':rows}
    write(a.output/'diagnosis.json',report)
    print(json.dumps({'intervals':len(rows),'failures':[{'label':r['label'],'numerical':r['numerical'],
        'all_physical_gates_pass':all(all(f[m]['gates'].values()) for f in r['fractions'] for m in ('float64','serialized_hi_lo'))} for r in rows]}))


if __name__=='__main__':main()
