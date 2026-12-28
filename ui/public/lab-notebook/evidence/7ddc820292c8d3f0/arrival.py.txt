"""Propagate a pre-issue observation by measured cell location and real transport."""
import json
from pathlib import Path
import pickle
import sys
import numpy as np

from warm import HERE, load, qd, driver, means, dump, sha
from replay import setup, stations, salt_restart, water_check
from extract import pair_guide

SENSOR = 'Holland Cut near Bethel Island'


def run(case):
    state = load(case)
    water, src, grid, issue, last, tr, clock, given, held, prior, records = state
    info = json.loads(Path(case+'-warm.json').read_bytes())
    receipt = json.loads(Path(case+'-pre.json').read_bytes())
    assert receipt['obs'] == driver.array_digest(records)
    path = Path(case+'-pre.cache')
    assert path.resolve().parent == Path.cwd() and sha(path) == receipt['cache']
    with path.open('rb') as stream:
        early = pickle.load(stream)
    assert driver.state_digest(early) == receipt['pre']
    assert driver.state_digest(tr) == receipt['original']
    water_check(water,info)
    pos = [name for name, *_ in given].index(SENSOR)
    name,j,x = given[pos]
    assert grid.channel_ids[j] == 117 and 0 < x < grid.net.length[j]
    begin = issue-300
    dates = clock[begin:issue+1]
    values = records[:,pos]
    gauge = [(int(t), float(y)) for t,y in zip(dates, values) if np.isfinite(y) and y > 0]
    report = salt_restart.innovation(dates, prior[:,j], gauge)
    k = int(grid.net.first[j] + int(x * grid.net.n[j] / grid.net.length[j]))
    amounts = []
    start = early.mass()
    result = dict(pre=receipt, input=report, channel=117, cell=k, x=float(x), issue=int(clock[issue]))
    path = HERE/(case+'-arrival.npz')
    assert not path.exists()
    prior = np.full_like(prior,np.nan)
    prior[0] = means(early)

    def observe(r, tr, *_):
        assert begin < r <= issue
        y = values[r-begin]
        if 'difference' in report and tr.v[k] > 0 and np.isfinite(y) and y > 0:
            before = tr.mass()
            current = float(tr.c[k])
            assert current == tr.at(j,x,operator='channel_cell')
            z = float(np.clip(y,current/3,3*current))
            amount = (z-current)*float(tr.v[k])
            tr.c[k] = z
            tr.added += amount
            assert abs(tr.mass()-before-amount) < 1.e-10*before
            amounts.append((int(clock[r]),float(y),current,z,amount))
        assert np.isfinite(tr.c).all() and tr.c.min() >= 0
        prior[r-begin] = means(tr)

    _,_,tr,book = qd.run(water,src,grid,begin,issue,[],every=301,start=early,tally=observe)
    assert np.isfinite(prior).all()
    assert abs(sum(row[-1] for row in amounts) - book.get('assimilated',0.)) < 1.e-10*start
    assert abs(book['unaccounted']) < 1.e-6*start
    result.update(tracer_start=book, n=len(amounts))
    trial = (water,src,grid,issue,last,tr,clock,given,held,prior,records)
    result['start'] = setup(case,'river',trial,False)
    obs = stations('river', case, grid, given, held) + [given[pos]]


    def execute(start):
        low = [float(start.c.min())]

        def monitor(i, t, *_):
            assert np.isfinite(t.c).all()
            low[0] = min(low[0],float(t.c.min()))

        rr,y,_,check = qd.run(water,src,grid,issue,last,obs,every=3,start=start,tally=monitor)
        assert low[0] >= 0 and np.isfinite(y).all()
        assert abs(check['unaccounted']) < 1.e-6*check['mass_start']
        check['minimum'] = low[0]
        return clock[rr], y, check

    t,y,result['budget'] = execute(tr)
    baseline = setup(case,'river',state,False)
    assert baseline['supported'] == result['start']['supported']
    other, control, result['reference'] = execute(state[5])
    np.testing.assert_array_equal(t,other)
    with np.load(HERE/(case+'-river.npz'),allow_pickle=False) as f:
        np.testing.assert_array_equal(f['t'],t)
        np.testing.assert_array_equal(f['control'],control[:,:-1])
    with np.load(case+'-truth.npz',allow_pickle=False) as f:
        actual,options = pair_guide(f['time'],f['values'][:,pos],clock[issue],t)
    water_check(water, info)
    np.savez_compressed(path, t=t, arrival=y, reference=control[:,-1], hol=actual, options=options,
                        insertions=np.array(amounts,dtype=float).reshape(-1,5))
    result['sha256'] = sha(path)
    dump(path.with_suffix('.json'), result)
    print(case, report, result['n'], 'OH4+VCU',baseline['supported'])


if __name__ == '__main__':
    run(sys.argv[1])

