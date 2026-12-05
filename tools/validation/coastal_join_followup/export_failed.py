"""Read-only retained coefficient extraction for independent gradient checks."""
import argparse
import json
from pathlib import Path

import numpy as np

from tools.validation.coastal_flux_e3.probe import Inputs
from .probe import recover_transport, sha, write

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('root', type=Path)
p.add_argument('result', type=Path)
p.add_argument('output', type=Path)
args = p.parse_args()
result = json.loads((args.result/'results.json').read_text())
inputs = Inputs(args.root)
rows = []
with np.load(args.result/'solutions.npz') as data:
    for row in result['rows']:
        metrics = row['float64']
        if metrics['gates']['gradient']:
            continue
        h, u, _, _ = inputs.fields(row['hour_index'], row['fraction'])
        cell = metrics['worst_gradient_triangle']
        nodes = inputs.model.tri[cell]
        q = recover_transport(inputs.model, data[row['label']])[cell]
        rows.append({'label': row['label'], 'triangle': cell, 'xy': inputs.model.xy[nodes].tolist(),
                     'H': h[nodes].tolist(), 'u': u[nodes].tolist(), 'q': q.tolist(),
                     'reported_gradient': metrics['analytic_max_interior_gradient_s_inv'],
                     'control_global_gradient': metrics['control_max_gradient_s_inv'],
                     'reported_ratio': metrics['max_gradient_ratio']})
write(args.output, {'scope': 'Exact retained float64 coefficients only; no new solve or carrier. Both precision modes failed the same four times.',
      'source_sha256': sha(Path(__file__)), 'results_sha256': sha(args.result/'results.json'),
      'coefficients_sha256': sha(args.result/'solutions.npz'), 'rows': rows})
print(json.dumps({'slices': len(rows), 'output': str(args.output)}))
