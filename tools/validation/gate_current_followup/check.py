"""Independent public scalar checks; imports no producer or scoring modules."""
import argparse
import csv
import gzip
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

NAMES = ('native', 'uniform', 'minus30min', 'plus30min', 'east25m', 'west25m', 'north25m', 'south25m')
DEPTHS = ('0-2 m', '2-10 m', '10-30 m', '30-60 m', '60+ m')
CASES = {'primary': (0, 1), 'percent_good_100': (0, 1), 'phase_common': (0, 2, 3), 'position_common': (0, 4, 5, 6, 7)}


class Accumulator:
    def __init__(self):
        self.n = 0
        self.se = self.eu = self.ev = self.speed = 0.
        self.profiles = defaultdict(lambda: [0., 0])
        self.transects = defaultdict(lambda: [0., 0])

    def add(self, error_u, error_v, speed, pid, tid):
        se = error_u * error_u + error_v * error_v
        self.n += 1
        self.se += se
        self.eu += error_u
        self.ev += error_v
        self.speed += speed
        for state in (self.profiles[pid], self.transects[tid]):
            state[0] += se
            state[1] += 1

    def result(self):
        return {'vector_rmse_m_s': math.sqrt(self.se / self.n), 'east_bias_m_s': self.eu / self.n,
                'north_bias_m_s': self.ev / self.n, 'speed_bias_m_s': self.speed / self.n,
                'equal_profile_rmse_m_s': math.sqrt(math.fsum(s / n for s, n in self.profiles.values()) / len(self.profiles)),
                'equal_transect_rmse_m_s': math.sqrt(math.fsum(s / n for s, n in self.transects.values()) / len(self.transects))}


def integrate(witness, interval):
    """Recompute barycentric/node interfaces and scalar depth overlaps from evidence."""
    x, y = witness['point']
    result = []
    for bracket in ('low', 'high'):
        p = witness[bracket]
        if p is None:
            return None
        (ax, ay), (bx, by), (cx, cy) = p['triangle']
        determinant = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        wa = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / determinant
        wb = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / determinant
        weights = (wa, wb, 1 - wa - wb)
        assert min(weights) >= -1e-10 and max(weights) <= 1 + 1e-10
        edges = [-math.fsum((p['h'][j] + p['zeta'][j]) * sigma[j] * weights[j] for j in range(3)) for sigma in p['sigma']]
        lo, hi = interval
        amounts = [max(0., min(edges[k + 1], hi) - max(edges[k], lo)) for k in range(len(edges) - 1)]
        if abs(math.fsum(amounts) - (hi - lo)) > 1e-7:
            return None
        result.append([math.fsum(amounts[k] * p['velocity'][k][component] for k in range(len(amounts))) / (hi - lo) for component in range(2)])
    fraction = (witness['timestamp'] - witness['low']['timestamp']) / (witness['high']['timestamp'] - witness['low']['timestamp'])
    assert 0 <= fraction <= 1 and abs(fraction - witness['fraction']) < 1e-14
    return [(1 - fraction) * result[0][j] + fraction * result[1][j] for j in range(2)]


def run(root, report_path=None):
    if report_path is not None and report_path.exists():
        raise FileExistsError('Refusing to overwrite an existing verification receipt')
    out = root / 'evidence'
    expected = json.loads((out / 'results.json').read_text())
    inventory = json.loads((out / 'inventory.json').read_text())
    accumulators = defaultdict(Accumulator)
    checks = 0
    max_error = 0.
    def close(a, b):
        nonlocal checks, max_error
        difference = abs(float(a) - float(b))
        max_error = max(max_error, difference)
        checks += 1
        assert difference < 2e-10, (a, b, difference)
    with gzip.open(out / 'operator-witnesses.json.gz', 'rt') as stream:
        witnesses = {p['profile']: p for p in json.load(stream)}
    witness_checks = 0
    for transect in inventory['transects']:
        tid = transect['transect']
        with np.load(out / transect['pair_file'], allow_pickle=False) as z:
            arrays = {k: z[k] for k in z.files}
        for pid, depth, obs, pred, pg, interval in zip(arrays['profile'], arrays['depth'], arrays['obs'], arrays['predictions'], arrays['percent_good'], arrays['interval']):
            pid = int(pid)
            ou, ov = map(float, obs)
            speed_obs = math.hypot(ou, ov)
            depth_label = next((label for bound, label in zip((2, 10, 30, 60, math.inf), DEPTHS) if depth < bound))
            valid = [math.isfinite(float(u)) and math.isfinite(float(v)) for u, v in pred]
            for case, branches in CASES.items():
                if not all(valid[b] for b in branches) or (case == 'percent_good_100' and pg != 100):
                    continue
                # Independently verify every case's campaign/depth, third, and individual-transect totals.
                groups = [('campaign', 'all_depths'), ('campaign', depth_label),
                          (f'third_{1 if tid < 11 else 2 if tid < 22 else 3}', 'all_depths'), (f'transect_{tid:02d}', 'all_depths')]
                values = [('zero', -ou, -ov, -speed_obs)]
                values += [(NAMES[b], float(pred[b, 0]) - ou, float(pred[b, 1]) - ov, math.hypot(*map(float, pred[b])) - speed_obs) for b in branches]
                for event, group in groups:
                    for method, eu, ev, speed in values:
                        accumulators[case, event, group, method].add(eu, ev, speed, pid, tid)
            if pid in witnesses:
                for method, witness in witnesses[pid]['branches'].items():
                    value = integrate(witness, interval)
                    branch = NAMES.index(method)
                    assert (value is not None) == valid[branch]
                    if value is not None:
                        close(value[0], pred[branch, 0])
                        close(value[1], pred[branch, 1])
                        witness_checks += 2
        print(f'Checked scalar pairs in transect {tid:02d}', flush=True)
    for (case, event, group, method), accum in accumulators.items():
        panel = expected['panels'][case][event]
        panel = panel['all_depths'] if group == 'all_depths' else panel['depths'][group]
        assert accum.n == panel['pairs'] and len(accum.profiles) == panel['profiles'] and len(accum.transects) == panel['transects']
        for key, value in accum.result().items():
            close(value, panel['methods'][method][key])
    with gzip.open(out / 'profile-decomposition.csv.gz', 'rt') as stream:
        decompositions = list(csv.DictReader(stream))
    for row in decompositions:
        for method in ('native', 'uniform'):
            close(float(row[method + '_mse']), float(row[method + '_bulk_mse']) + float(row[method + '_shape_mse']))
    old = json.loads((out / 'snapshot-overlap.json').read_text())
    prior = root / 'prior-snapshot-pairs.csv'
    if prior.exists():
        with prior.open() as stream:
            prior_rows = {(int(r['ensemble']), float(r['depth_m'])): r for r in csv.DictReader(stream)}
        assert len(old) == len(prior_rows)
        for row in old:
            reference = prior_rows[row['ensemble'], row['depth_m']]
            for name, cols in (('obs', ('obs_u', 'obs_v')), ('snapshot', ('model_u', 'model_v'))):
                for j, col in enumerate(cols):
                    close(row[name][j], reference[col])
    report = {'passed': True, 'scalar_checks': checks, 'maximum_absolute_difference': max_error,
              'witness_component_checks': witness_checks, 'independent_metric_groups': len(accumulators),
              'metric_scope': 'Every method: campaign full/depth panels, three chronological thirds, and all 32 transect totals in all four common-support cases.',
              'operator_scope': 'All measured cells in deterministic witness profiles; independently recomputed containment, node-dependent physical depth overlap and actual temporal brackets.',
              'witness_profiles': len(witnesses),
              'decomposition_identity_profiles': len(decompositions), 'previous_snapshot_exact_pairs': len(old) if prior.exists() else None}
    if report_path is not None:
        with report_path.open('x') as stream:
            stream.write(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--report', type=Path, help='Optional new receipt path; existing files are refused. Default is read-only.')
    args = parser.parse_args()
    run(args.root, args.report)
