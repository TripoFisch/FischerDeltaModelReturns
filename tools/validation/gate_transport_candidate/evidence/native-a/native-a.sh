#!/bin/bash
set -euo pipefail
cd /srv/fdmr-compute/research/gate-transport-candidate-20261206a
sha256sum -c native-a.sha256
mkdir baseline-a candidate-native-a
tar -xzf baseline.tar.gz -C baseline-a
tar -xzf candidate-native-a.tar.gz -C candidate-native-a
mkdir -p baseline-a/crates/fdmr-math/tests candidate-native-a/crates/fdmr-math/tests
cp candidate-native-a/tools/validation/gate_transport_candidate/baseline_identity.rs baseline-a/crates/fdmr-math/tests/transport_baseline_identity.rs
cp candidate-native-a/tools/validation/gate_transport_candidate/baseline_identity.rs candidate-native-a/crates/fdmr-math/tests/transport_baseline_identity.rs
sha256sum candidate-native-a/crates/fdmr-math/src/layered.rs candidate-native-a/crates/fdmr-math/src/layered/scalar_transport.rs candidate-native-a/crates/fdmr-math/src/layered/limited_transport_tests.rs baseline-a/crates/fdmr-math/tests/transport_baseline_identity.rs candidate-native-a/crates/fdmr-math/tests/transport_baseline_identity.rs > compiled-source-native-a.sha256
export CARGO_BUILD_JOBS=2 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1 RUST_TEST_THREADS=1
export CARGO_TARGET_DIR=/srv/fdmr-compute/research/gate-transport-candidate-20261206a/target-candidate-a
/home/fdmr/.cargo/bin/cargo test --offline --manifest-path candidate-native-a/Cargo.toml -p fdmr-math --features layered --lib layered:: -- --nocapture
CARGO_TARGET_DIR=/srv/fdmr-compute/research/gate-transport-candidate-20261206a/target-baseline-a FDMR_IDENTITY_OUT=/srv/fdmr-compute/research/gate-transport-candidate-20261206a/baseline-identity-a.csv /home/fdmr/.cargo/bin/cargo test --offline --manifest-path baseline-a/Cargo.toml -p fdmr-math --features layered --test transport_baseline_identity -- --nocapture
FDMR_IDENTITY_OUT=/srv/fdmr-compute/research/gate-transport-candidate-20261206a/candidate-identity-a.csv /home/fdmr/.cargo/bin/cargo test --offline --manifest-path candidate-native-a/Cargo.toml -p fdmr-math --features layered --test transport_baseline_identity -- --nocapture
/home/fdmr/venv/bin/python compare-native-a.py
/home/fdmr/.cargo/bin/cargo clippy --offline --manifest-path candidate-native-a/Cargo.toml -p fdmr-math --features layered --all-targets -- -D warnings
/home/fdmr/.cargo/bin/cargo fmt --manifest-path candidate-native-a/Cargo.toml --all -- --check
