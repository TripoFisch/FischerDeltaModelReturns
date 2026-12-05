"""Exact frozen-E1 versus adopted-wrapper replay; no calibration or source fetch."""
from pathlib import Path
from types import SimpleNamespace
import hashlib
import importlib.util
import json
import sys
import numpy as np
from fdmr_runner import coast

root = Path(sys.argv[1])
source = root/'edge-native-h1/source/python/fdmr_runner/coast.py'
spec = importlib.util.spec_from_file_location('fdmr_runner.frozen_edge_candidate', source)
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
folder = root/'results/fields-h2'
with np.load(folder/'series.npz') as saved:
    values = {k:saved[k] for k in saved.files}
times, used = values['t'], values['bay_used']
geo = json.loads((folder/'branches/control/geometry/bay.json').read_text())
p = {**geo, 'join':geo['edges']['coast']}
m = SimpleNamespace(**{k:values['coast_'+k] for k in ['x','y','tri','depth','join','open']})
keys = ['u','v','level','u_views','v_views']
data = {int(t):{k:values['coast_raw_'+k][i] for k in keys} for i,t in enumerate(times)}
donor = {int(t):{k:values['bay_control_'+k][i][...,used] for k in keys} for i,t in enumerate(times)}
before = old.match_bay_crossings(p,m,data,donor,times)
after = coast.match_bay_crossings(p,m,data,donor,times)
checks = {}
for k in keys:
    aa = np.stack([after['data'][int(t)][k] for t in times])
    bb = np.stack([before['data'][int(t)][k] for t in times])
    cc = values['coast_E1_'+k]
    checks[k] = dict(shape=list(aa.shape), frozen_wrapper_exact=bool(np.array_equal(aa,bb)),
                     scored_arrays_exact=bool(np.array_equal(aa,cc)),
                     maximum_difference=float(np.max(np.abs(aa.astype(float)-cc))))
    assert checks[k]['frozen_wrapper_exact'] and checks[k]['scored_arrays_exact'], checks[k]
for k in ['target','after','noaa','donor_times','donor_edge_discharge']:
    assert np.array_equal(before[k],after[k]), k
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
print(json.dumps(dict(passed=True, hours=len(times), edge_count=len(m.join), fields=checks,
                     support=after['support'], method=after['method'],
                     sources={str(p):sha(p) for p in [Path(__file__),source,Path(coast.__file__),folder/'series.npz']},
                     scope='Same frozen inputs through the production wrapper; exact E1 arrays and ledgers retained. Production main separately exercises this function in tests. Not a new forcing or deployment replay.'),indent=2))
