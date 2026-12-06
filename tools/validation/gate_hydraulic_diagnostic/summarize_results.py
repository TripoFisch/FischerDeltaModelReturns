"""Recompute every number used in the compact final narrative."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np


def full_comparison(a,b):
    t,ia,ib=np.intersect1d(a['time_s'],b['time_s'],return_indices=True)
    if not np.array_equal(t,a['time_s']):raise ValueError('missing exact reference clocks')
    u=a['gate_face_velocity_ms'][ia]-b['gate_face_velocity_ms'][ib]
    v=a['gate_volume_m3'][ia]-b['gate_volume_m3'][ib]
    surface=v.sum(axis=2)/(125*500)
    return {'samples':len(t),'last_time_s':float(t[-1]),'velocity_rms_ms':float(np.sqrt(np.mean(u*u))),
            'velocity_max_ms':float(np.max(abs(u))),'surface_rms_m':float(np.sqrt(np.mean(surface*surface)))}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('retained',type=Path);p.add_argument('output',type=Path)
    args=p.parse_args();root=args.retained
    first=json.loads((root/'returned/score-b.json').read_text())
    held=json.loads((root/'returned/heldout-native-score-e.json').read_text())
    coupled=json.loads((root/'returned/heldout-coupled-score-e.json').read_text())
    fine=np.load(root/'inputs/fine-witness.npz')
    result={'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'first_seven':{k:{x:v['common_time_comparison'][x] for x in ('common_samples','velocity_rms_ms','velocity_max_ms','surface_rms_m','interface_rms_m')} for k,v in first['cases'].items()},
            'full_exposed':{'baseline':full_comparison(np.load(root/'inputs/original-witness.npz'),fine),
                            'equal':full_comparison(np.load(root/'returned/heldout-coupled-e/exposed_equal_full-equal/witness.npz'),fine)},
            'heldout_standalone':{},'heldout_coupled':{k:v.get('comparison') for k,v in coupled['cases'].items()},
            'native_completion_count':len(held['cases']),
            'all_native_inventory_cfl_gates':all(v['finite'] and v['nonnegative'] and v['budget_pass'] and v['cfl_limit_compliance'] and v['declared_horizon_complete'] for v in held['cases'].values()),
            'coupled_audit_count':len(coupled['cases']),
            'all_coupled_audits_pass':all(v['audit']['status']=='pass' for v in coupled['cases'].values())}
    for name,row in held['cases'].items():
        if 'known_wave' in row:
            w=row['known_wave'];result['heldout_standalone'][name]={key:w[key] for key in
                ('maximum_surface_perturbation_m','amplitude_ratio_max','amplitude_ratio_final','semidiscrete','all_resolved_mode_amplitude_max_m')}
        else:result['heldout_standalone'][name]={key:row[key] for key in
                ('still_pass','velocity_max_ms','level_change_max_m','same_clock_fine_comparison') if key in row}
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
