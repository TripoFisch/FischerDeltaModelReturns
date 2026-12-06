#!/bin/bash
set -euo pipefail
cd /srv/fdmr-compute/research/gate-transport-candidate-20261206a
sha256sum -c native-d.sha256
export CARGO_BUILD_JOBS=2 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1 RUST_TEST_THREADS=1
sha256sum candidate-native-c/crates/fdmr-math/src/layered.rs candidate-native-c/crates/fdmr-math/src/layered/*.rs > compiled-source-native-d.sha256
/home/fdmr/venv/bin/python timed-native-d.py
CARGO_TARGET_DIR=/srv/fdmr-compute/research/gate-transport-candidate-20261206a/target-candidate-c /home/fdmr/.cargo/bin/cargo clippy --offline --manifest-path candidate-native-c/Cargo.toml -p fdmr-math --features layered --all-targets -- -D warnings
/home/fdmr/.cargo/bin/cargo fmt --manifest-path candidate-native-c/Cargo.toml --all -- --check
