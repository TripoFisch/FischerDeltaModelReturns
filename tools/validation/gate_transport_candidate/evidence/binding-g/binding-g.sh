#!/bin/bash
set -euo pipefail
cd /srv/fdmr-compute/research/gate-transport-candidate-20261206a
sha256sum -c binding-g.sha256
mkdir candidate-binding-g python-binding-g
tar -xzf binding-g-source.tar.gz -C candidate-binding-g
export CARGO_BUILD_JOBS=2 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1 RUST_TEST_THREADS=1 CARGO_TARGET_DIR=/srv/fdmr-compute/research/gate-transport-candidate-20261206a/target-binding-f
/home/fdmr/.cargo/bin/cargo fmt --manifest-path candidate-binding-g/Cargo.toml --all -- --check
/home/fdmr/.cargo/bin/cargo clippy --offline --manifest-path candidate-binding-g/Cargo.toml -p fdmr-py --all-targets -- -D warnings
/home/fdmr/.cargo/bin/cargo build --release --offline --manifest-path candidate-binding-g/Cargo.toml -p fdmr-py
cp target-binding-f/release/libfdmr_py.so python-binding-g/fdmr_py.so
sha256sum python-binding-g/fdmr_py.so > binding-g-extension.sha256
export PYTHONPATH=/srv/fdmr-compute/research/gate-transport-candidate-20261206a/python-binding-g
/home/fdmr/venv/bin/python -m pytest --import-mode=importlib candidate-binding-g/tools/validation/gate_transport_candidate/test_binding.py candidate-binding-g/tools/validation/gate_coupling_prototype/test_native_audit.py candidate-binding-g/tools/validation/gate_coupling_prototype/test_coupling.py -q --tb=short
