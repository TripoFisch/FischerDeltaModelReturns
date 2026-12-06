"""Independent retained-witness arithmetic; no production model import or writes.

Run: python river-handoff-independent-review.py REPO --receipt NEW_JSON
"""
import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np


def audit(repo):
    root = repo / 'tools/validation/river_handoff_repair'
    folder = root / 'evidence/results'
    result = json.loads((folder / 'results.json').read_text())
    checks, maximum, summaries = 0, 0., []

    def close(actual, expected, atol=1e-9):
        nonlocal checks, maximum
        actual, expected = np.asarray(actual), np.asarray(expected)
        difference = float(np.max(np.abs(actual - expected)))
        maximum = max(maximum, difference)
        checks += actual.size
        assert np.allclose(actual, expected, rtol=1e-12, atol=atol), difference

    def route_boundary(q, length, shape, mids=None):
        n = max(1, round(length / 1000.))
        dx = length / n
        typical = sorted(q.tolist())[len(q) // 2]
        area = shape['area_a'] * typical ** shape['area_b']
        dt = dx * area / (1.5 * typical)
        sample = np.arange(len(q), dtype=float)
        routed = np.column_stack([np.interp(sample - (k+1)*dt/900., sample, q) for k in range(n)])
        if mids is not None:
            close(mids, (np.arange(n)+.5)*dx)
        return routed, dt

    for block in result['blocks']:
        if block['status'] != 'scored':
            continue
        path = folder / block['witness']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == block['witness_sha256']
        with np.load(path, allow_pickle=False) as archive:
            d = {name: archive[name] for name in archive.files}
        close(np.diff(d['times']), 900)
        assert d['times'][0] == block['start_utc_s'] and d['times'][-1] == block['end_utc_s']
        assert len(d['times']) == block['input_samples']
        shape = result['old_shapes']['gridley_historical']
        base, dt = route_boundary(d['fsb'], result['tail_length_m'], shape, d['element_mids'])
        bear, _ = route_boundary(d['bear'], result['bear_length_m'], result['old_shapes']['bear'])
        close(d['bear_mouth'], bear[:, -1])
        close(d['before_q'], base)
        join = next(i for i, x in enumerate(d['element_mids']) if x >= result['join_below_fsb_m'])
        expected = base.copy()
        sample = np.arange(len(base), dtype=float)
        for column in range(join, base.shape[1]):
            expected[:, column] += np.interp(sample-(column-join)*dt/900., sample, bear[:, -1])
        close(d['after_q'], expected)
        area = shape['area_a'] * expected ** shape['area_b']
        close(d['after_area'], area)
        close(d['after_u'], expected/area)
        close(d['before_u'], base/(shape['area_a'] * base ** shape['area_b']))
        start = 192
        assert d['times'][start] == block['scored_start_utc_s']
        assert len(base)-start == block['scored_samples']
        added = expected[start:, -1] - base[start:, -1]
        volume = math.fsum((float(a)+float(b))*450 for a, b in zip(added[:-1], added[1:]))
        metrics = {
            'added_mean_m3s': math.fsum(added)/len(added), 'added_volume_m3': volume,
            'before_mean_m3s': math.fsum(base[start:, -1])/len(added),
            'after_mean_m3s': math.fsum(expected[start:, -1])/len(added),
            'before_mean_velocity_ms': math.fsum(d['before_u'][start:, -1])/len(added),
            'after_mean_velocity_ms': math.fsum(d['after_u'][start:, -1])/len(added),
            'max_upstream_difference_m3s': float(np.max(abs(d['after_q'][:, :join]-d['before_q'][:, :join]))),
            'max_q_minus_au_m3s': float(np.max(abs(d['after_q']-d['after_area']*d['after_u'])))}
        for key, value in metrics.items():
            close(block[key], value, atol=1e-7)
        summaries.append({'witness': block['witness'], 'pairs': int(base.size),
                          'scored_samples': len(added), 'metrics': metrics})
    return {'passed': True, 'scalar_checks': int(checks), 'max_absolute_difference': maximum,
            'scope': 'Independent linear interpolation and routing delay reconstruction of all four retained fields; all means, trapezoid volumes, upstream invariance and Q=A*U. This verifies saved arithmetic, not observed mouth skill or whole-reach continuity.',
            'results_sha256': hashlib.sha256((folder/'results.json').read_bytes()).hexdigest(),
            'review_source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), 'blocks': summaries}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('repo', type=Path)
    p.add_argument('--receipt', type=Path)
    args = p.parse_args()
    result = audit(args.repo)
    if args.receipt:
        with args.receipt.open('x', encoding='utf-8') as stream:
            json.dump(result, stream, indent=2)
            stream.write('\n')
    print(json.dumps(result))
