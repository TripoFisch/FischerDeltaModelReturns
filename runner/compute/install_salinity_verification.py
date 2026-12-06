"""Install the finite December verification experiment from verified main bytes.

Run as root on bay-model after merging. This changes only the named experiment
directory and its two systemd units; it does not deploy or modify model forecasts.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import importlib.util
import json
import os
from pathlib import Path
import pwd
import subprocess

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = 'tools/validation/salinity_live_verification'
EXPERIMENT = Path('/srv/fdmr-compute/research/salinity-live-verification-20261206w-v2')
UNIT = 'fdmr-salinity-verification'
FILES = [
    'runner/require_main.py', 'runner/compute/install_salinity_verification.py',
    *(f'{PACKAGE}/{name}' for name in ('verify.py', 'plan.json',
      f'{UNIT}.service.example', f'{UNIT}.timer.example')),
]


def run(*args):
    return subprocess.check_output(args, text=True).strip()


def install(commit):
    if os.geteuid() != 0:
        raise ValueError('Run as root on the compute container')
    spec = importlib.util.spec_from_file_location('main_guard', ROOT / 'runner/require_main.py')
    guard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(guard)
    blobs, receipt = guard.release_tree(commit)
    for name in FILES:
        path = ROOT / name
        if path.is_symlink() or guard.blob_sha(path.read_bytes()) != blobs[name]['sha']:
            raise ValueError('Source differs from verified main: ' + name)
    plan = json.loads((ROOT / PACKAGE / 'plan.json').read_text())
    if datetime.now(timezone.utc).timestamp() >= plan['stop_after']:
        raise ValueError('Experiment has expired')
    # The aggregate shared ceiling is not changed by this installer.
    properties = run('systemctl', 'show', 'fdmr-research-hour.slice',
                     '-p', 'CPUQuotaPerSecUSec', '-p', 'MemoryMax', '-p', 'MemorySwapMax')
    caps = dict(line.split('=', 1) for line in properties.splitlines())
    if caps != {'CPUQuotaPerSecUSec': '8s', 'MemoryMax': str(22 * 1024**3), 'MemorySwapMax': '0'}:
        raise ValueError('Review changed aggregate compute limits before installing: ' + properties)
    units = {suffix: Path('/etc/systemd/system') / f'{UNIT}.{suffix}' for suffix in ('service', 'timer')}
    if EXPERIMENT.exists() or any(path.exists() for path in units.values()):
        raise ValueError('Refusing to overwrite an existing experiment or unit')
    source = EXPERIMENT / ('source-' + commit)
    source.mkdir(parents=True)
    for name in FILES:
        target = source / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / name).read_bytes())
        target.chmod(0o444)
    captures = EXPERIMENT / 'captures'
    captures.mkdir()
    account = pwd.getpwnam('fdmr')
    os.chown(captures, account.pw_uid, account.pw_gid)
    captures.chmod(0o750)
    for suffix, target in units.items():
        template = (source / PACKAGE / f'{UNIT}.{suffix}.example').read_text()
        text = template.replace('REVIEWED_MAIN_SOURCE', str(source))
        # Archive units before activation and keep their origin in the receipt.
        (EXPERIMENT / target.name).write_text(text)
        target.write_text(text)
        target.chmod(0o644)
    run('systemd-analyze', 'verify', *(str(path) for path in units.values()))
    run('systemctl', 'daemon-reload')
    # First successful capture is required before enabling recurring work.
    run('systemctl', 'start', UNIT + '.service')
    if run('systemctl', 'show', UNIT + '.service', '-p', 'Result', '--value') != 'success':
        raise ValueError('Initial verification failed; timer not enabled')
    run('systemctl', 'enable', '--now', UNIT + '.timer')
    receipt.update(experiment=str(EXPERIMENT), source=str(source), aggregate_limits=caps,
                   stop_after=plan['stop_after'], initial_capture='success', timer='enabled',
                   source_files={name: blobs[name]['sha'] for name in FILES})
    (EXPERIMENT / 'deployment.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-commit', required=True)
    install(parser.parse_args().source_commit)
