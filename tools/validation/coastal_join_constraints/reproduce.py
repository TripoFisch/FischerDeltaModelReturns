"""Offline decisive rejection checks after extracting both public archives."""
import argparse
import hashlib
import importlib.machinery
import importlib.util
import json
from pathlib import Path

import numpy as np
from scipy import sparse


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    a=p.parse_args(); root=a.root
    manifest=json.loads((root/'manifest.json').read_text())
    for name,entry in manifest['files'].items():
        data=(root/name).read_bytes()
        assert len(data)==entry['bytes'] and hashlib.sha256(data).hexdigest()==entry['sha256'],name
    loader=importlib.machinery.SourceFileLoader('local_bound',str(root/'source/local_bound.py.txt'))
    spec=importlib.util.spec_from_loader(loader.name,loader); local=importlib.util.module_from_spec(spec);loader.exec_module(local)
    statuses=json.loads((root/'records/full-status-tables.json').read_text())
    expected={'full1':{'unconstrained_admissible':224,'solved':76,'AlmostSolved':36,'PrimalInfeasible':1},
        'raw-full1':{'unconstrained_admissible':254,'solved':58,'AlmostSolved':24,'PrimalInfeasible':1}}
    bounds=[]
    for name,diagnosis in (('full1','diagnosis1'),('raw-full1','raw-diagnosis1')):
        assert statuses[name]['statuses']==expected[name]
        assert [r['hour'] for r in statuses[name]['rows']]==list(range(337))
        retained=json.loads((root/f'records/{diagnosis}/local-hour268.json').read_text())
        edges=[(e['a'],e['b'],np.array(e['normal']),e['M0'],e['M1']) for e in retained['constraints']]
        _,check=local.local_minimum(np.array(retained['xy']),np.array(retained['H']),np.array(retained['base_u']),edges)
        ratio=check['maximum_gradient']/retained['control_global_gradient_s_inv']
        np.testing.assert_allclose(ratio,retained['lower_bound_over_control'],rtol=1e-12)
        assert check['solved'] and check['active_subgradient_contains_zero'] and ratio>2
        arrays=np.load(root/f'records/{name}/tasks/hour-268/failed-cone.npz')
        matrix=sparse.csc_matrix((arrays['A_data'],arrays['A_indices'],arrays['A_indptr']),shape=arrays['A_shape'])
        z,b,dims=arrays['z'],arrays['b'],arrays['cone_dims']
        starts=np.r_[0,np.cumsum(dims)[:-1]];original=b.copy();original[starts]+=1e-6
        actual={'b_dot_z_guarded':float(b@z),'b_dot_z_original_limits':float(original@z),
            'At_z_infinity':float(np.abs(matrix.T@z).max()),
            'max_dual_cone_violation':float(max(np.linalg.norm(z[s+1:s+n])-z[s] for s,n in zip(starts,dims))),
            'max_abs_z':float(np.abs(z).max())}
        saved=json.loads((root/f'records/{diagnosis}/dual-hour268.json').read_text())
        for key,value in actual.items():np.testing.assert_allclose(value,saved[key],rtol=1e-10,atol=1e-10)
        bounds.append({'branch':name,'necessary_gradient_ratio':ratio,'original_cap':2,'dual':actual})
    result={'success':True,'payload_hashes_verified':len(manifest['files']),'full_hours_per_branch':337,
        'necessary_bounds':bounds,'claim':'Both P2 families fail the retained engineering gradient screen. No claim of physically impossible ocean flow or complete continuity closure.'}
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
