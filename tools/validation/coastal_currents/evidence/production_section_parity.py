"""Read-only parity of guarded production against the frozen 15 km control."""
from pathlib import Path
from types import SimpleNamespace
import hashlib
import json
import resource
import sys
import time
import tomllib

import numpy as np
from fdmr_plugins.fvcom.correct import match_crossings
from fdmr_runner import coast

started = time.time()
root = Path(sys.argv[1])
folder = root / 'results/fields-h2'
with np.load(folder / 'series.npz') as saved:
    values = {k: saved[k] for k in saved.files}
times, used = values['t'], values['bay_used']
geo = json.loads((folder / 'branches/control/geometry/bay.json').read_text())
p = {**geo, 'join': geo['edges']['coast']}
m = SimpleNamespace(**{k: values['coast_' + k] for k in ['x', 'y', 'tri', 'depth', 'join', 'open']})
keys = ['u', 'v', 'level', 'u_views', 'v_views']
data = {int(t): {k: values['coast_raw_' + k][i] for k in keys} for i, t in enumerate(times)}
donor = {int(t): {k: values['bay_control_' + k][i][..., used] for k in keys} for i, t in enumerate(times)}
source_root = Path(coast.__file__).resolve().parents[2]
cfg_path = source_root / 'regions/sf-bay-delta/coast.toml'
cfg = tomllib.loads(cfg_path.read_text())
segment_m = cfg['join']['segment_m']
assert segment_m == 15000.0
# This is exactly the frozen control's call sequence, independent of the new
# wrapper's validation; final arrays must also match the retained scored bytes.
seg, centres = coast.join_parts(m, segment_m)
td, q = coast.bay_flows(p, m, seg, donor)
before = match_crossings(coast.Plane(m.x, m.y, m.tri, m.depth), m.join.tolist(), m.open.tolist(),
                        centres, data, times, td, q, seg=seg)
after = coast.match_bay_sections(p, m, data, donor, times, segment_m)
assert len(times) == 337 and len(m.join) == 66 and len(after['active']) == 6
assert after['method'] == 'section-discharge-v1'
checks = {}
for k in keys:
    actual = np.stack([after['data'][int(t)][k] for t in times])
    original = np.stack([before['data'][int(t)][k] for t in times])
    scored = values['coast_control_' + k]
    checks[k] = {'shape': list(actual.shape), 'original_call_exact': bool(np.array_equal(actual, original)),
                 'scored_control_exact': bool(np.array_equal(actual, scored)),
                 'maximum_difference': float(np.max(np.abs(actual.astype(float) - scored)))}
    assert checks[k]['original_call_exact'] and checks[k]['scored_control_exact'], checks[k]
for k in ['target', 'after', 'noaa', 'seg']:
    assert np.array_equal(before[k], after[k]), k
assert np.array_equal(after['donor_times'], td)
assert np.array_equal(after['donor_section_discharge'], q)
assert after['support']['interpolated_donor_hours'] == 0
source_paths = [Path(__file__), Path(coast.__file__), cfg_path, folder / 'series.npz',
                source_root / 'python/fdmr_plugins/fvcom/correct.py',
                source_root / 'python/tests/test_coastal_edge_currents.py']
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
print(json.dumps({'passed': True, 'hours': len(times), 'edge_count': len(m.join),
                  'crossing_count': len(after['active']), 'method': after['method'],
                  'segment_m': segment_m, 'fields': checks, 'support': after['support'],
                  'maximum_section_residual_m3_s': float(np.max(np.abs(after['after'] - after['target']))),
                  'sources': {str(path): sha(path) for path in source_paths},
                  'elapsed_s': time.time() - started, 'peak_rss_KiB': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                  'scope': 'All 337 frozen hours and five fields exactly retain the original section control. '
                           'Six section totals, not 66 individual edge fluxes, are constrained. '
                           'No new physics skill, local volume closure, data refresh or deployment is claimed.'}, indent=2))
