#!/bin/bash
set -euo pipefail
root=/srv/fdmr-compute/research/rhine-domain-20261206e
cd "$root"
tar -xzf candidate-audit-e.tar.gz
export PYTHONPATH=/srv/fdmr-compute/research/rhine-domain-20261206c/source/python:/srv/fdmr-compute/research/gate-transport-controls-20261206a/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
/home/fdmr/venv/bin/python -m pytest /srv/fdmr-compute/research/rhine-domain-20261206c/source/python/tests/test_sea.py /srv/fdmr-compute/research/rhine-domain-20261206c/source/python/tests/test_display_water.py -q -p no:cacheprovider --basetemp "$root/test-temp"
/home/fdmr/venv/bin/python audit.py /srv/fdmr-compute/research/rhine-domain-20261206c/input /srv/fdmr-compute/research/rhine-domain-20261206c/source/regions/rhine-meuse candidate --publish --skip-cartography
sha256sum candidate-audit-e.tar.gz audit.py /srv/fdmr-compute/research/rhine-domain-20261206c/candidate-source-c.tar.gz /srv/fdmr-compute/research/rhine-domain-20261206c/source/python/fdmr_runner/sea.py /srv/fdmr-compute/research/rhine-domain-20261206c/source/python/tests/test_sea.py > executed-source-sha256.txt
