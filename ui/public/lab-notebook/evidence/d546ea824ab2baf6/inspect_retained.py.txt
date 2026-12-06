"""Read-only inventory of explicitly retained research inputs; no network calls.

Requires NumPy/SciPy. Writes only an explicitly NEW output JSON, if requested.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import time
import zipfile

import numpy as np
from scipy.io import netcdf_file


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def clean(value):
    if isinstance(value, bytes):
        return value.decode('utf-8', errors='replace')
    if isinstance(value, np.ndarray):
        return clean(value.tolist())
    if isinstance(value, np.generic):
        return clean(value.item())
    if isinstance(value, dict):
        return {k: clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(v) for v in value]
    if isinstance(value, float) and not np.isfinite(value):
        return str(value)
    return value


def safe_member(root, name):
    path = root / name
    if path.is_symlink() or not path.is_file() or path.resolve().parent != root.resolve():
        raise ValueError('not a regular direct child: ' + name)
    return path


def inspect_native(receipts, root):
    declared = json.loads(receipts.read_text())
    rows = []
    metadata = None
    for receipt in declared['fields']:
        if not receipt['available']:
            rows.append({'file': receipt['file'], 'status': 'not_retained'})
            continue
        path = safe_member(root, receipt['file'])
        digest = sha(path)
        if digest != receipt['sha256'] or path.stat().st_size != receipt['bytes']:
            raise ValueError('native receipt mismatch: ' + path.name)
        with netcdf_file(path, mmap=False) as nc:
            timestamp = datetime(2013, 1, 1, tzinfo=timezone.utc) + timedelta(
                days=int(nc.variables['Itime'].data[0]), milliseconds=int(nc.variables['Itime2'].data[0]))
            assert timestamp.isoformat() == receipt['valid_time_utc']
            attrs = {name: {'shape': list(var.data.shape), 'dtype': str(var.data.dtype),
                           'attributes': clean(var._attributes)} for name, var in nc.variables.items()}
            values = {}
            for name in ('h', 'zeta', 'siglev', 'temp', 'salinity', 'u', 'v', 'ww', 'uwind_speed', 'vwind_speed'):
                if name not in nc.variables:
                    continue
                array = np.asarray(nc.variables[name].data)
                valid = np.isfinite(array)
                values[name] = {'finite': int(valid.sum()), 'total': int(array.size),
                                'minimum': float(array[valid].min()) if valid.any() else None,
                                'maximum': float(array[valid].max()) if valid.any() else None}
            if metadata is None:
                metadata = {'source_file': path.name, 'global_attributes': clean(nc._attributes), 'variables': attrs}
            rows.append({'file': path.name, 'bytes': path.stat().st_size, 'sha256': digest,
                         'url': receipt['url'], 'valid_time_utc': timestamp.isoformat(),
                         'variables': sorted(attrs), 'finite_value_inventory': values})
    return {'receipt_sha256': sha(receipts), 'root': str(root), 'fields': rows, 'first_field_metadata': metadata,
            'interpretation': 'Finite counts do not establish physical QA, measured bathymetry datum ties, or causal issued availability. All originals are historical retained model fields.'}


def inspect_modern(root):
    paths = ('results/fields-h2/series.npz', 'results/fields-h2/branches/control/geometry/bay.json',
             'results/fields-h2/branches/control/geometry/coast.json')
    output = []
    for name in paths:
        path = root / name
        row = {'path': str(path), 'available': path.is_file() and not path.is_symlink()}
        if row['available']:
            row.update(bytes=path.stat().st_size, sha256=sha(path))
            if path.suffix == '.npz':
                members = {}
                with zipfile.ZipFile(path) as archive:
                    for member in archive.namelist():
                        with archive.open(member) as stream:
                            version = np.lib.format.read_magic(stream)
                            if version == (1, 0):
                                shape, order, dtype = np.lib.format.read_array_header_1_0(stream)
                            elif version == (2, 0):
                                shape, order, dtype = np.lib.format.read_array_header_2_0(stream)
                            else:
                                raise ValueError('unsupported retained NPY format: ' + str(version))
                        members[member] = {'shape': list(shape), 'dtype': str(dtype), 'fortran_order': order}
                row['members'] = members
                with np.load(path, allow_pickle=False) as archive:
                    for key in ('times', 't', 'time'):
                        if key in archive.files:
                            value = archive[key]
                            row['clock'] = {'member': key, 'count': int(value.size), 'first': float(value.min()), 'last': float(value.max())}
            else:
                geometry = json.loads(path.read_text())
                row['keys'] = sorted(geometry)
                row['array_lengths'] = {key: len(value) for key, value in geometry.items() if isinstance(value, list)}
        output.append(row)
    return {'root': str(root), 'files': output,
            'interpretation': 'Separate November/December 2026 development archive. Not historical February 2017 forcing.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--receipts', type=Path, required=True)
    parser.add_argument('--native-root', type=Path, required=True)
    parser.add_argument('--modern-root', type=Path, required=True)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    start = time.time()
    output = {'started_utc_s': start, 'source_sha256': sha(Path(__file__)),
              'native': inspect_native(args.receipts, args.native_root), 'modern': inspect_modern(args.modern_root)}
    output['finished_utc_s'] = time.time()
    if args.out:
        with args.out.open('x', encoding='utf-8') as stream:
            json.dump(output, stream, indent=2, allow_nan=False)
            stream.write('\n')
    print(json.dumps({'native_fields': len(output['native']['fields']), 'elapsed_seconds': output['finished_utc_s']-start,
                      'modern_files': [{k: r[k] for k in ('path','available')} for r in output['modern']['files']]}))
