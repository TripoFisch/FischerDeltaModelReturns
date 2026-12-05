"""Post-outcome depth-transport diagnostic including a centered level tendency."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import runpy
import sys
import numpy as np

base = Path(sys.argv[2])
with contextlib.redirect_stdout(io.StringIO()):
    ns = runpy.run_path(str(base))
held, tri, area, seam = (ns[k] for k in ('held', 'tri', 'area', 'seam'))
times = held['control'][0]
assert np.all(np.diff(times) == 3600)
eta = held['control'][1][:, 2]
storage = ((eta[2:] - eta[:-2]) / 7200)[:, tri].mean(axis=2)
result = {}
for name in ('control', 'E1'):
    residual = held[name][2]['divhu'][1:-1] + storage
    result[name] = {
        'area_weighted_rms_mps': float(np.sqrt(np.mean(residual**2 @ area / area.sum()))),
        'seam_mps': ns['summarize'](residual[:, seam]),
        'interior_mps': ns['summarize'](residual[:, ~seam]),
        'all_mps': ns['summarize'](residual),
    }
result['storage_only_mps'] = ns['summarize'](storage)
result['seam_storage_only_mps'] = ns['summarize'](storage[:, seam])
result['seam_maximum_published_bed_depth_m'] = float(ns['depth'][tri[seam]].max())
print(json.dumps({
    'created_as': 'Post-outcome explanatory diagnostic; not a predeclared promotion gate.',
    'method': 'Centered two-hour finite difference of published level plus exact triangle mean divergence of P1 H times P1 velocity, on identical 335 interior hourly labels.',
    'hours': len(times)-2,
    'triangles': len(tri),
    'seam_triangles': int(seam.sum()),
    'results': result,
    'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    'base_diagnostic_sha256': hashlib.sha256(base.read_bytes()).hexdigest(),
    'field_sha256': ns['sources'],
    'scope': 'Projected carried-field continuity diagnostic, not measured mass imbalance or literal water-level drift. Coastal transport is capped at upper 100 m in deeper water, so full-domain sea-surface continuity is not a complete physical budget there; shared-edge cells are shallower and their depth range is reported. No lateral/vertical unresolved source term is inferred. Both branches have identical levels; storage tendency cannot compensate the incremental correction.',
}, indent=2))
