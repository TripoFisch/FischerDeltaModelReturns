"""Offline read-only Gate ladder receipt/operator/metric reproduction."""
import hashlib
import json
import math
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path


def compare(a, b):
    if isinstance(a, dict):
        assert a.keys() == b.keys()
        for k in a:
            compare(a[k], b[k])
    elif isinstance(a, list):
        assert len(a) == len(b)
        for x, y in zip(a, b):
            compare(x, y)
    elif isinstance(a, float):
        assert math.isclose(a, b, rel_tol=2e-10, abs_tol=2e-10), (a, b)
    else:
        assert a == b, (a, b)


def extract_regular(archive_path, target, permitted=None):
    with tarfile.open(archive_path) as archive:
        members = archive.getmembers()
        for member in members:
            if member.isdir():
                continue
            parts = Path(member.name).parts
            assert member.isfile() and '..' not in parts and not Path(member.name).is_absolute()
            payload = archive.extractfile(member).read()
            if permitted is not None:
                record = permitted[member.name]
                assert len(payload) == record['bytes'] and hashlib.sha256(payload).hexdigest() == record['sha256']
            path = target / member.name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('xb') as stream:
                stream.write(payload)


def run(here):
    evidence = here / 'evidence'
    manifest = json.loads((evidence / 'manifest.json').read_text())
    for r in manifest['files']:
        path = here / r['path']
        assert path.stat().st_size == r['bytes'] and hashlib.sha256(path.read_bytes()).hexdigest() == r['sha256'], r['path']
    blocks = json.loads((evidence / 'paired-block-manifest.json').read_text())
    with tempfile.TemporaryDirectory(prefix='gate-ladder-public-') as temporary:
        root = Path(temporary)
        out = root / 'evidence'
        out.mkdir()
        for path in evidence.iterdir():
            if path.is_file() and not path.name.startswith('paired-cells-') and path.suffix != '.tar':
                shutil.copyfile(path, out / path.name)
        for path in here.glob('*.py'):
            shutil.copyfile(path, root / path.name)
        for name in sorted({r['archive'] for r in blocks}):
            extract_regular(evidence / name, out, {r['member']: r for r in blocks if r['archive'] == name})
        extract_regular(here / 'source-baseline.tar', root / 'production')
        subprocess.run([sys.executable, str(out / 'reviewer-witness.py.txt'), str(out)], check=True)
        scoring_review = out / 'reviewer-scoring.py.txt'
        if scoring_review.exists():
            subprocess.run([sys.executable, str(scoring_review), str(root), '--pairs-dir', str(out)], check=True)
        subprocess.run([sys.executable, str(out / 'reviewer-summary.py.txt'), str(out)], check=True)
        subprocess.run([sys.executable, str(root / 'score.py'), str(root)], check=True, stdout=subprocess.DEVNULL)
        compare(json.loads((evidence / 'results.json').read_text()), json.loads((out / 'results.json').read_text()))
        # The original invariant receipt stays immutable; this execution uses a fresh root.
        invariant_root = root / 'invariant-recheck'
        (invariant_root / 'evidence').mkdir(parents=True)
        subprocess.run([sys.executable, str(root / 'invariants.py'), str(invariant_root)], check=True, stdout=subprocess.DEVNULL)
        invariant = json.loads((invariant_root / 'evidence' / 'manufactured-invariants.json').read_text())
        assert invariant['passed']
        result = {'passed': True, 'manifest_files': len(manifest['files']), 'paired_blocks': len(blocks),
                  'all_result_fields_reproduced': True, 'independent_witness_audit': True,
                  'independent_scoring_audit': scoring_review.exists(), 'production_invariant_cases': len(invariant['cases']),
                  'scope': 'Fresh temporary directory; offline public hashes, independently reconstructed witnesses and metrics, all producer result fields, and baseline manufactured correction invariants. Does not fetch source files or invent historical forcing.'}
        print(json.dumps(result, indent=2))
        return result


if __name__ == '__main__':
    run(Path(__file__).resolve().parent)
