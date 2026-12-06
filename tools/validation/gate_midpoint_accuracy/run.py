"""Sequential batches of the approved frozen accuracy matrix."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import time

import numpy as np

from controlled import integrate

HERE = Path(__file__).resolve().parent
DEADLINE = datetime(2026, 12, 6, 11, 0, tzinfo=timezone.utc).timestamp()
METHODS = ['fixed-0.125', 'fixed-0.0625', 'adaptive']


def oscillator():
    return {'id': 'oscillator', 'batch': 'other', 'source_ids': ['dimensionless-oscillator'],
            'declaration': {'storage_m2': [1.], 'area_m2': [1.], 'distance_m': [1.], 'edges': [[0, 1]],
                            'depth_m': [40.], 'external_nodes': 1, 'gravity': 1., 'duration_s': 290., 'forcing': 'zero'}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--batch', choices=['retained', 'phase', 'other'], required=True)
    parser.add_argument('--inputs', type=Path, default=HERE/'inputs')
    args = parser.parse_args(); args.output.mkdir(parents=True, exist_ok=True)
    mapping = json.loads((args.inputs/'mapping.json').read_text())
    items = [x for x in mapping['unique_inputs'] if x['batch'] == args.batch]
    if args.batch == 'other':
        items.append(oscillator())
    records = []
    for item in items:
        if item['id'] == 'oscillator':
            eta, u, outputs = np.array([1.]), np.array([0.]), np.r_[0., np.cumsum([1., 1.9]*100)]
        else:
            path = args.inputs/(item['id']+'.npz')
            if hashlib.sha256(path.read_bytes()).hexdigest() != item['npz_sha256']:
                raise ValueError('input bytes differ')
            with np.load(path) as data:
                eta, u, outputs = data['eta_initial_m'], data['velocity_initial_ms'], data['output_time_s']
        methods = METHODS.copy()
        cap = args.batch == 'phase' and 'phase-m15-h0.5' in item['source_ids']
        if cap:
            methods.append('intentional-cap')
        for method in methods:
            folder = args.output/(item['id']+'--'+method); folder.mkdir(exist_ok=False)
            used = sum(json.loads(p.read_text())['raw_array_bytes'] for p in args.output.glob('*/results.json'))
            allowance = 2_000_000_000-used-1_000_000
            options = {'deadline': DEADLINE, 'byte_allowance': max(allowance, 0)}
            if method == 'intentional-cap':
                options.update(budget=1e-14, max_trials=2)
            arrays, result = integrate(item['declaration'], (eta, u), outputs,
                                       'adaptive' if method == 'intentional-cap' else method, **options)
            result.update(id=folder.name, source_ids=item['source_ids'], intentional_cap=method == 'intentional-cap',
                          batch=args.batch, finished_utc=datetime.now(timezone.utc).isoformat())
            declaration = {**item, 'method': method, 'deadline_utc': '2026-12-06T11:00:00Z', 'raw_output_cap': 2_000_000_000}
            (folder/'declaration.json').write_text(json.dumps(declaration, indent=2)+'\n')
            np.savez_compressed(folder/'witness.npz', **arrays)
            (folder/'results.json').write_text(json.dumps(result, indent=2)+'\n')
            records.append(result)
            print(json.dumps({k: result[k] for k in ('id', 'status', 'failure', 'trials', 'solves', 'cpu_seconds')}), flush=True)
    (args.output/(args.batch+'-results.json')).write_text(json.dumps({'cases': records, 'completed_utc': time.time()}, indent=2)+'\n')


if __name__ == '__main__':
    main()
