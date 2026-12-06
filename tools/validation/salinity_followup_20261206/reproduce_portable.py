"""Reconstruct exact prerequisites and independently audit saved results offline."""
import argparse
import gzip
import json
from pathlib import Path
import shutil

import numpy as np

from followup_common import NAMES, PREFIX, read, sha, sources, verify_freeze, write
from followup_dependencies import extract_prior
import partition_audit


def stable(value):
    if isinstance(value, dict):
        return {key: stable(item) for key, item in value.items() if key not in ('elapsed_seconds', 'started_at_utc', 'finished_at_utc')}
    if isinstance(value, list):
        return [stable(item) for item in value]
    return value


def audit_saved(root, results):
    frozen = verify_freeze(root)
    modules = sources(root)
    protocol = read(root / 'protocol.json')
    reference = root.parent / 'salinity_prospective_contest/evidence'
    for name, digest in read(results / 'results-manifest.json')['members'].items():
        if sha(results / name) != digest:
            raise ValueError('saved result changed: ' + name)
    saved = read(results / 'execution.json')
    if saved['freeze_sha256'] != sha(root / 'freeze.json') or not saved['passed']:
        raise ValueError('saved execution identity differs')
    with np.load(reference / 'prospective-results-s5/retrospective.npz', allow_pickle=False) as archive:
        data = {name: archive[name] for name in (*NAMES, 'times', 'station_sites')}
    with np.load(reference / 'baseline-primary-s6/baselines.npz', allow_pickle=False) as archive:
        extra = {name: archive[name] for name in NAMES[3:]}
    times, sites = data['times'], data['station_sites'].tolist()
    captures, checked = {}, 0
    for name in [protocol['anchor'], *protocol['new_captures']]:
        folder = root / 'evidence/inputs' / name
        captures[name] = modules['compare'].load_capture(folder, sha(folder / 'complete.json'), times, sites)
        current = modules['full_audit_v2'].audit(folder, reference)
        if stable(current) != stable(saved['captures'][name]):
            raise ValueError('full independent audit differs: ' + name)
        checked += current['scalar_checks']
        missing = partition_audit.audit_missing(read(results / (name + '-missing-windows.json')), captures[name], times, sites)
        if missing != saved['missing'][name]:
            raise ValueError('missing-window audit differs')
        checked += missing['scalar_checks']
    for old, new in protocol['comparisons']:
        name = old + '-' + new
        folder, plan = results / name, root / 'plans' / (name + '.json')
        if read(folder / 'comparison.json')['plan_sha256'] != sha(plan):
            raise ValueError('comparison plan identity differs')
        current = modules['audit_v2'].audit(root, reference, plan, folder / 'comparison.json')
        if current != saved['comparisons'][name]['existing_comparison_audit']:
            raise ValueError('comparison independent audit differs: ' + name)
        checked += current['scalar_checks']
        with gzip.open(folder / 'all-partition-lead-partition_panels.json.gz', 'rt', encoding='utf-8') as stream:
            expanded = json.load(stream)
        current = partition_audit.audit(expanded, captures[old], captures[new], data, extra, modules['full_audit_v2'].verify_harms)
        if current != saved['comparisons'][name]['all_partition_lead_audit']:
            raise ValueError('partition/lead audit differs: ' + name)
        checked += current['scalar_checks']
    if checked != saved['scalar_checks']:
        raise ValueError('aggregate check count differs')
    verify_freeze(root)
    return {'passed': True, 'scalar_checks': checked, 'capture_audits': len(captures),
            'new_captures': protocol['new_captures'], 'comparison_audits': len(protocol['comparisons']),
            'frozen_members': len(frozen['members']), 'prediction_sha256': protocol['prediction_sha256']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--prior-archive', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve()
    for name, digest in read(root / 'portable-reader-manifest.json')['members'].items():
        if sha(root / name) != digest:
            raise ValueError('portable reader/source changed: ' + name)
    prior = args.prior_archive or root.parents[2] / read(root / 'prerequisites.json')['repository_path']
    args.out.mkdir(parents=True, exist_ok=False)
    workspace = args.out / 'reconstructed'
    target = workspace / PREFIX
    frozen = read(root / 'freeze.json')
    for name in [*frozen['members'], 'freeze.json']:
        destination = target / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / name, destination)
    extract_prior(prior, root / 'prerequisites.json', workspace)
    result = audit_saved(target, root / 'evidence/results')
    result.update(prior_archive_sha256=sha(prior), source_sha256=sha(Path(__file__)))
    write(args.out / 'reproduction-receipt.json', result)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
