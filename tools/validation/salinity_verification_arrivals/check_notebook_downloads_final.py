"""Reconstruct using only exact generated notebook manifest-linked downloads."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--notebook', type=Path, required=True)
    parser.add_argument('--hour', choices=['09', '10', '11'], required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    root = args.notebook.resolve()
    raw = (root / 'manifest.json').read_bytes()
    manifest = json.loads(raw)
    entry = next(e for e in manifest['entries'] if e['id'] == 'salinity-arrivals-20261206')
    downloads = {}
    for item in entry['evidence']:
        path = (root / item['url']).resolve()
        assert path.is_relative_to(root) and path.is_file()
        data = path.read_bytes()
        assert hashlib.sha256(data).hexdigest() == item['sha256']
        downloads[item['source']] = (item, data)
    names = ['download_reproduce_final.py', 'evidence/downloads/reproduction-T' + args.hour + '.tar.gz',
             'evidence/downloads/reproduction-T' + args.hour + '.json']
    args.out.mkdir(parents=True, exist_ok=False)
    selected = []
    for name in names:
        item, data = downloads['tools/validation/salinity_verification_arrivals/' + name]
        target = args.out / Path(name).name
        with target.open('xb') as stream:
            stream.write(data)
        selected.append(dict(url=item['url'], sha256=item['sha256'], local_download_name=target.name, bytes=len(data)))
    command = [sys.executable, 'download_reproduce_final.py', '--archive', 'reproduction-T' + args.hour + '.tar.gz',
               '--receipt', 'reproduction-T' + args.hour + '.json', '--out', 'reconstructed']
    result = subprocess.run(command, cwd=args.out, capture_output=True, text=True, timeout=120)
    receipt = {'schema': 1, 'checked_at': datetime.now(timezone.utc).isoformat(),
               'generated_notebook_manifest_sha256': hashlib.sha256(raw).hexdigest(),
               'entry_evidence_files_checked': len(downloads), 'selected_downloads': selected,
               'returncode': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr,
               'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               'scope': 'Actual generated notebook download files only; no repository source/data fallback and no live publication claim'}
    with (args.out / 'notebook-download-check.json').open('x', encoding='utf-8') as stream:
        json.dump(receipt, stream, indent=2)
        stream.write('\n')
    result.check_returncode()
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
