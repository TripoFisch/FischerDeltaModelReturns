#!/bin/bash
set -euo pipefail
cd /srv/fdmr-compute/research/gate-transport-candidate-20261206a
sha256sum -c SHA256SUMS
mkdir baseline candidate
tar -xzf baseline.tar.gz -C baseline
tar -xzf candidate.tar.gz -C candidate
/home/fdmr/.cargo/bin/rustfmt --edition 2021 candidate/crates/fdmr-math/src/layered.rs candidate/tools/validation/gate_transport_candidate/baseline_identity.rs
tar -czf formatted-source.tar.gz -C candidate crates/fdmr-math/src/layered.rs crates/fdmr-math/src/layered/scalar_transport.rs crates/fdmr-math/src/layered/limited_transport_tests.rs tools/validation/gate_transport_candidate/baseline_identity.rs
sha256sum formatted-source.tar.gz
