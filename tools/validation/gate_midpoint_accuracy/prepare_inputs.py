"""Exact full-input mapping from the completed stage-1 cohort, before outcomes."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage1', type=Path); parser.add_argument('output', type=Path)
    args = parser.parse_args(); args.output.mkdir(parents=True, exist_ok=False)
    groups, sources = {}, []
    for folder in sorted(args.stage1.iterdir()):
        if not (folder/'declaration.json').is_file():
            continue
        original = json.loads((folder/'declaration.json').read_text())
        dec = {k: original[k] for k in ('storage_m2', 'area_m2', 'distance_m', 'edges', 'depth_m', 'external_nodes', 'gravity', 'duration_s', 'forcing')}
        dec['forcing_parameters'] = {} if dec['forcing'] == 'zero' else {
            'left_external_head_amplitude_m': 1e-4, 'head_period_s': 300., 'head_phase': 'sine',
            'source_cell': 7, 'source_amplitude_m3s': .01, 'source_period_s': 200., 'source_phase': 'cosine'}
        with np.load(folder/'witness.npz') as raw:
            values = {'eta_initial_m': raw['eta_m'][0], 'velocity_initial_ms': raw['velocity_ms'][0], 'output_time_s': raw['time_s']}
        h = hashlib.sha256(json.dumps(dec, sort_keys=True, separators=(',', ':')).encode())
        for key, value in values.items():
            h.update(key.encode()); h.update(value.dtype.str.encode()); h.update(str(value.shape).encode()); h.update(value.tobytes())
        identity = h.hexdigest()
        if identity not in groups:
            name = 'case-'+identity[:16]
            if original['id'].startswith('phase-'):
                batch = 'phase'
            elif 'early' in original['id'] or 'terminal' in original['id']:
                batch = 'retained'
            else:
                batch = 'other'
            groups[identity] = {'id': name, 'input_sha256': identity, 'batch': batch, 'source_ids': [], 'declaration': dec}
            np.savez_compressed(args.output/(name+'.npz'), **values)
            groups[identity]['npz_sha256'] = hashlib.sha256((args.output/(name+'.npz')).read_bytes()).hexdigest()
        groups[identity]['source_ids'].append(original['id'])
        sources.append({'id': original['id'], 'input_sha256': identity, 'witness_sha256': hashlib.sha256((folder/'witness.npz').read_bytes()).hexdigest(),
                        'declaration_sha256': hashlib.sha256((folder/'declaration.json').read_bytes()).hexdigest()})
    if len(sources) != 30:
        raise ValueError('stage-1 cohort differs')
    (args.output/'mapping.json').write_text(json.dumps({'source_cases': sources, 'unique_inputs': list(groups.values()),
        'identity_scope': 'Every geometry coefficient, edge, initial state, forcing declaration and exact original output time array; source scheme label excluded.'}, indent=2)+'\n')
    print(json.dumps({'source_cases': len(sources), 'unique_inputs': len(groups)}))


if __name__ == '__main__':
    main()
