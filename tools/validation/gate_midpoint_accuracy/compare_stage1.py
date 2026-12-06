"""Post-run full-support comparison; does not rewrite either frozen score."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from reference import exact


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage1', type=Path); p.add_argument('stage2_report', type=Path); p.add_argument('output', type=Path)
    args = p.parse_args()
    old = json.loads((args.stage1/'manifest.json').read_text())
    new = json.loads(args.stage2_report.read_text())
    rows = []
    for item in old['cases']:
        path = args.stage1/(item['id']+'.npz')
        if hashlib.sha256(path.read_bytes()).hexdigest() != item['compact_file_sha256']:
            raise ValueError('compact original differs')
        dec = item['declaration']
        with np.load(path) as data:
            time, eta, u = data['time_s'], data['eta_m'], data['velocity_ms']
            for key in data.files:
                if hashlib.sha256(data[key].tobytes()).hexdigest() != item['arrays'][key]['sha256']:
                    raise ValueError('original array identity differs')
        ref_eta, ref_u = exact(dec, eta[0], u[0], time)
        m, a, d, g = np.array(dec['storage_m2']), np.array(dec['area_m2']), np.array(dec['distance_m']), dec['gravity']
        scale = np.sqrt(g*np.sum(m*eta[0]**2)+np.sum(a*d*u[0]**2))
        if scale == 0:
            scale = np.sqrt(g*np.sum(m))*1e-4
        error = np.sqrt(g*np.sum((eta-ref_eta)**2*m, axis=1)+np.sum((u-ref_u)**2*a*d, axis=1))/scale
        matching = [x for x in new['cases'] if item['id'] in x['source_ids'] and not x['intentional_cap']]
        if len(matching) != 3:
            raise ValueError('missing Stage2 counterpart')
        rows.append({'source_id': item['id'], 'stage1_scheme': dec['scheme'], 'original_outputs': len(time),
                     'first_nonwet_mathematical_state_s': item['results']['first_nonwet_mathematical_state_s'],
                     'stage1_recomputed_maximum_relative_state_error': float(np.max(error)),
                     'stage1_recomputed_final_relative_state_error': float(error[-1]),
                     'stage2': {x['method']: {key: x[key] for key in ('status', 'maximum_relative_state_error', 'final_relative_state_error', 'cpu_seconds', 'solves')} for x in matching}})
    args.output.write_text(json.dumps({'scope': 'Post-run comparison on every original timestamp. Uses frozen Stage2 exact reference, including explicit numerical-null handling. Original Stage1 scores remain unchanged. Nonphysical kick/drift trajectories are not accuracy evidence for hydraulics.', 'cases': rows}, indent=2)+'\n')
    print(json.dumps({'compared_source_cases': len(rows)}))


if __name__ == '__main__':
    main()
