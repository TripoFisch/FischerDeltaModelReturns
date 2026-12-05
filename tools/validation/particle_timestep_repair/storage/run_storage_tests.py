"""Bounded native storage regression checks, including retained old failures."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

root = Path(sys.argv[1])
phase = sys.argv[2]
source = root / phase
results = root / (phase + '-results.json')
env = dict(os.environ, CARGO_HOME='/home/fdmr/.cargo', RUSTUP_HOME='/home/fdmr/.rustup',
           CARGO_BUILD_JOBS='1', RAYON_NUM_THREADS='1', OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
if phase.startswith('fixed'):
    subprocess.run(['/home/fdmr/.cargo/bin/rustfmt', '--edition', '2021',
                    'crates/fdmr-math/src/tidal_storage.rs', 'crates/fdmr-math/src/parcel.rs'],
                   cwd=source, env=env, timeout=30, check=True)
tests = (
    ('fixed_near_water_uptake_matches_the_continuous_mass_balance', not phase.startswith('baseline')),
    ('dead_zone_end_states_follow_the_two_state_mass_balance', not phase.startswith('baseline')),
    ('a_draining_store_releases_its_volume_fraction_without_exponential_bias', True),
)
receipt = {'phase': phase, 'source_sha256': {
    name: hashlib.sha256((source / name).read_bytes()).hexdigest()
    for name in ('crates/fdmr-math/src/tidal_storage.rs', 'crates/fdmr-math/src/parcel.rs')}, 'tests': []}
for test, should_pass in tests:
    cmd = ['/home/fdmr/.cargo/bin/cargo', 'test', '--offline', '--locked', '--jobs', '1',
           '--release', '-p', 'fdmr-math', test, '--target-dir', str(root / 'target'), '--', '--nocapture']
    start = time.monotonic()
    with (root / (phase + '-' + test + '.log')).open('w') as log:
        p = subprocess.run(cmd, cwd=source, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=300)
    text = (root / (phase + '-' + test + '.log')).read_text()
    ran_test = test in text and ('test result: ok.' in text or 'test result: FAILED.' in text)
    row = {'test': test, 'returncode': p.returncode, 'expected_pass': should_pass,
           'expectation_met': ran_test and (p.returncode == 0) == should_pass, 'command': cmd,
           'elapsed_s': time.monotonic() - start}
    receipt['tests'].append(row)
    results.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(row), flush=True)
receipt['expectations_met'] = all(row['expectation_met'] for row in receipt['tests'])
results.write_text(json.dumps(receipt, indent=2) + '\n')
if not receipt['expectations_met']:
    raise SystemExit(1)
