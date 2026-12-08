"""Retain the approved captures and exact pair plans before any score inspection."""
import argparse
from pathlib import Path
import shutil
import time

from followup_common import read, sha, write


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--snapshot', type=Path, required=True)
    args = parser.parse_args()
    protocol = read(args.root / 'protocol.json')
    inventory = read(args.snapshot / 'inventory.json')
    captures = {row['capture']: row for row in inventory['captures']}
    if set(captures) != set(protocol['new_captures']) or any(row['status'] != 'complete' for row in captures.values()):
        raise ValueError('required actual capture missing; retain inventory and report unavailable')
    for capture, row in captures.items():
        if row['cutoff'] != protocol['capture_cutoffs'][capture] or not row['cutoff'] <= row['received_at'] <= time.time():
            raise ValueError('unexpected capture cutoff or future receipt')
        if row['identity'] != {'plan_sha256': protocol['installed_plan_sha256'],
                              'code_sha256': protocol['installed_source_sha256'],
                              'methods_sha256': protocol['methods_sha256'], 'qa_version': protocol['qa_version']}:
            raise ValueError('installed verification contract changed')
    for name, item in inventory['files'].items():
        source = args.snapshot / 'retained' / name
        if source.stat().st_size != item['bytes'] or sha(source) != item['sha256']:
            raise ValueError('snapshot bytes changed')
        target = args.root / 'evidence' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as stream:
            stream.write(source.read_bytes())
    for name in ('inventory.json', 'snapshot-receipt.json'):
        shutil.copyfile(args.snapshot / name, args.root / 'evidence' / name)
    reference = read(args.root / 'prerequisites.json')
    anchor_name = 'tools/validation/salinity_verification_arrivals/evidence/inputs/20261206T11/complete.json'
    identities = {protocol['anchor']: reference['selected_members'][anchor_name]['sha256']}
    identities.update({name: row['complete_sha256'] for name, row in captures.items()})
    for old, new in protocol['comparisons']:
        write(args.root / 'plans' / (old + '-' + new + '.json'), {
            'schema': 1, 'scope': protocol['classification'], 'older_capture': old, 'newer_capture': new,
            'older_complete_sha256': identities[old], 'newer_complete_sha256': identities[new],
            'deployment_sha256': sha(args.root / 'evidence/inputs/deployment.json'),
            **{key: protocol[key] for key in ('prediction_sha256', 'baseline_sha256', 'installed_source_sha256', 'installed_source_commit', 'qa_version', 'baseline_versions')},
            'partition_rule': protocol['partition_rule'], 'later_capture_rule': 'This separate followup contains only T12 and T13; earlier published rounds are unchanged.'})
    print('Retained two actual captures and three exact, sequential pair plans; no metrics read.')


if __name__ == '__main__':
    main()
