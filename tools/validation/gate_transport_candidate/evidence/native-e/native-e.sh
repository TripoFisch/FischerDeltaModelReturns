#!/bin/bash
set -euo pipefail
cd /srv/fdmr-compute/research/gate-transport-candidate-20261206a
sha256sum -c native-e.sha256
mkdir candidate-native-e
tar -xzf candidate-native-e.tar.gz -C candidate-native-e
mkdir -p candidate-native-e/crates/fdmr-math/tests
cp candidate-native-e/tools/validation/gate_transport_candidate/baseline_identity.rs candidate-native-e/crates/fdmr-math/tests/transport_baseline_identity.rs
export CARGO_BUILD_JOBS=2 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1 RUST_TEST_THREADS=1 CARGO_TARGET_DIR=/srv/fdmr-compute/research/gate-transport-candidate-20261206a/target-candidate-c
sha256sum candidate-native-e/crates/fdmr-math/src/layered.rs candidate-native-e/crates/fdmr-math/src/layered/*.rs > compiled-source-native-e.sha256
/home/fdmr/.cargo/bin/cargo fmt --manifest-path candidate-native-e/Cargo.toml --all -- --check
/home/fdmr/.cargo/bin/cargo clippy --offline --manifest-path candidate-native-e/Cargo.toml -p fdmr-math --features layered --all-targets -- -D warnings
/home/fdmr/.cargo/bin/cargo test --release --offline --manifest-path candidate-native-e/Cargo.toml -p fdmr-math --features layered --lib layered::limited_transport_tests:: -- --nocapture
FDMR_IDENTITY_OUT=/srv/fdmr-compute/research/gate-transport-candidate-20261206a/candidate-identity-e.csv /home/fdmr/.cargo/bin/cargo test --release --offline --manifest-path candidate-native-e/Cargo.toml -p fdmr-math --features layered --test transport_baseline_identity -- --nocapture
cmp baseline-identity-d-0.csv candidate-identity-e.csv
sha256sum candidate-identity-e.csv > identity-receipt-e.sha256
