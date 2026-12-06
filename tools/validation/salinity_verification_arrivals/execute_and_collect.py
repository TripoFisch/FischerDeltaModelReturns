"""Retain exact launch streams and copy a completed bounded audit batch."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--launcher', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    meta = json.loads((args.bundle / 'batch-meta.json').read_bytes())
    batch = meta['batch']
    assert batch in ('t09', 't10', 't11')
    args.out.mkdir(parents=True, exist_ok=False)
    command = [sys.executable, str(args.launcher), '--bundle', str(args.bundle)]
    started = datetime.now(timezone.utc).isoformat()
    result = subprocess.run(command, capture_output=True, timeout=1900)
    for name in ('stdout', 'stderr'):
        (args.out / ('launch-' + name + '.txt')).write_bytes(getattr(result, name))
    receipt = {'schema': 1, 'started_at': started, 'finished_at': datetime.now(timezone.utc).isoformat(),
               'command': command, 'returncode': result.returncode, 'batch': batch,
               'launcher_sha256': hashlib.sha256(args.launcher.read_bytes()).hexdigest(),
               'source_archive_sha256': meta['archive_sha256'],
               'collector_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (args.out / 'launch-receipt.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    result.check_returncode()
    remote = '/srv/fdmr-compute/research/salinity-arrivals-20261206-' + batch
    subprocess.run(['scp', '-r', 'bay-model:' + remote + '/results/batch-' + batch, str(args.out / 'results')], check=True)
    journal = subprocess.run(['ssh', 'bay-model', 'journalctl -u fdmr-salinity-arrivals-' + batch + '-20261206 --no-pager -o short-iso'], capture_output=True, timeout=30, check=True)
    (args.out / 'compute-journal.txt').write_bytes(journal.stdout)
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
