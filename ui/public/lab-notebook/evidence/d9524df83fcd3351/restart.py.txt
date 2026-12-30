"""Initialize from past thermometer data. No observation after issue enters the runner."""
import hashlib
import json
from pathlib import Path
import sqlite3
import sys

import numpy as np

from memory import ARCHIVE, SITES, digest, donor, readings, pass_water, read_case, snapshot
from network import adjust, anchors_for, connections


def run(work, database, dest, key):
    if digest(database) != ARCHIVE:
        raise ValueError('verification archive changed')
    case = read_case(work, key)
    ref, cache, cfg, data, grid, water, _, clock = case
    origin = data['issue']
    ix = int(np.searchsorted(clock, origin))
    assert clock[ix] == origin and ix % 3 == 0
    budget, updates = {}, {}
    past, control, budget['warm'] = pass_water(case, 1, ix)
    future, _, budget['base'] = pass_water(case, ix, len(clock)-1, snapshot(control))
    sha = hashlib.sha256(np.concatenate((past, future[1:])).astype('<f4').tobytes()).hexdigest()
    assert sha == ref['heat_sha256']
    print(key, 'control reproduced', flush=True)
    sites = {s['site']:grid.channel_ids.index(s['channel']) for s in cfg['temp_checks']}
    assert set(sites) == set(SITES)
    db = sqlite3.connect(database.resolve().as_uri() + '?mode=ro&immutable=1', uri=True)
    donors = {}
    for site, column in sites.items():
        prior = readings(db, site, origin-25*3600, origin)
        assert all(t <= origin for t in prior)
        donors[site] = donor(prior, origin, past[:, column])
    db.close()
    adj = connections(grid.net, water, ix)
    isolated = adj.copy()
    isolated.data.fill(0.)
    isolated.eliminate_zeros()
    anchors = anchors_for(sites, donors, ())
    cols = [sites[n] for n in SITES]
    predictions = {'base':future[1:,cols].copy()}
    for mode in ('E','D','local'):
        state, info = adjust(grid.net, control, isolated if mode == 'local' else adj,
                             anchors, 'E' if mode == 'local' else mode)
        updates[mode] = info
        predictions[mode] = predictions['base'].copy()
        if state is not None:
            if mode == 'local':
                remote = ~np.isin(grid.net.channel_of,[a[0] for a in anchors])
                np.testing.assert_array_equal(state.c[remote], control.c[remote])
            values, _, budget[mode] = pass_water(case, ix, len(clock)-1, state)
            predictions[mode] = values[1:,cols]
        print(key, mode, len(anchors), info.get('skipped', 'solved'), flush=True)
    meta = dict(issue=origin, end=int(clock[-1]), budgets=budget, donors=donors,
                updates=updates, water=cache, control_hash=sha)
    np.savez(dest/(key+'.npz'), times=clock[ix+3::3], sites=SITES, **predictions)
    (dest/(key+'.json')).write_text(json.dumps(meta,indent=2,allow_nan=False)+'\n')


if __name__ == '__main__':
    run(*map(Path, sys.argv[1:4]), sys.argv[4])
