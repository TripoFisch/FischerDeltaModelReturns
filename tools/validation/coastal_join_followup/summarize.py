"""Descriptive comparison of complete retained support; no calibration or model run."""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
current = json.loads((HERE/'evidence/global/results.json').read_text())
previous = json.loads((HERE.parent/'coastal_flux_e4/results_summary.json').read_text())
prior = {(row['hour_index'], row['fraction']): row for row in previous['rows']}
rows = []
for row in current['rows']:
    key = row['hour_index'], row['fraction']
    old, new = prior[key], row['serialized_hi_lo']
    rows.append({'label': row['label'], 'old_gradient_ratio': old['E4_gradient_ratio'],
        'new_gradient_ratio': new['max_gradient_ratio'], 'old_tangent_ratio': old['E4_tangent_ratio'],
        'new_tangent_ratio': new['max_tangent_jump_over_control_max_speed'],
        'old_gradient_pass': old['gates']['gradient'], 'new_gradient_pass': new['gates']['gradient']})
assert len(rows) == len(prior) == 16
seam = json.loads((HERE/'evidence/seam-ledger.json').read_text())['rows']
level = np.array([row['bay_minus_coast_level_m'] for row in seam]).reshape(16, 66, 2)
bed = np.array([np.array(row['bay_bed_m'])-row['coast_bed_m'] for row in seam])
normal = np.array([row['bay_minus_coast_normal_velocity_m_s'] for row in seam])
summary = {'scope': 'Retained development support and numerical regularization; not observations or forecast skill',
    'rows': rows, 'gradient_improved_points': sum(r['new_gradient_ratio'] < r['old_gradient_ratio'] for r in rows),
    'gradient_worsened_points': sum(r['new_gradient_ratio'] > r['old_gradient_ratio'] for r in rows),
    'old_failures': [r['label'] for r in rows if not r['old_gradient_pass']],
    'new_failures': [r['label'] for r in rows if not r['new_gradient_pass']],
    'seam': {'edge_time_pairs': len(seam), 'max_bed_difference_m': float(np.abs(bed).max()),
        'mean_Bay_minus_coast_level_per_time_m': level.mean(axis=(1, 2)).tolist(),
        'spatial_level_sd_per_time_m': level.std(axis=(1, 2)).tolist(),
        'max_absolute_level_difference_m': float(np.abs(level).max()),
        'median_absolute_normal_velocity_difference_m_s': float(np.median(np.abs(normal))),
        'max_absolute_normal_velocity_difference_m_s': float(np.abs(normal).max()),
        'interpretation': 'Separate model levels differ; this does not diagnose a vertical datum error.'}}
(HERE/'evidence/comparison.json').write_text(json.dumps(summary, indent=2)+'\n')
print(json.dumps({key: value for key, value in summary.items() if key not in ('rows', 'seam')}))
