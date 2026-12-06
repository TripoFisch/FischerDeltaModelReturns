#!/bin/bash
set -euo pipefail
cd /srv/fdmr-compute/research/gate-transport-candidate-20261206a/coupled-a
sha256sum -c SHA256SUMS
mkdir source
tar -xzf coupled-a-source.tar.gz -C source
/home/fdmr/venv/bin/python run.py
