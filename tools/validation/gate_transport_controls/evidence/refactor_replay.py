"""Replay three frozen controls through the refactored native kernel."""
from pathlib import Path
import hashlib
import json
import sys

root = Path(__file__).resolve().parent
package = root / 'source/tools/validation/gate_coupling_prototype'
sys.path.insert(0, str(package))
import run
import fdmr_py

selected = {'tide_top-l4-dt60', 'density_exchange-l2-dt60', 'tide_mixing-l4-dt60'}
plan = json.loads((package/'plan.json').read_text())
destination = root/'refactor-replay'
destination.mkdir()
receipt = {'plan_sha256': hashlib.sha256((package/'plan.json').read_bytes()).hexdigest(),
           'native_module': fdmr_py.__file__,
           'native_sha256': hashlib.sha256(Path(fdmr_py.__file__).read_bytes()).hexdigest(),
           'cases': []}
for case in run.declarations(plan):
    if case['id'] in selected:
        run.run_case(case, destination/case['id'])
        receipt['cases'].append(case['id'])
assert set(receipt['cases']) == selected
(destination/'receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
print(json.dumps(receipt, indent=2))
