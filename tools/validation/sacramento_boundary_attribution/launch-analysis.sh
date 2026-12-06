set -euo pipefail
root=/srv/fdmr-compute/research/sacramento-boundary-20261206z
tar -xzf /tmp/fdmr-sac-boundary-analysis-z.tar.gz -C "$root"
/home/fdmr/venv/bin/python "$root/source/run.py" "$root"
/home/fdmr/venv/bin/python "$root/tests/test_sacramento_boundary_attribution.py"
tar -czf /tmp/fdmr-sac-boundary-results-z.tar.gz -C "$root" run1
