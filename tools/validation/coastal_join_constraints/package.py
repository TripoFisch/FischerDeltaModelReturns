"""Compact public P2 rejection evidence; complete large-system hashes stay explicit."""
import argparse
import hashlib
import io
import json
import tarfile
from pathlib import Path


def digest(value):
    return hashlib.sha256(value).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root', type=Path)
    p.add_argument('local_method', type=Path)
    p.add_argument('output', type=Path)
    a = p.parse_args()
    a.output.mkdir(exist_ok=False)
    groups = [{}, {}]
    all_retained = {}
    for f in sorted(a.root.rglob('*')):
        if not f.is_file() or f.is_relative_to(a.output) or any(part in ('deps', 'wheels', '__pycache__', '.pytest_cache') for part in f.relative_to(a.root).parts):
            continue
        relative = f.relative_to(a.root).as_posix()
        data = f.read_bytes()
        all_retained[relative] = {'bytes': len(data), 'sha256': digest(data)}
        # Exact source archives and top-level receipts; individual source trees
        # are redundant with retained archives except the independent local proof.
        if relative.startswith('source-') and '/' in relative:
            continue
        selected = ('/' not in relative or f.suffix == '.json'
            or relative.startswith(('development1/', 'development-audit1/', 'raw-development1/', 'raw-development2/', 'raw-development-audit2/', 'diagnosis1/', 'raw-diagnosis1/'))
            or '/tasks/hour-268/' in relative)
        if selected and f.suffix in ('.json', '.log', '.py', '.gz', '.npz'):
            groups[int('raw' in relative)][f'records/{relative}'] = data
    groups[0]['source/local_bound.py.txt'] = a.local_method.read_bytes()
    groups[0]['source/reproduce.py'] = Path(__file__).with_name('reproduce.py').read_bytes()
    groups[0]['source/package.py.txt'] = Path(__file__).read_bytes()
    inventory = json.dumps({'root': str(a.root), 'files': all_retained,
        'scope': 'All retained study files excluding dependency installation and duplicate caches. Large unselected systems remain on compute; public payload selection is explicit.'}, indent=2).encode()+b'\n'
    groups[0]['records/compute-retained-manifest.json'] = inventory
    statuses = {}
    for name in ('full1', 'raw-full1'):
        rows = []
        for folder in sorted((a.root/name/'tasks').glob('hour-*')):
            if (folder/'result.json').exists():
                r = json.loads((folder/'result.json').read_text())
                rows.append({'hour': r['index'], 'status': r['status'], 'success': r['success'],
                    'iterations': r['iterations'], 'resources': r['resources']})
            else:
                assert folder.name == 'hour-268' and name == 'full1'
                r = json.loads((a.root/'hour268-replay.json').read_text())
                rows.append({'hour':268, 'status':'PrimalInfeasible', 'success':False,
                    'recovered_from_bit_exact_solver_replay':True, 'replay':r})
        assert len(rows)==337 and sorted(r['hour'] for r in rows)==list(range(337))
        counts = {s: sum(r['status']==s for r in rows) for s in sorted({r['status'] for r in rows})}
        statuses[name] = {'count':337,'statuses':counts,'rows':rows}
    groups[0]['records/full-status-tables.json'] = json.dumps(statuses,indent=2).encode()+b'\n'
    files, archives = {}, {}
    for number, group in enumerate(groups, 1):
        name = f'p2-rejection-evidence-{number:02d}.tar.gz'
        target = a.output/name
        with tarfile.open(target,'w:gz') as tar:
            for filename,data in sorted(group.items()):
                info=tarfile.TarInfo(filename);info.size=len(data);info.mtime=0
                tar.addfile(info,io.BytesIO(data))
                files[filename]={'bytes':len(data),'sha256':digest(data),'archive':name}
        if target.stat().st_size >= 8_000_000:
            raise ValueError(f'Public archive too large: {target}')
        archives[name]={'bytes':target.stat().st_size,'sha256':digest(target.read_bytes())}
    manifest={'schema':1,'archives':archives,'files':files,
        'scope':'Compact decisive reproduction, not a standalone rerun of all original source fields. Complete337hour statuses, both hour268 systems/local inputs, exact executed sources and operation failures retained.'}
    (a.output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps({'archives':archives,'payload_files':len(files),'status_counts':{k:v['statuses'] for k,v in statuses.items()}}))


if __name__ == '__main__':
    main()
