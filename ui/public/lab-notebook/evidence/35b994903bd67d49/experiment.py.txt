"""Run four fixed experiments at one of the six previously opened origins."""
import hashlib
import json
from pathlib import Path
import pickle
import sqlite3
import sys

import numpy as np
from fdmr_plugins.dsm2 import operated_quality as oq
from fdmr_plugins.river_routing import heat
from fdmr_runner import delta

from column import Coupled
from transfer import locations, measurements, stats

PRIOR = Path(__file__).resolve().parent.parent / 'delta_quality_paths_20261230'


def evaluate(day, root, reference, out):
    expected = json.loads((PRIOR / 'wired.json').read_bytes())[day]
    origin = expected['origin']
    work = root if day == '11-19' else root / day
    raw = (work / 'wired' / oq.INPUT).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected['checks']['operated_quality']['inputs_sha256']
    data = json.loads(raw)
    assert data['issue'] == origin
    # Only a trusted, locally generated hydraulic cache, with a matching receipt.
    with (work / 'network.pickle').open('rb') as stream:
        assert 'Private cache ' + hashlib.file_digest(stream, 'sha256').hexdigest() in (work / 'water.log').read_text()
        stream.seek(0)
        g, water, channels, z = pickle.load(stream)
    cfg = delta.load(Path('regions/sf-bay-delta'))
    clock = oq.clock_of(g, water)
    times = clock[clock % 900 == 0]
    geometry = oq.surface_exchange.sections(channels, z, water)
    spots = locations(g, cfg, 'temperature')
    with reference.open('rb') as stream:
        assert hashlib.file_digest(stream, 'sha256').hexdigest() == '5fe13ba5f3590d169d702021c0195232bdf259c5934d1cb12b9cd2489c0c11da'
    db = sqlite3.connect(reference.resolve().as_uri() + '?mode=ro&immutable=1', uri=True)
    targets = measurements(db, cfg['temp_checks'], 'temperature', origin, times)
    db.close()
    keep = {s: data for s, data in targets.items() if len(data[1]) >= 48}
    assert len(keep) >= 3
    periods = {'all': (0, 14), 'day1': (0, 1), 'days2_7': (1, 7), 'days8_14': (7, 14)}
    record = {'day': day, 'origin': origin, 'runs': {}}
    for method in ('control', 'A', 'B', 'C', 'hold'):
        report = record['runs'][method] = {}
        if method != 'hold':
            src, initial, air = oq.forcing(data, cfg, 'temperature', g, clock)
            assert isinstance(air, oq.surface_exchange.MissingWeather)
            surface = air if method == 'control' else Coupled(air, g, geometry, clock, origin, initial, method)
            layer, budget = oq.carry('temperature', g, water, times, geometry, (src, initial, surface), first=1)
            report['sha256'] = hashlib.sha256(layer.channels.astype('<f4').tobytes()).hexdigest()
            if method == 'control':
                assert report['sha256'] == expected['heat_sha256']
            else:
                residual = budget['unaccounted'] * heat.RHO_CP + budget['bed_change_J'] - budget['exchanged_J']
                scale = (abs(budget['mass_start']) + abs(budget['in'])) * heat.RHO_CP + abs(budget['air_J'])
                budget['combined_relative'] = abs(residual) / scale
                assert budget['combined_relative'] < 1.e-7
            report['budget'] = budget
        for label, (a, b) in periods.items():
            scores = report[label] = {}
            for site, (previous, matched) in keep.items():
                if method == 'hold' and previous is None:
                    continue
                rows = np.array([r for r in matched if a * 86400 < times[r] - origin <= b * 86400], dtype=int)
                if not len(rows):
                    continue
                measured = np.array([matched[r] for r in rows])
                simulated = previous if method == 'hold' else layer.channels[rows, spots[site]['index']]
                scores[site] = stats(measured, simulated)
        print(day, method, sum(v['n'] for v in report['all'].values()),
              np.mean([v['rmse'] for v in report['all'].values()]), flush=True)
        (out / (day + '.json')).write_text(json.dumps(record, indent=2, allow_nan=False) + '\n')


if __name__ == '__main__':
    evaluate(sys.argv[1], *map(Path, sys.argv[2:]))
