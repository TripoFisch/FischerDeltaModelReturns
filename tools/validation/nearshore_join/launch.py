"""Execute a previously frozen case list with bounded process concurrency."""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor
import datetime as dt
import hashlib
import json
from pathlib import Path
import subprocess
import time


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('receipt', type=Path)
    p.add_argument('out', type=Path)
    p.add_argument('--workers', type=int, default=24)
    a = p.parse_args()
    if not 1 <= a.workers <= 24:
        p.error('Worker count must be1..24')
    a.out.mkdir(parents=True, exist_ok=False)
    receipt = json.loads(a.receipt.read_text())
    binary = Path(receipt['binary'])
    if sha(binary) != receipt['binary_sha256']:
        raise ValueError('Frozen engine binary changed')
    for case in receipt['cases']:
        if sha(Path(case['file'])) != case['sha256']:
            raise ValueError('Frozen replay spec changed')
    started = dt.datetime.now(dt.timezone.utc).isoformat()
    def run(case):
        start = time.monotonic()
        with (a.out/(case['name']+'.log')).open('wb') as log:
            try:
                result = subprocess.run([str(binary), case['file'], str(a.out/(case['name']+'.jsonl'))],
                                        stdout=log, stderr=subprocess.STDOUT, timeout=600)
                code, error = result.returncode, None
            except subprocess.TimeoutExpired:
                code, error = -1, '600second per-case timeout'
        row = {'name': case['name'], 'returncode': code, 'error': error, 'wall_seconds': time.monotonic()-start}
        print(json.dumps(row), flush=True)
        return row
    with ThreadPoolExecutor(max_workers=a.workers) as pool:
        results = list(pool.map(run, receipt['cases']))
    result = {'started_utc': started, 'finished_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
              'receipt_sha256': sha(a.receipt), 'workers': a.workers, 'cases': results,
              'success': all(c['returncode'] == 0 for c in results)}
    (a.out/'execution.json').write_text(json.dumps(result, indent=2)+'\n')
    if not result['success']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
