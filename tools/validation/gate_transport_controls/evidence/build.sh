#!/bin/bash
set -euo pipefail
export CARGO_HOME=/home/fdmr/.cargo
export RUSTUP_HOME=/home/fdmr/.rustup
export PATH=/home/fdmr/.cargo/bin:$PATH
export CARGO_BUILD_JOBS=2
root=/srv/fdmr-compute/research/gate-transport-controls-20261206a
cd "$root/source"
cargo fmt --all -- --check
cargo clippy -p fdmr-math --features layered --tests -- -D warnings
cargo test --release -p fdmr-math --features layered layered::
export FDMR_TRANSPORT_CONTROLS_OUT="$root/controls"
cargo test --release -p fdmr-math --features layered layered::transport_controls::export_transport_controls -- --ignored --exact --nocapture
cargo build --release -p fdmr-py
mkdir "$root/python"
cp target/release/libfdmr_py.so "$root/python/fdmr_py.so"
sha256sum "$root/python/fdmr_py.so"
export PYTHONPATH="$root/python"
export OPENBLAS_NUM_THREADS=1
/home/fdmr/venv/bin/python "$root/refactor_replay.py"
