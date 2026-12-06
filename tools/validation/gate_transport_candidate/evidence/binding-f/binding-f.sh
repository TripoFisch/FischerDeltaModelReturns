#!/bin/bash
set -euo pipefail
cd /srv/fdmr-compute/research/gate-transport-candidate-20261206a
sha256sum -c binding-f.sha256
mkdir candidate-binding-f python-binding-f
tar -xzf binding-f-source.tar.gz -C candidate-binding-f
export CARGO_BUILD_JOBS=2 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1 RUST_TEST_THREADS=1 CARGO_TARGET_DIR=/srv/fdmr-compute/research/gate-transport-candidate-20261206a/target-binding-f
/home/fdmr/.cargo/bin/cargo fmt --manifest-path candidate-binding-f/Cargo.toml --all -- --check
/home/fdmr/.cargo/bin/cargo clippy --offline --manifest-path candidate-binding-f/Cargo.toml -p fdmr-py --all-targets -- -D warnings
/home/fdmr/.cargo/bin/cargo build --release --offline --manifest-path candidate-binding-f/Cargo.toml -p fdmr-py
cp target-binding-f/release/libfdmr_py.so python-binding-f/fdmr_py.so
sha256sum python-binding-f/fdmr_py.so > binding-f-extension.sha256
export PYTHONPATH=/srv/fdmr-compute/research/gate-transport-candidate-20261206a/python-binding-f
/home/fdmr/venv/bin/python -m pytest --import-mode=importlib candidate-binding-f/tools/validation/gate_transport_candidate/test_binding.py candidate-binding-f/tools/validation/gate_coupling_prototype/test_native_audit.py candidate-binding-f/tools/validation/gate_coupling_prototype/test_coupling.py -q --tb=short
