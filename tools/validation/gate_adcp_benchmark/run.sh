#!/bin/sh
set -eu
root=/srv/fdmr-compute/research/gate-adcp-20261206t
cd "$root/source"
sha256sum ./*.py ./*.json > "$root/evidence/source-sha256.txt"
python3 -m unittest discover -s . -p 'test_*.py' -v > "$root/evidence/tests.txt" 2>&1
python3 parse_usgs.py --source "$root/originals" --output "$root/evidence"
python3 independent_check.py "$root/originals" "$root/evidence"
python3 probe_sources.py "$root/evidence/sources" requests.json
