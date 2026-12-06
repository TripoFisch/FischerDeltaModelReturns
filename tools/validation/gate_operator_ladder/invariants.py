"""Manufactured production correction tests; explicitly not historical forcing."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from ladder_ops import PRODUCTION

sys.path.insert(0, str(PRODUCTION))
from fdmr_plugins.fvcom.correct import match_crossings


def evaluate():
    x, y = np.meshgrid([0., 1., 2., 3.], [0., 1., 2.])
    tri = []
    for j in range(2):
        for i in range(3):
            a = j * 4 + i
            tri.extend([[a, a + 1, a + 5], [a, a + 5, a + 4]])
    grid = SimpleNamespace(x=x.ravel(), y=y.ravel(), tri=np.array(tri), depth=2 + .1 * y.ravel())
    join, sea = [[0, 4], [4, 8]], [[3, 7], [7, 11]]
    rows = []
    for level in (-.25, .75):
        for target in (-3., 3.):
            u, v = .2 + .03 * grid.y, .05 * grid.x
            before = {'u': u, 'v': v, 'level': np.full(len(u), level),
                      'u_views': np.stack((u + .4, u - .6)), 'v_views': np.stack((v + .1, v - .2))}
            result = match_crossings(grid, join, sea, np.array([[0., 1.]]), {0: before}, np.array([0]), np.array([0]), np.array([[target]]))
            after = result['data'][0]
            delta_u, delta_v = after['u'] - u, after['v'] - v
            common = max(float(np.max(np.abs(after['u_views'] - before['u_views'] - delta_u))),
                         float(np.max(np.abs(after['v_views'] - before['v_views'] - delta_v))))
            shear = max(float(np.max(np.abs(np.diff(after['u_views'], axis=0) - np.diff(before['u_views'], axis=0)))),
                        float(np.max(np.abs(np.diff(after['v_views'], axis=0) - np.diff(before['v_views'], axis=0)))))
            residual = float(np.max(np.abs(result['after'] - target)))
            assert residual < 2e-6 and common < 3e-7 and shear < 3e-7
            assert np.sign(after['u'][[0, 4, 8]].mean()) == np.sign(target)
            rows.append({'level_m': level, 'target_inflow_m3_s': target, 'actual_inflow_m3_s': float(result['after'][0, 0]),
                         'largest_target_residual_m3_s': residual, 'largest_common_increment_error_m_s': common,
                         'largest_view_contrast_change_m_s': shear, 'largest_added_speed_m_s': result['added_speed']})
    return {'passed': True, 'scope': 'Manufactured signed forcing through unchanged baseline production match_crossings; no historical forcing or ADCP score.',
            'cases': rows, 'interpretation': 'The depth-uniform increment changes bulk current and preserves surface-minus-bed contrast within float32 rounding. It cannot remove a residual vertical-shape error by itself.'}


if __name__ == '__main__':
    result = evaluate()
    path = Path(sys.argv[1]) / 'evidence' / 'manufactured-invariants.json'
    with path.open('x') as stream:
        stream.write(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
