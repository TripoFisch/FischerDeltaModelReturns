"""Replay the frozen compute source in a fresh temporary directory (read-only)."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

import numpy as np


def main():
    package = Path(__file__).resolve().parent
    retained = package / 'verification-final'
    receipt = json.loads((retained / 'execution.json').read_text())
    archive = retained / 'executed-source.tar.gz'
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == receipt['archive_sha256']
    with tempfile.TemporaryDirectory(prefix='fdmr-river-handoff-') as folder:
        root = Path(folder)
        with tarfile.open(archive) as tar:
            tar.extractall(root, filter='data')
        env = {**os.environ, 'PYTHONPATH': str(root / 'source/python'),
               'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1', 'MKL_NUM_THREADS': '1'}
        subprocess.run([sys.executable, str(root / 'source/tools/validation/river_handoff_repair/run.py'), str(root)],
                       env=env, check=True, capture_output=True, text=True)
        actual = json.loads((root / 'results/results.json').read_text())
        expected = json.loads((retained / 'results/results.json').read_text())
        for record in (actual, expected):
            record.pop('process_resources')
            for block in record['blocks']:
                block.pop('witness_sha256', None)  # archive encoding can differ by numpy version
        checks = 0

        def compare(a, b):
            nonlocal checks
            if isinstance(a, dict):
                assert a.keys() == b.keys()
                for key in a:
                    compare(a[key], b[key])
            elif isinstance(a, list):
                assert len(a) == len(b)
                for x, y in zip(a, b):
                    compare(x, y)
            elif isinstance(a, (int, float)):
                np.testing.assert_allclose(a, b, rtol=1e-11, atol=1e-8)
                checks += 1
            else:
                assert a == b
                checks += 1

        compare(actual, expected)
        for block in actual['blocks']:
            if block['status'] != 'scored':
                continue
            with np.load(root / 'results' / block['witness']) as a, np.load(retained / 'results' / block['witness']) as b:
                assert a.files == b.files
                for key in a.files:
                    np.testing.assert_allclose(a[key], b[key], rtol=1e-11, atol=1e-9)
                    checks += a[key].size
        print(json.dumps({'passed': True, 'checks': checks, 'source_archive_sha256': receipt['archive_sha256']}))


if __name__ == '__main__':
    main()
