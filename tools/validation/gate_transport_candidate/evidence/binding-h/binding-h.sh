#!/bin/bash
set -euo pipefail
cd /srv/fdmr-compute/research/gate-transport-candidate-20261206a
sha256sum -c binding-h.sha256
mkdir binding-h-tests python-baseline-h
tar -xzf binding-h-tests.tar.gz -C binding-h-tests
sha256sum python-binding-g/fdmr_py.so > binding-h-candidate-extension.sha256
export CARGO_BUILD_JOBS=2 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1 RUST_TEST_THREADS=1 CARGO_TARGET_DIR=/srv/fdmr-compute/research/gate-transport-candidate-20261206a/target-binding-f PYTHONPATH=/srv/fdmr-compute/research/gate-transport-candidate-20261206a/python-binding-g
/home/fdmr/venv/bin/python -m pytest --import-mode=importlib binding-h-tests/tools/validation/gate_transport_candidate/test_binding.py binding-h-tests/tools/validation/gate_coupling_prototype/test_native_audit.py binding-h-tests/tools/validation/gate_coupling_prototype/test_coupling.py -q --tb=short
/home/fdmr/.cargo/bin/cargo build --release --offline --manifest-path baseline-c/Cargo.toml -p fdmr-py
cp target-binding-f/release/libfdmr_py.so python-baseline-h/fdmr_py.so
sha256sum python-baseline-h/fdmr_py.so > binding-h-baseline-extension.sha256
