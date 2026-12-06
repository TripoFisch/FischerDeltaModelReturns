#!/bin/bash
set -euo pipefail
cd /srv/fdmr-compute/research/gate-transport-candidate-20261206a/format-c
sha256sum -c SHA256SUMS
mkdir source
tar -xzf source.tar.gz -C source
/home/fdmr/.cargo/bin/rustfmt --edition 2021 source/crates/fdmr-math/src/layered.rs source/tools/validation/gate_transport_candidate/baseline_identity.rs
tar -czf formatted.tar.gz -C source crates/fdmr-math/src/layered.rs crates/fdmr-math/src/layered tools/validation/gate_transport_candidate/baseline_identity.rs
