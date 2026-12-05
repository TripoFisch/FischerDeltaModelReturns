"""Inspect fixed source/observation support without scoring any candidate."""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import numpy as np


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--original', type=Path, required=True)
    p.add_argument('--repaired', type=Path, required=True)
    p.add_argument('--plan', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    result = {'created_utc': dt.datetime.now(dt.timezone.utc).isoformat(), 'plan_sha256': sha(a.plan), 'source_sha256': sha(Path(__file__)), 'radar': {}, 'sources': {}}
    for reach in ['bay', 'coast']:
        f = a.original/'input'/reach/'hfradar_ucsdHfrW2.npz'
        with np.load(f) as d:
            t, u, v = d['t'], d['u'], d['v']
            result['radar'][reach] = {'file': str(f), 'sha256': sha(f), 'keys': d.files, 'shape': list(u.shape), 'start': int(t[0]), 'end': int(t[-1]), 'unique_steps_seconds': np.unique(np.diff(t)).tolist(), 'valid_vector_pairs': int((np.isfinite(u)&np.isfinite(v)).sum()), 'lon_range': [float(d['lon'].min()), float(d['lon'].max())], 'lat_range': [float(d['lat'].min()), float(d['lat'].max())]}
        sf = f.with_suffix('.status.json')
        if sf.exists():
            result['radar'][reach]['status'] = json.loads(sf.read_text())
    for name, path in [('bay_hours', a.repaired/'additional/bay/hours'), ('bay_forecast', a.repaired/'additional/bay/forecast'), ('coast_boxes', a.original/'input/coast/boxes'), ('coast_forecast', a.repaired/'additional/coast/forecast')]:
        files = sorted(path.glob('*.npz'))
        rows = []
        for f in files:
            with np.load(f) as d:
                rows.append({'file': str(f), 'sha256': sha(f), 'keys': d.files, 'shapes': {k: list(d[k].shape) for k in ['u','v','level','u_views','v_views','u_top','v_top'] if k in d}})
        result['sources'][name] = {'files': rows, 'count': len(rows)}
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(result, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    print(json.dumps({'radar': result['radar'], 'sources': {k: {'count': v['count'], 'first': v['files'][0], 'last': v['files'][-1]} for k,v in result['sources'].items()}}))


if __name__ == '__main__':
    main()
