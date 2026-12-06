set -euo pipefail
root=/srv/fdmr-compute/research/sacramento-followup-20261206x
tar -xzf /tmp/fdmr-sac-followup-analysis-x.tar.gz -C "$root"
/home/fdmr/venv/bin/python "$root/source/run.py" "$root"
tar -czf /tmp/fdmr-sac-followup-final-x.tar.gz -C "$root" prepared.json.gz run1 raw-extra gate-source-freeze.json
