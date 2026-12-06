"""Retain exact compact Stage1 states for a labeled post-run comparison."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('raw', type=Path); p.add_argument('manifest', type=Path); p.add_argument('output', type=Path)
    args = p.parse_args(); args.output.mkdir(parents=True, exist_ok=False)
    original = {x['path']: x for x in json.loads(args.manifest.read_text())['files']}
    records = []
    for folder in sorted(args.raw.iterdir()):
        if not (folder/'declaration.json').is_file():
            continue
        record = {'id': folder.name, 'original_files': {}, 'arrays': {}}
        for name in ('declaration.json', 'results.json', 'witness.npz'):
            path = folder/name; item = original[folder.name+'/'+name]
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if digest != item['sha256'] or path.stat().st_size != item['bytes']:
                raise ValueError('Stage1 original hash differs')
            record['original_files'][name] = item
        record['declaration'] = json.loads((folder/'declaration.json').read_text())
        record['results'] = json.loads((folder/'results.json').read_text())
        with np.load(folder/'witness.npz') as data:
            values = {key: data[key] for key in ('time_s', 'eta_m', 'velocity_ms')}
        target = args.output/(folder.name+'.npz')
        np.savez_compressed(target, **values)
        record['compact_file_sha256'] = hashlib.sha256(target.read_bytes()).hexdigest()
        for key, value in values.items():
            record['arrays'][key] = {'shape': list(value.shape), 'dtype': value.dtype.str, 'sha256': hashlib.sha256(value.tobytes()).hexdigest()}
        records.append(record)
    (args.output/'manifest.json').write_text(json.dumps({'scope': 'Exact source arrays, extracted after Stage2 execution for the requested Stage1 comparison; no acceptance change.', 'cases': records}, indent=2)+'\n')


if __name__ == '__main__':
    main()
