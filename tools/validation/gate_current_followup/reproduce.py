"""Offline public-evidence reproduction; requires NumPy and SciPy, no network."""
import gzip
import hashlib
import json
import math
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path


def compare(left, right):
    if isinstance(left, dict):
        assert left.keys() == right.keys()
        for key in left:
            compare(left[key], right[key])
    elif isinstance(left, list):
        assert len(left) == len(right)
        for a, b in zip(left, right):
            compare(a, b)
    elif isinstance(left, float):
        assert math.isclose(left, right, rel_tol=2e-10, abs_tol=2e-10), (left, right)
    else:
        assert left == right, (left, right)


def run(here):
    public = here / 'evidence'
    manifest = json.loads((public / 'manifest.json').read_text())
    for item in manifest['files']:
        path = here / item['path']
        assert path.stat().st_size == item['bytes']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == item['sha256'], item['path']
    pair_manifest = json.loads((public / 'pair-block-manifest.json').read_text())
    with tempfile.TemporaryDirectory(prefix='gate-current-public-') as temporary:
        root = Path(temporary)
        out = root / 'evidence'
        out.mkdir()
        for p in public.iterdir():
            if p.is_file() and not p.name.startswith('paired-cells-'):
                shutil.copyfile(p, out / p.name)
        for name in sorted({p['archive'] for p in pair_manifest}):
            permitted = {p['member']: p for p in pair_manifest if p['archive'] == name}
            with tarfile.open(public / name, 'r:gz') as archive:
                assert {m.name for m in archive.getmembers()} == permitted.keys()
                for member in archive.getmembers():
                    assert member.isfile() and Path(member.name).name == member.name
                    value = archive.extractfile(member).read()
                    assert len(value) == permitted[member.name]['bytes']
                    assert hashlib.sha256(value).hexdigest() == permitted[member.name]['sha256']
                    (out / member.name).write_bytes(value)
        prior = here.parent / 'gate_adcp_benchmark' / 'evidence' / 'snapshot-pairs.csv'
        if prior.exists():
            shutil.copyfile(prior, root / 'prior-snapshot-pairs.csv')
        elif (public / 'previous-snapshot-pairs.csv.gz').exists():
            with gzip.open(public / 'previous-snapshot-pairs.csv.gz', 'rb') as stream:
                (root / 'prior-snapshot-pairs.csv').write_bytes(stream.read())
        receipt = out / 'independent-recheck.json'
        subprocess.run([sys.executable, str(here / 'check.py'), str(root), '--report', str(receipt)], check=True)
        independent = json.loads(receipt.read_text())
        subprocess.run([sys.executable, str(here / 'score.py'), str(root)], check=True, stdout=subprocess.DEVNULL)
        compare(json.loads((public / 'results.json').read_text()), json.loads((out / 'results.json').read_text()))
        report = {'passed': True, 'manifest_files_verified': len(manifest['files']), 'paired_blocks_verified': len(pair_manifest),
                  'all_result_fields_reproduced': True, 'independent_scalar_check': independent,
                  'scope': 'Public offline arithmetic, receipt hashes and deterministic operator witnesses. Original source extraction is separately verified on retained originals; no network or production solver execution.'}
        print(json.dumps(report, indent=2))
        return report


if __name__ == '__main__':
    run(Path(__file__).resolve().parent)
