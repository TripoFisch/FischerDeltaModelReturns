"""Recompute the channel mean and sample the same solved cells at configured gauges."""
import hashlib
import json
from pathlib import Path
import pickle
import sys

import numpy as np

from fdmr_plugins.dsm2 import operated_quality as oq
from fdmr_plugins.transport.observation import channel_location
from fdmr_runner import delta


def inputs(work, base):
    # Never load an untrusted pickle. Build in private scratch with the previous water.py.
    with (work / 'network.pickle').open('rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
        if 'Private cache ' + digest not in (work / 'water.log').read_text():
            raise ValueError('cache identity mismatch')
        f.seek(0)
        g, w, channels, z = pickle.load(f)
    data = (base / oq.INPUT).read_bytes()
    receipt = json.loads(Path('tools/validation/delta_heat_mud_20261230/results.json').read_bytes())
    assert hashlib.sha256(data).hexdigest() == receipt['inputs']['input_sha256']
    assert json.loads((work / 'channels.json').read_bytes()) == json.loads(json.dumps(g.channel_ids, default=int))
    return g, w, oq.surface_exchange.sections(channels, z, w), json.loads(data)


def locations(g, cfg, field):
    result = {}
    for check in cfg['temp_checks' if field == 'temperature' else 'sediment_checks']:
        k = g.channel_ids.index(check['channel'])
        _, x = channel_location(g.net, k, .3048 * check['distance'], 'channel_cell')
        n, a = int(g.net.n[k]), int(g.net.first[k])
        length = float(g.net.length[k])
        f = min(n - 1., max(0., x * n / length - .5))
        left = int(f)
        result[check['site']] = dict(channel=check['channel'], index=k, meters=x, length_m=length,
                                     n=n, cell=a + min(n-1, int(x * n / length)), left=a + left,
                                     right=a + min(n-1, left+1), fraction=f-left)
    return result


def collect(work, base, field):
    cfg = delta.load(Path('regions/sf-bay-delta'))
    g, water, geom, data = inputs(work, base)
    clock = oq.clock_of(g, water)
    times = clock[(clock % oq.STEP == 0) | (clock == clock[0])]
    spots = locations(g, cfg, field)
    source, initial, surface = oq.forcing(data, cfg, field, g, clock)
    found = np.full((len(times), len(spots), 2), initial)
    rows = dict(zip(np.searchsorted(clock, times), range(len(times))))
    step = surface.step

    def watch(r, tr, *args):
        step(r, tr, *args)
        if r in rows:
            for j, p in enumerate(spots.values()):
                a, b = tr.c[p['left']], tr.c[p['right']]
                found[rows[r], j] = tr.c[p['cell']], a + (b-a)*p['fraction']

    surface.step = watch
    layer, budget = oq.carry(field, g, water, times, geom, (source, initial, surface), first=1)
    with np.load(base / (field+'.npz')) as prior:
        for key in ('channels','pools'):
            np.testing.assert_array_equal(getattr(layer, key), prior[key])
        np.testing.assert_array_equal(times, prior['times'])
    print(json.dumps(dict(field=field, locations=spots, identical=True, budget=budget), indent=2))
    np.savez(work/(field+'-stations.npz'), times=times, sites=list(spots),
             mean=layer.channels[:, [p['index'] for p in spots.values()]],
             cell=found[:, :, 0], linear=found[:, :, 1])


if __name__ == '__main__':
    collect(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
