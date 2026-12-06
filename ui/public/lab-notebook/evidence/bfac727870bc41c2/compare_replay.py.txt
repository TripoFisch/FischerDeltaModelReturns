"""Compare the refactor replay against original archived native arrays."""
from pathlib import Path
import hashlib
import json
import numpy as np

here = Path(__file__).resolve().parent
baseline = here.parent/'gate-coupling-prototype-20261206/harness-d/returned/results'
candidate = here/'returned/refactor-replay'
cases = ['tide_top-l4-dt60', 'density_exchange-l2-dt60', 'tide_mixing-l4-dt60']
rows = []
for case in cases:
    for filename in ['witness.npz', 'checkpoint-continuous.npz', 'checkpoint-resumed.npz']:
        old, new = baseline/case/filename, candidate/case/filename
        if not old.exists():
            assert not new.exists()
            continue
        checked = 0
        with np.load(old, allow_pickle=False) as left, np.load(new, allow_pickle=False) as right:
            assert set(left.files) == set(right.files), case
            for name in left.files:
                a, b = left[name], right[name]
                assert a.dtype == b.dtype and a.shape == b.shape, (case, name)
                assert a.tobytes() == b.tobytes(), (case, name)
                checked += a.nbytes
        rows.append({'case':case, 'file':filename, 'identical_array_bytes':checked,
                     'baseline_sha256':hashlib.sha256(old.read_bytes()).hexdigest(),
                     'candidate_sha256':hashlib.sha256(new.read_bytes()).hexdigest()})
    for filename in ['results.json','declaration.json','checkpoints.json']:
        old, new = baseline/case/filename, candidate/case/filename
        if old.exists():
            a, b = json.loads(old.read_text()), json.loads(new.read_text())
            # Wall/CPU timings are execution provenance, not scientific state.
            if filename == 'results.json':
                for record in (a,b):
                    for key in list(record):
                        if key in ('cpu_s','wall_s'): record.pop(key)
            assert a == b, (case, filename)
receipt = {'all_identical':True,'cases':cases,'arrays':rows,
           'total_identical_array_bytes':sum(row['identical_array_bytes'] for row in rows)}
(here/'refactor-parity.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps(receipt,indent=2))
