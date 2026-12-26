set -euo pipefail
root=/srv/fdmr-compute/research/sacramento-boundary-20261206z
mkdir "$root"
mkdir "$root/source"
tar -xzf /tmp/fdmr-sac-boundary-source-z.tar.gz -C "$root/source"
python3 "$root/source/fetch.py" "$root/raw"
tar -czf /tmp/fdmr-sac-boundary-raw-z.tar.gz -C "$root" raw
