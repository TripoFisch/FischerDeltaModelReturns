#!/bin/bash
set -euo pipefail
cd /srv/fdmr-compute/research/gate-transport-candidate-20261206a/runtime-a
sha256sum -c SHA256SUMS
sha256sum -c expected-binaries.sha256
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
/home/fdmr/.cargo/bin/rustc -Vv > compiler.txt
lscpu --json > machine.json
uname -a > kernel.txt
sha256sum ../python-baseline-h/fdmr_py.so ../python-binding-g/fdmr_py.so > binaries.sha256
/home/fdmr/venv/bin/python runtime_benchmark.py --baseline ../python-baseline-h --candidate ../python-binding-g --output results.json
