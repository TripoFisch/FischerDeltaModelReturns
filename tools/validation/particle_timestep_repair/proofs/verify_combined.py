import hashlib
import json
from pathlib import Path
import subprocess
import tarfile

ROOT = Path('/srv/fdmr-compute/research/particle-timestep-20261205j')
manifest = json.loads((ROOT/'combined-verification-j1-manifest.json').read_text())
archive = ROOT/'combined-verification-j1.tar.gz'
if hashlib.sha256(archive.read_bytes()).hexdigest() != manifest['archive_sha256']:
    raise ValueError('Source archive differs')
out = ROOT/'combined-verification-j1'
out.mkdir(exist_ok=False)
source = out/'source'
source.mkdir()
with tarfile.open(archive) as stream:
    stream.extractall(source, filter='data')
for name, expected in manifest['files'].items():
    if hashlib.sha256((source/name).read_bytes()).hexdigest() != expected:
        raise ValueError('Source bytes differ: '+name)
script = out/'check.sh'
script.write_text('''#!/bin/sh
set -eu
export PATH=/home/fdmr/.cargo/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
export CARGO_HOME=/home/fdmr/.cargo
export RUSTUP_HOME=/home/fdmr/.rustup
export CARGO_BUILD_JOBS=1
export CARGO_TARGET_DIR=/srv/fdmr-compute/research/particle-timestep-20261205j/combined-verification-j1/target
cargo fmt --all --check
cargo clippy --offline --locked --all-targets -- -D warnings
cargo test --offline --locked --release
''')
command = ['systemd-run', '--no-block', '--unit=fdmr-combined-checks-j1',
           '--property=Type=oneshot', '--property=RemainAfterExit=yes',
           '--property=Slice=fdmr-research-hour.slice', '--property=CPUQuota=200%',
           '--property=MemoryMax=6G', '--property=MemorySwapMax=0',
           '--property=TimeoutStartSec=900', '--property=WorkingDirectory='+str(source),
           '/bin/sh', str(script)]
(out/'launch.json').write_text(json.dumps({'command': command, 'source_manifest': manifest}, indent=2)+'\n')
subprocess.run(command, check=True, timeout=30)
