"""Execute bounded independent arrival audits; no network or physical model calls."""
import argparse
from datetime import datetime, timezone
import gzip
import json
from pathlib import Path

import numpy as np

from followup_common import NAMES, read, sha, sources, verify_freeze, write
import partition_audit
import partition_panels


def compressed(path, value):
    with Path(path).open('xb') as stream, gzip.GzipFile(fileobj=stream, mode='wb', filename='', mtime=0) as zipped:
        zipped.write((json.dumps(value, indent=2, allow_nan=False) + '\n').encode())


def execute(root, out):
    root, out = Path(root).resolve(), Path(out)
    frozen = verify_freeze(root)
    modules = sources(root)
    protocol = read(root / 'protocol.json')
    reference = root.parent / 'salinity_prospective_contest/evidence'
    with np.load(reference / 'prospective-results-s5/retrospective.npz', allow_pickle=False) as archive:
        data = {name: archive[name] for name in (*NAMES, 'times', 'station_sites')}
    with np.load(reference / 'baseline-primary-s6/baselines.npz', allow_pickle=False) as archive:
        extra = {name: archive[name] for name in NAMES[3:]}
    times, sites = data['times'], data['station_sites'].tolist()
    if sites != protocol['stations'] or int(times[-1]) != protocol['forecast_end']:
        raise ValueError('frozen station or forecast axis changed')
    out.mkdir(parents=True, exist_ok=False)
    result = {'started_at_utc': datetime.now(timezone.utc).isoformat(), 'freeze_sha256': sha(root / 'freeze.json'),
              'classification': protocol['classification'], 'captures': {}, 'comparisons': {}, 'missing': {}}
    captures = {}
    for name in [protocol['anchor'], *protocol['new_captures']]:
        path = root / 'evidence/inputs' / name
        complete = read(path / 'complete.json')
        if complete['summary']['cutoff'] != protocol['capture_cutoffs'][name]:
            raise ValueError('capture cutoff differs from frozen plan')
        captures[name] = modules['compare'].load_capture(path, sha(path / 'complete.json'), times, sites)
        result['captures'][name] = modules['full_audit_v2'].audit(path, reference)
        missing = partition_panels.missing(captures[name], times, sites)
        result['missing'][name] = partition_audit.audit_missing(missing, captures[name], times, sites)
        write(out / (name + '-missing-windows.json'), missing)
    for old, new in protocol['comparisons']:
        name = old + '-' + new
        plan = root / 'plans' / (name + '.json')
        destination = out / name
        modules['compare'].execute(root, reference, destination, plan)
        checked = modules['audit_v2'].audit(root, reference, plan, destination / 'comparison.json')
        expanded = partition_panels.build(captures[old], captures[new], data, extra, modules['compare'], modules['methods'])
        expanded_audit = partition_audit.audit(expanded, captures[old], captures[new], data, extra, modules['full_audit_v2'].verify_harms)
        compressed(destination / 'all-partition-lead-partition_panels.json.gz', expanded)
        write(destination / 'partition-independent-audit.json', expanded_audit)
        result['comparisons'][name] = {'existing_comparison_audit': checked, 'all_partition_lead_audit': expanded_audit}
    verify_freeze(root)
    result['scalar_checks'] = sum(row['scalar_checks'] for group in ('captures', 'missing') for row in result[group].values())
    result['scalar_checks'] += sum(item['scalar_checks'] for row in result['comparisons'].values() for item in row.values())
    result['passed'] = True
    result['finished_at_utc'] = datetime.now(timezone.utc).isoformat()
    result['frozen_members'] = len(frozen['members'])
    write(out / 'execution.json', result)
    write(out / 'results-manifest.json', {'members': {p.relative_to(out).as_posix(): sha(p) for p in sorted(out.rglob('*')) if p.is_file()}})
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    result = execute(args.root, args.out)
    print(json.dumps({'passed': result['passed'], 'scalar_checks': result['scalar_checks'],
                      'capture_names': list(result['captures']), 'comparison_names': list(result['comparisons'])}))
