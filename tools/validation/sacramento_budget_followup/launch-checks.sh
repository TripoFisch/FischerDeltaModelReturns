set -euo pipefail
root=/srv/fdmr-compute/research/sacramento-followup-20261206x
python3 "$root/source/fetch_last.py" "$root/raw-last"
mkdir -p "$root/checks/python/tests" "$root/checks/tools/validation/sacramento_budget_followup"
cp "$root/tests/test_sacramento_budget_followup.py" "$root/checks/python/tests/"
cp "$root/source/model.py" "$root/checks/tools/validation/sacramento_budget_followup/"
/home/fdmr/venv/bin/python "$root/checks/python/tests/test_sacramento_budget_followup.py"
/home/fdmr/venv/bin/python "$root/source/audit.py" "$root" > "$root/run1/independent-audit.json"
cat "$root/run1/independent-audit.json"
journalctl --no-pager -o short-iso -u fdmr-sac-followup-inventory-x.service -u fdmr-sac-followup-fetch-x.service -u fdmr-sac-followup-cache-x.service -u fdmr-sac-followup-paths-x.service -u fdmr-sac-followup-read-x.service -u fdmr-sac-followup-gates-x.service -u fdmr-sac-followup-prepare-x.service -u fdmr-sac-followup-run-x.service > "$root/execution.log"
tar -czf /tmp/fdmr-sac-followup-last-x.tar.gz -C "$root" raw-last execution.log run1/independent-audit.json
