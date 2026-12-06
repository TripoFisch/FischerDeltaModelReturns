#!/bin/sh
set -eu
root=/srv/fdmr-compute/research/gate-adcp-20261206t
cd "$root/source"
/home/fdmr/venv/bin/python -m unittest discover -s . -p 'test_*.py' -v > "$root/evidence/final-tests.txt" 2>&1
cp "$root/evidence/snapshot-results.json" "$root/evidence/snapshot-results-before-finite-check.json"
/home/fdmr/venv/bin/python snapshot.py "$root"
cmp "$root/evidence/snapshot-results.json" "$root/evidence/snapshot-results-before-finite-check.json"
/usr/bin/python3 independent_check.py "$root/originals" "$root/evidence"
/usr/bin/python3 check_snapshot.py "$root/evidence"
/home/fdmr/venv/bin/python check_snapshot_originals.py "$root"
sha256sum ./*.py ./*.json > "$root/evidence/final-source-sha256.txt"
