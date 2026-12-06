set -euo pipefail
root=/srv/fdmr-compute/research/sacramento-boundary-20261206z
mkdir "$root/public-check"
mkdir "$root/public-check/evidence"
cp /tmp/fdmr-sac-boundary-analysis-z.tar.gz "$root/public-check/analysis-source.tar.gz"
cp -r "$root/run1" "$root/public-check/evidence/run1"
/home/fdmr/venv/bin/python "$root/source/audit.py" "$root/public-check" > "$root/public-check/independent-audit.json"
cat "$root/public-check/independent-audit.json"
journalctl --no-pager -o short-iso -u fdmr-sac-boundary-fetch-z -u fdmr-sac-boundary-fetch-z2 -u fdmr-sac-boundary-wdl-z -u fdmr-sac-boundary-wdl-z2 -u fdmr-sac-boundary-analysis-z > "$root/execution.log"
