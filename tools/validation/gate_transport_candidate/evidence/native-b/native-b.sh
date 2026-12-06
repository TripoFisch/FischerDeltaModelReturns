#!/bin/bash
set -euo pipefail
cd /srv/fdmr-compute/research/gate-transport-candidate-20261206a
sha256sum -c native-b.sha256
mkdir baseline-b candidate-native-b
tar -xzf baseline.tar.gz -C baseline-b
tar -xzf candidate-native-b.tar.gz -C candidate-native-b
mkdir -p baseline-b/crates/fdmr-math/tests candidate-native-b/crates/fdmr-math/tests
cp candidate-native-b/tools/validation/gate_transport_candidate/baseline_identity.rs baseline-b/crates/fdmr-math/tests/transport_baseline_identity.rs
cp candidate-native-b/tools/validation/gate_transport_candidate/baseline_identity.rs candidate-native-b/crates/fdmr-math/tests/transport_baseline_identity.rs
sha256sum candidate-native-b/crates/fdmr-math/src/layered.rs candidate-native-b/crates/fdmr-math/src/layered/scalar_transport.rs candidate-native-b/crates/fdmr-math/src/layered/limited_transport_tests.rs baseline-b/crates/fdmr-math/tests/transport_baseline_identity.rs candidate-native-b/crates/fdmr-math/tests/transport_baseline_identity.rs > compiled-source-native-b.sha256
export CARGO_BUILD_JOBS=2 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1 RUST_TEST_THREADS=1
export CARGO_TARGET_DIR=/srv/fdmr-compute/research/gate-transport-candidate-20261206a/target-candidate-b
/home/fdmr/.cargo/bin/cargo test --release --offline --manifest-path candidate-native-b/Cargo.toml -p fdmr-math --features layered --lib layered:: -- --nocapture
CARGO_TARGET_DIR=/srv/fdmr-compute/research/gate-transport-candidate-20261206a/target-baseline-b FDMR_IDENTITY_OUT=/srv/fdmr-compute/research/gate-transport-candidate-20261206a/baseline-identity-b.csv /home/fdmr/.cargo/bin/cargo test --release --offline --manifest-path baseline-b/Cargo.toml -p fdmr-math --features layered --test transport_baseline_identity -- --nocapture
FDMR_IDENTITY_OUT=/srv/fdmr-compute/research/gate-transport-candidate-20261206a/candidate-identity-b.csv /home/fdmr/.cargo/bin/cargo test --release --offline --manifest-path candidate-native-b/Cargo.toml -p fdmr-math --features layered --test transport_baseline_identity -- --nocapture
/home/fdmr/venv/bin/python compare-native-b.py
/home/fdmr/.cargo/bin/cargo clippy --offline --manifest-path candidate-native-b/Cargo.toml -p fdmr-math --features layered --all-targets -- -D warnings
/home/fdmr/.cargo/bin/cargo fmt --manifest-path candidate-native-b/Cargo.toml --all -- --check
