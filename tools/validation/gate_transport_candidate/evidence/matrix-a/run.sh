#!/bin/bash
set -euo pipefail
cd /srv/fdmr-compute/research/gate-transport-candidate-20261206a/matrix-a
sha256sum -c SHA256SUMS
mkdir scorer
tar -xzf scorer.tar.gz -C scorer
/home/fdmr/venv/bin/python run_matrix.py
