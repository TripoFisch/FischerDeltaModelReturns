"""Build compact public evidence without altering original experiment products."""
import csv
import hashlib
import json
import shutil
import sys
import tarfile
from pathlib import Path


def run(root):
    out = root / 'evidence'
    public = root / 'public'
    public.mkdir(exist_ok=True)
    result = json.loads((out / 'results.json').read_text())
    rows = []
    for case, events in result['panels'].items():
        for event, panels in events.items():
            for depth, panel in [('all_depths', panels['all_depths']), *panels['depths'].items()]:
                if not panel['pairs']:
                    continue
                for method, metrics in panel['methods'].items():
                    row = {'case': case, 'event': event, 'depth': depth, 'method': method,
                           'pairs': panel['pairs'], 'profiles': panel['profiles'], 'transects': panel['transects'], **metrics}
                    for reference in ('zero', 'native', 'uniform'):
                        for metric in ('vector_rmse_m_s', 'equal_profile_rmse_m_s', 'equal_transect_rmse_m_s'):
                            key = f'{metric}_minus_{reference}'
                            row[key] = metrics[metric] - panel['methods'][reference][metric] if reference in panel['methods'] else ''
                    rows.append(row)
    with (public / 'all-panel-metrics.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for p in out.iterdir():
        if p.is_file() and p.suffix != '.npz':
            shutil.copyfile(p, public / p.name)
    blocks = sorted(out.glob('pairs-*.npz'))
    assert len(blocks) == 32
    pair_manifest = []
    for start in range(0, 32, 4):
        name = f'paired-cells-{start:02d}-{start + 3:02d}.tar.gz'
        with tarfile.open(public / name, 'w:gz') as archive:
            for p in blocks[start:start + 4]:
                archive.add(p, arcname=p.name, recursive=False)
                pair_manifest.append({'archive': name, 'member': p.name, 'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()})
    (public / 'pair-block-manifest.json').write_text(json.dumps(pair_manifest, indent=2) + '\n')
    old = root / 'failed-extract-v1' / 'source'
    failure = {'stage': 'first extraction evidence serialization',
               'error': 'Snapshot overlap contained five cells that are unsupported at a new hourly depth bracket; strict JSON rejected NaN.',
               'repair': 'Preserve all 9858 old pairs; encode unsupported new predictions as null and report the 9853-cell common comparison separately. No operator, source, cohort or metric selection changed.',
               'retained_private_run': str(root / 'failed-extract-v1'),
               'failed_source_hashes': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in old.glob('*.py')}}
    (public / 'retained-failure.json').write_text(json.dumps(failure, indent=2) + '\n')
    for p in public.iterdir():
        if p.is_file() and p.stat().st_size >= 8_000_000:
            raise ValueError(f'Public artifact exceeds limit: {p.name}')
    print(json.dumps({'public_files': len(list(public.iterdir())), 'public_bytes': sum(p.stat().st_size for p in public.iterdir()),
                      'largest_bytes': max(p.stat().st_size for p in public.iterdir()), 'all_panel_rows': len(rows)}, indent=2))


if __name__ == '__main__':
    run(Path(sys.argv[1]))
