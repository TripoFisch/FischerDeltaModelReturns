"""Non-admitting audit of every returned development endpoint, unchanged gates."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy import sparse

from tools.validation.coastal_flux_e3.method import split_float32

from .diagnostics import diagnostics
from .method import Constrained
from .model import Inputs
from .probe import sha, write


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root', type=Path)
    p.add_argument('results', type=Path)
    p.add_argument('output', type=Path)
    a = p.parse_args()
    a.output.mkdir(exist_ok=False)
    plan = json.loads((Path(__file__).parent/'plan.json').read_text())
    i = Inputs(a.root)
    c = Constrained(i, plan)
    rows = []
    for folder in sorted((a.results/'tasks').glob('hour-*')):
        r = json.loads((folder/'result.json').read_text())
        if r['success']:
            psi = np.load(folder/'solution.npz')['psi']
        else:
            saved = np.load(folder/'unaccepted.npz')
            psi = saved['original_lift']+c.free@saved['returned_free']
        np.savez_compressed(a.output/f'{folder.name}-returned.npz', psi=psi)
        decoded = sum(x.astype(float) for x in split_float32(psi))
        row = {'label': folder.name, 'index': r['index'], 'original_status': r['status'],
            'admitted': False, 'float64': diagnostics(i, i.fields(r['index']), psi),
            'serialized_hi_lo': diagnostics(i, i.fields(r['index']), decoded)}
        if not r['success']:
            arrays = np.load(folder/'failed-cone.npz')
            matrix = sparse.csc_matrix((arrays['A_data'], arrays['A_indices'], arrays['A_indptr']), shape=arrays['A_shape'])
            norms = np.abs(arrays['A_data'])
            norms = norms[norms>0]
            row['scales'] = {'max_abs_normalized_free_x': float(np.abs(arrays['x']).max()),
                'max_abs_psi': float(np.abs(psi).max()), 'max_abs_linear_objective': float(np.abs(arrays['objective_linear']).max()),
                'A_nonzero_abs_quantiles': np.quantile(norms,[0,.01,.5,.99,1]).tolist(),
                'equation_residual_max_abs': float(np.abs(matrix@arrays['x']+arrays['s']-arrays['b']).max())}
        rows.append(row)
    result = {'admitted': False, 'reason': 'Descriptive physical audit cannot override original Solved-only gate.',
        'source_sha256': sha(__file__), 'original_results_sha256': sha(a.results/'results.json'), 'rows': rows}
    write(a.output/'diagnosis.json', result)
    print(json.dumps({'endpoints':len(rows), 'rejected_statuses':[{k:r[k] for k in ('label','original_status','scales')} for r in rows if 'scales' in r]}))


if __name__ == '__main__':
    main()
