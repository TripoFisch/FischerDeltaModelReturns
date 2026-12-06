#!/bin/bash
set -euo pipefail
root=/srv/fdmr-compute/research/rhine-domain-20261206c
cd "$root"
tar -xzf candidate-source-c.tar.gz
mkdir input/cache-snapshot
tar -xzf input/rhine-domain-readonly-20261206.tar.gz -C input/cache-snapshot
export PYTHONPATH="$root/source/python:/srv/fdmr-compute/research/gate-transport-controls-20261206a/python"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
/home/fdmr/venv/bin/python -m pytest source/python/tests/test_sea.py source/python/tests/test_display_water.py -q -p no:cacheprovider --basetemp "$root/test-temp"
/home/fdmr/venv/bin/python source/tools/validation/regional_domain_repair/audit.py input source/regions/rhine-meuse candidate --publish --skip-cartography
sha256sum candidate-source-c.tar.gz source/python/fdmr_runner/sea.py source/python/tests/test_sea.py source/tools/validation/regional_domain_repair/audit.py > executed-source-sha256.txt
