#!/bin/bash
set -euo pipefail
cd /srv/fdmr-compute/research/gate-transport-candidate-20261206a/coupled-a/analysis
sha256sum -c SHA256SUMS
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
/home/fdmr/venv/bin/python coupled_sensitivity.py /srv/fdmr-compute/research/gate-transport-candidate-20261206a/coupled-a/results --output /srv/fdmr-compute/research/gate-transport-candidate-20261206a/coupled-a/sensitivity.json
/home/fdmr/venv/bin/python summarize.py
/home/fdmr/venv/bin/python pack.py
