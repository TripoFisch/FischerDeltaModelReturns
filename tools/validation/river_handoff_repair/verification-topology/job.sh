#!/bin/sh
set -eu
cd "/srv/fdmr-compute/research/river-handoff-topology-20261206af/source"
export PYTHONPATH="$PWD/python"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
/home/fdmr/venv/bin/python -m pytest python/tests/test_river_handoffs.py -q -p no:cacheprovider --basetemp ../pytest > ../tests.txt 2>&1
/home/fdmr/venv/bin/python tools/validation/river_handoff_repair/run.py "/srv/fdmr-compute/research/river-handoff-topology-20261206af" > ../replay.txt 2>&1
