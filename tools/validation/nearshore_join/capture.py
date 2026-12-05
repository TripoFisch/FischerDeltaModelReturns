"""Capture original-cycle missing source caches without modifying the runner."""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile


def stream():
    root = Path('/srv/fdmr-data')
    bay = root / 'bay/sf-bay-delta'
    coast = root / 'coast/sf-bay-delta'
    names = {}
    for f in sorted((bay / 'hours').glob('*.npz')):
        if '20261121T0000Z' <= f.stem <= '20261204T2100Z':
            names['bay/hours/' + f.name] = f
    for label, folder in [('bay/forecast', bay / 'forecast/20261204T2100Z'),
                          ('coast/forecast', coast / 'forecast/20261204T0300Z')]:
        for f in sorted(folder.glob('*.npz')):
            names[label + '/' + f.name] = f
    if sum(f.stat().st_size for f in names.values()) > 1_500_000_000:
        raise ValueError('Capture exceeds declared1.5GB uncompressed limit')
    manifest = {'captured_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
                'scope': 'Exact original model cycles and full Bay historical node fields; no production writes.', 'files': {}}
    with tarfile.open(fileobj=sys.stdout.buffer, mode='w|gz') as archive:
        for name, path in sorted(names.items()):
            before = path.stat()
            data = path.read_bytes()
            after = path.stat()
            if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
                raise ValueError(f'Source changed during capture: {path}')
            manifest['files'][name] = {'source': str(path), 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
            info = tarfile.TarInfo(name)
            info.size, info.mode = len(data), 0o644
            archive.addfile(info, io.BytesIO(data))
        data = (json.dumps(manifest, indent=2) + '\n').encode()
        info = tarfile.TarInfo('additional-source-manifest.json')
        info.size, info.mode = len(data), 0o644
        archive.addfile(info, io.BytesIO(data))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--stream', action='store_true')
    p.add_argument('--capture', type=Path)
    a = p.parse_args()
    if a.stream:
        stream()
        return
    if a.capture is None:
        p.error('Choose --stream or --capture')
    a.capture.parent.mkdir(parents=True, exist_ok=True)
    with a.capture.open('xb') as out:
        run = subprocess.run(['ssh', 'webserver', 'pct', 'exec', '705', '--', 'python3', '-', '--stream'],
                             input=Path(__file__).read_bytes(), stdout=out, stderr=subprocess.PIPE, timeout=300)
    if run.returncode:
        raise RuntimeError(run.stderr.decode(errors='replace'))
    print(json.dumps({'archive': str(a.capture), 'bytes': a.capture.stat().st_size,
                      'sha256': hashlib.sha256(a.capture.read_bytes()).hexdigest()}))


if __name__ == '__main__':
    main()
