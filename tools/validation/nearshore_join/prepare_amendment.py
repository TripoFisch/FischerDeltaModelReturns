"""Freeze only the symmetric-donor reruns, proving other branches unchanged."""
import argparse
import copy
import datetime as dt
import hashlib
import json
from pathlib import Path


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('old_receipt', type=Path)
    p.add_argument('old_branches', type=Path)
    p.add_argument('new_branches', type=Path)
    p.add_argument('amendment', type=Path)
    p.add_argument('out', type=Path)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    checked = []
    for branch in ['archived', 'repaired']:
        for f in sorted((a.old_branches/branch).rglob('*')):
            if f.is_file():
                rel = f.relative_to(a.old_branches)
                if sha(f) != sha(a.new_branches/rel):
                    raise ValueError(f'Unaffected branch changed: {rel}')
                checked.append(str(rel))
    old = json.loads(a.old_receipt.read_text())
    new = {k: v for k, v in old.items() if k != 'cases'}
    new.update(prepared_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
               amendment_sha256=sha(a.amendment), original_receipt_sha256=sha(a.old_receipt),
               unchanged_file_count=len(checked), cases=[])
    for case in old['cases']:
        if case['branch'] != 'reconstructed':
            continue
        spec = json.loads(Path(case['file']).read_text())
        for mesh in spec['meshes']:
            mesh['days'] = [str(a.new_branches/Path(f).relative_to(a.old_branches)) for f in mesh['days']]
        dest = a.out/(case['name']+'.json')
        dest.write_text(json.dumps(spec, separators=(',', ':'), allow_nan=False)+'\n')
        record = copy.deepcopy(case)
        record.update(file=str(dest), sha256=sha(dest))
        new['cases'].append(record)
    if len(new['cases']) != 64:
        raise ValueError('Unexpected amended case count')
    (a.out/'receipt.json').write_text(json.dumps(new, indent=2)+'\n')
    print(json.dumps({'cases': 64, 'unchanged_files': len(checked), 'receipt_sha256': sha(a.out/'receipt.json')}))


if __name__ == '__main__':
    main()
