#!/bin/bash
set -euo pipefail
cd /srv/fdmr-compute/research/gate-transport-candidate-20261206a
sha256sum -c native-c.sha256
mkdir baseline-c candidate-native-c
tar -xzf baseline.tar.gz -C baseline-c
tar -xzf candidate-native-c.tar.gz -C candidate-native-c
mkdir -p baseline-c/crates/fdmr-math/tests candidate-native-c/crates/fdmr-math/tests
cp candidate-native-c/tools/validation/gate_transport_candidate/baseline_identity.rs baseline-c/crates/fdmr-math/tests/transport_baseline_identity.rs
cp candidate-native-c/tools/validation/gate_transport_candidate/baseline_identity.rs candidate-native-c/crates/fdmr-math/tests/transport_baseline_identity.rs
sha256sum candidate-native-c/crates/fdmr-math/src/layered.rs candidate-native-c/crates/fdmr-math/src/layered/scalar_transport.rs candidate-native-c/crates/fdmr-math/src/layered/limited_transport_tests.rs baseline-c/crates/fdmr-math/tests/transport_baseline_identity.rs candidate-native-c/crates/fdmr-math/tests/transport_baseline_identity.rs > compiled-source-native-c.sha256
export CARGO_BUILD_JOBS=2 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1 RUST_TEST_THREADS=1
export CARGO_TARGET_DIR=/srv/fdmr-compute/research/gate-transport-candidate-20261206a/target-candidate-c
/home/fdmr/.cargo/bin/cargo test --release --offline --manifest-path candidate-native-c/Cargo.toml -p fdmr-math --features layered --lib layered:: -- --nocapture
/usr/bin/time -p env CARGO_TARGET_DIR=/srv/fdmr-compute/research/gate-transport-candidate-20261206a/target-baseline-c FDMR_IDENTITY_OUT=/srv/fdmr-compute/research/gate-transport-candidate-20261206a/baseline-identity-c.csv /home/fdmr/.cargo/bin/cargo test --release --offline --manifest-path baseline-c/Cargo.toml -p fdmr-math --features layered --test transport_baseline_identity -- --nocapture
/usr/bin/time -p env FDMR_IDENTITY_OUT=/srv/fdmr-compute/research/gate-transport-candidate-20261206a/candidate-identity-c.csv /home/fdmr/.cargo/bin/cargo test --release --offline --manifest-path candidate-native-c/Cargo.toml -p fdmr-math --features layered --test transport_baseline_identity -- --nocapture
/home/fdmr/venv/bin/python compare-native-c.py
/home/fdmr/.cargo/bin/cargo clippy --offline --manifest-path candidate-native-c/Cargo.toml -p fdmr-math --features layered --all-targets -- -D warnings
/home/fdmr/.cargo/bin/cargo fmt --manifest-path candidate-native-c/Cargo.toml --all -- --check
