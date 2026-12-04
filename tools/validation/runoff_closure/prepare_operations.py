"""Freeze identifiable gauge constraints without inventing unavailable operations."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from pathlib import Path

from run import old


def prepare(data_path, output):
    if output.exists():
        raise ValueError('new operations artifact required')
    raw = data_path.read_bytes()
    if data_path.suffix == '.gz':
        raw = gzip.decompress(raw)
    data = json.loads(raw)
    gauge, flags = old.scoring.hourly_gauge(data['gauge_rows_cfs'])
    source_sha = hashlib.sha256(raw).hexdigest()
    periods = []
    for window in data['windows']:
        start, end = window['start'], window['end']
        expected = list(range(start, end, 3600))
        supported = [t for t in expected if t in gauge]
        volume = sum(gauge[t] * 3600 for t in supported)
        complete = len(supported) == len(expected)
        record = {'start': start, 'end': end, 'unit': 'm3',
            'status': 'derived_complete' if complete else 'partial_observation',
            'complete': complete, 'value': volume if complete else None,
            'source': {'prepared_data_sha256': source_sha, 'gauge': 'USGS-11329500',
                'method': 'Four exact unflagged15-minute values per hour; hourly mean times3600 seconds.'}}
        periods.append({'name': window['name'], 'start': start, 'end': end,
            'transfers': {'gauge_outflow': record}, 'storage': {},
            'gauge_covered_constraint': {'covered_hours': len(supported), 'total_hours': len(expected),
                'covered_hour_starts': supported, 'covered_volume_m3': volume,
                'meaning': 'Covered support only; this is not filled into a whole-period outlet volume when any hour is missing.'}})
    result = {'schema': 1, 'status': 'No event-complete reservoir/import/diversion/return series retrieved; public source search is not exhaustive proof of absence.',
        'source_data_sha256': source_sha, 'gauge_excluded_qualifiers': flags, 'periods': periods,
        'missing_terms': 'All operations, lateral inflow, exchange and storage endpoints remain unknown. No irrigation-season policy or historical monthly mean supplies zero or a substituted event boundary.',
        'static_topology': 'JVID2025 IS/MND PDF pages16/102: Resort fish-farm branches from36inch main; Caviar farm has separate lake supply; total weir includes generators and cone. Meter scope must be established before entering total-main or net-delivery volumes.',
        'operator_records_needed': ['Timestamped lake storage/elevation and applicable storage-area curves',
            'Pardee diversion split among lake, domestic and any other branches',
            'Jackson Creek upstream inflow and wastewater reaching lake',
            'Weir OR complete generator/cone measurements, spill, separate Caviar supply/return',
            '36inch meter location and total, Resort branch supply/return, net irrigation delivery',
            'Creek irrigation withdrawal/return and channel exchange/storage',
            'Lake evaporation, seepage and direct precipitation on time-varying surface area']}
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', newline='\n')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    prepare(args.data, args.output)
