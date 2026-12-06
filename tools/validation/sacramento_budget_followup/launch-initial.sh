set -euo pipefail
root=/srv/fdmr-compute/research/sacramento-followup-20261206x
mkdir "$root"
mkdir "$root/source"
tar -xzf /tmp/fdmr-sac-followup-source-x.tar.gz -C "$root/source"
python3 "$root/source/fetch.py" "$root/raw"
find /srv/fdmr-compute/research -maxdepth 3 -type f -name observations.sqlite > "$root/cache-paths.txt"
tar -czf /tmp/fdmr-sac-followup-raw-x.tar.gz -C "$root" raw cache-paths.txt
