"""Non-admitting replay of a retained conic problem to inspect termination without changing any numerical setting."""
import argparse
import json
from pathlib import Path

import clarabel
import numpy as np
from scipy import sparse


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("problem", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    data = np.load(a.problem)
    matrix = sparse.csc_matrix((data['A_data'], data['A_indices'], data['A_indptr']), shape=data['A_shape'])
    energy = sparse.csc_matrix((data['P_data'], data['P_indices'], data['P_indptr']), shape=data['P_shape'])
    settings = clarabel.DefaultSettings()
    settings.verbose, settings.max_threads, settings.max_iter, settings.time_limit = True, 1, 200, 120.
    settings.tol_gap_abs = settings.tol_gap_rel = settings.tol_feas = 1e-9
    solver = clarabel.DefaultSolver(sparse.triu(energy, format='csc'), data['objective_linear'], matrix, data['b'],
        [clarabel.SecondOrderConeT(int(n)) for n in data['cone_dims']], settings)
    result = solver.solve()
    receipt = {'status': str(result.status), 'primal_residual': result.r_prim, 'dual_residual': result.r_dual,
               'objective_repr': repr(result.obj_val), 'dual_objective_repr': repr(result.obj_val_dual),
               'iterations': result.iterations, 'solve_time_s': result.solve_time,
               'x_identical': np.array_equal(result.x, data['x']), 'z_identical': np.array_equal(result.z, data['z']),
               'admitting': False, 'info': repr(solver.get_info()), 'settings': repr(settings)}
    a.output.write_text(json.dumps(receipt, indent=2, allow_nan=False)+'\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    main()
