"""Deterministic compact packaging; never edits scientific capture receipts."""
import gzip
import hashlib
import io
import json
from pathlib import Path
import tarfile


def package(root):
    paths = sorted(p for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts
                   and '.pytest_cache' not in p.parts and p.name not in ('evidence.tar.gz', 'evidence-manifest.json', '.capture.lock'))
    hashes = {}
    archive = io.BytesIO()
    with gzip.GzipFile(fileobj=archive, mode='wb', mtime=0, filename='') as zipped:
        with tarfile.open(fileobj=zipped, mode='w') as tar:
            for path in paths:
                body = path.read_bytes()
                if len(body) >= 8_000_000:
                    raise ValueError('oversized artifact: ' + str(path))
                name = path.relative_to(root).as_posix()
                hashes[name] = {'sha256': hashlib.sha256(body).hexdigest(), 'bytes': len(body)}
                info = tarfile.TarInfo(name)
                info.size = len(body)
                info.mode = 0o644
                tar.addfile(info, io.BytesIO(body))
    payload = archive.getvalue()
    if len(payload) >= 8_000_000:
        raise ValueError('archive exceeds public size bound')
    (root / 'evidence.tar.gz').write_bytes(payload)
    hashes['evidence.tar.gz'] = {'sha256': hashlib.sha256(payload).hexdigest(), 'bytes': len(payload)}
    result = {'files': hashes, 'max_file_bytes': max(v['bytes'] for v in hashes.values()), 'files_n': len(hashes)}
    (root / 'evidence-manifest.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'files': len(hashes), 'archive_bytes': len(payload), 'max_file_bytes': result['max_file_bytes']}))


if __name__ == '__main__':
    package(Path(__file__).parent)
