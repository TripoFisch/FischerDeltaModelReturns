"""Separate departure from a uniform tracer from the effects of independent limiting."""
from functools import partial
import json
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np
import trace_heat as tags

METHODS = ('tvd-van-leer','tvd-van-leer-inner','upwind')
ISSUE = '09-18'


def uniform(run,water,src,g,*args,**kw):
    assert args[-1]==1.
    fixed = tags.oq.qd.Sources({k:np.ones_like(v) for k,v in src.conc.items()},
                              {k:np.ones_like(v) for k,v in src.boundary.items()},src.names)
    return run(water,fixed,g,*args,**kw)


def assess(delta,columns,g,times):
    m = abs(delta)
    i,j = np.unravel_index(m.argmax(),m.shape)
    return dict(peak=float(m[i,j]),signed=float(delta[i,j]),channel=int(g.channel_ids[j]),
                utc=int(times[i]),gauge_max=float(m[:,columns].max()),
                quarters_above_one_percent=int((m.max(1)>.01).sum()),
                channels_above_one_percent=int((m.max(0)>.01).sum()),
                mean_absolute=float(m.mean()))


def study(work,extra,control):
    case = tags.load(ISSUE,work,extra)
    _,sha,cfg,data,g,_,_,clock = case
    times = clock[(clock>data['issue'])&(clock%tags.STEP==0)]
    at = int(np.searchsorted(clock,data['issue']))
    assert len(times)==14*96 and clock[at]==data['issue']
    by_site = {q['site']:g.channel_ids.index(q['channel']) for q in cfg['temp_checks']}
    columns = [by_site[s] for s in tags.SITES]
    standard = json.loads((control/(ISSUE+'.json')).read_bytes())
    assert sha==standard['water']
    with np.load(control/(ISSUE+'.npz')) as z:
        np.testing.assert_array_equal(times,z['times'])
        np.testing.assert_array_equal(tags.SITES,z['sites'])
        expected = {m:z[m] for m in tags.TAGS}
    result = dict(key=ISSUE,water=sha,rows=len(times),channels=len(g.channel_ids),runs={})
    for method in METHODS:
        run = partial(tags.oq.qd.run,scheme=method)
        records = {}
        total = np.zeros((len(times),len(g.channel_ids)))
        for mode in tags.TAGS:
            with patch.object(tags.oq.qd,'run',run):
                y,r = tags.passive(case,mode,at,times,columns)
            if method==METHODS[0]:
                np.testing.assert_array_equal(y[:,columns],expected[mode])
                assert r==standard['supply'][mode]
            r['gauge_departure_from_default'] = float(np.max(abs(y[:,columns]-expected[mode])))
            records[mode]=r
            total+=y
            print(method,mode,flush=True)
        with patch.object(tags.oq.qd,'run',partial(uniform,run)):
            one,records['uniform'] = tags.passive(case,'initial',at,times,columns)
        records['uniform']['inputs'] = len(g.qext_names)
        result['runs'][method] = dict(ledgers=records,partition=assess(total-1,columns,g,times),
                                       constant=assess(one-1,columns,g,times),
                                       nonadditive=assess(total-one,columns,g,times))
    sizes = [r['nonadditive']['peak'] for r in result['runs'].values()]
    result['nonlinear_supported'] = sizes[2]<1.e-6 and sizes[0]>10*sizes[2]
    result['interior_below_percent'] = result['runs'][METHODS[1]]['partition']['peak']<=.01
    return result


if __name__=='__main__':
    out = study(*map(Path,sys.argv[1:4]))
    Path(sys.argv[4]).write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
