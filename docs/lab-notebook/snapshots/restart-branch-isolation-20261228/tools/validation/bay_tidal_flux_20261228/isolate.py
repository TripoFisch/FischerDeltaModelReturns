"""Measure sibling interference on the actual November restart and two small loops."""
from copy import deepcopy
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
import json
import sys
import numpy as np

from replay import setup, stations, water_check
from warm import ROOT, HERE, load, qd, sha, dump, driver

sys.path.insert(0, str(ROOT/'python/tests'))
from test_transport_branch_snapshot import crossing, reversing_loop


def method(when):
    path = HERE / ('snapshot_' + when + '.txt')
    assert sha(path) == {'before': '9f30238249e4aef0d0e175d549db5ca89634d1dfd34546e29aafd60d70dc8201',
                         'after': 'ba18ad1768b590644734f6afa570bc4516de9aaea07c8dc2103df06b7fb023f4'}[when]
    name = 'fdmr_plugins.transport.check_' + when
    loader = SourceFileLoader(name, str(path))
    mod = module_from_spec(spec_from_loader(name, loader))
    sys.modules[name] = mod
    loader.exec_module(mod)
    return mod.snapshot


def maximum(x, y):
    return float(np.max(np.abs(x-y)))


def miniature(clone):
    parent, water = reversing_loop()
    original = deepcopy(parent)
    a, b = clone(parent), clone(parent)
    for w in water:
        a.step(w)
    shift = maximum(parent.tidal_return.edge, original.tidal_return.edge)
    unused = maximum(b.tidal_return.edge, original.tidal_return.edge)
    mass = max(abs(t.mass()-original.mass()) for t in (a, b, parent))
    for w in water:
        b.step(w)
        original.step(w)
    assert maximum(a.c, original.c) == 0.
    trunk, w = crossing()
    child = clone(trunk)
    child.step(w)
    return dict(parent_ec_shift=shift, unused_ec_shift=unused, repeated_ec=maximum(b.c, original.c),
                child_seconds=child.split.seconds, parent_seconds=trunk.split.seconds,
                parent_shifted=float(trunk.split.shifted), max_abs_mass_change=mass)


def archived(clone, case):
    state = load(case)
    w, src, g, issue, last, parent, clock, given, held, *_ = state
    warm = json.loads(Path(case+'-warm.json').read_bytes())
    setup(case, 'marsh', state, False)
    points = stations('marsh', case, g, given, held)
    initial = driver.state_digest(parent)
    teacher = deepcopy(parent)
    children = (teacher, clone(parent), clone(parent))
    y = []
    checks = []
    cells = []
    for n, tr in enumerate(children):
        _, predicted, _, check = qd.run(w, src, g, issue, issue+300, points, every=3, start=tr)
        assert predicted.shape == (100, len(points)) and np.isfinite(predicted).all()
        assert abs(check['unaccounted']) < 1.e-6 * check['mass_start']
        if n == 1:
            assert driver.state_digest(parent) == initial
            drift = maximum(parent.tidal_return.edge, saved)
            sibling = maximum(children[2].tidal_return.edge, saved)
        if n == 0:
            saved = parent.tidal_return.edge.copy()
        y.append(predicted)
        cells.append(tr.c.copy())
        checks.append(check)
    water_check(w, warm)
    assert maximum(y[0], y[1]) == maximum(cells[0], cells[1]) == 0
    return dict(parent_ec_shift=drift, unused_ec_shift=sibling, repeat_cell_ec=maximum(cells[0], cells[2]),
                repeat_first_ec=maximum(y[0][:,0], y[2][:,0]),
                repeat_second_ec=maximum(y[0][:,1], y[2][:,1]),
                reference_ec_sha256=driver.array_digest(y[0]), residual=[c['unaccounted']/c['mass_start'] for c in checks])


if __name__ == '__main__':
    out = {}
    for when in ('before', 'after'):
        clone = method(when)
        out[when] = dict(loop=miniature(clone), nov19=archived(clone, 'nov19'))
        print(when, out[when])
    assert out['before']['loop']['parent_seconds'] > 0 and out['before']['loop']['repeated_ec'] > 0.
    assert out['before']['nov19']['reference_ec_sha256'] == out['after']['nov19']['reference_ec_sha256']
    assert out['after']['loop']['parent_seconds'] == 0.
    for report in out['after'].values():
        assert all(x == 0 for k, x in report.items() if k.startswith(('repeat', 'parent_', 'unused_')))
    dump(Path('isolation.json'), out)

