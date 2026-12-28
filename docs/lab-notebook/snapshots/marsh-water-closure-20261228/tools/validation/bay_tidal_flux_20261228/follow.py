"""Use identical observation pairs, guard rules and lead bands across the follow-ups."""
import json
import sys
import numpy as np
from score import HERE, BANDS, LIMIT, pairs, scores, sha, write, metric


def follow(name):
    area = 'river' if name == 'arrival' else 'marsh'
    primaries = ['Old R at Bacon Island'] if area == 'river' else ['FFFC1','RYEC1']
    pooled = {key:[] for key in primaries}
    decisions = []
    comparison = {}
    flags = {key:0 for key in ('control','tight')}
    for warm,runs,f in pairs(area):
        case = warm['case']
        path = HERE / (case+'-'+name+'.npz')
        meta = json.loads(path.with_suffix('.json').read_bytes())
        assert sha(path) == meta['sha256']
        with np.load(path, allow_pickle=False) as a:
            data = dict(a)
        assert np.array_equal(data['t'], f['t'])
        stations = list(runs['control']['stations'])
        budget = meta['budget']
        assert abs(budget['unaccounted']) < 1.e-6*budget['mass_start']
        age = (f['t']-warm['origin'])/3600
        record = comparison[case] = dict(scores={})
        if name == 'arrival':
            stations.append('Holland Cut near Bethel Island')
            f['control'] = np.column_stack([f['control'],data['reference']])
            f['actual'] = np.column_stack([f['actual'],data['hol']])
            f['baselines'] = np.vstack([f['baselines'],data['options']])
            f[name] = data[name]
            t,y,before,after,m = data['insertions'].T
            assert meta['pre']['original'] == warm['state']
            assert len(t) == meta['n'] and np.all(np.diff(t)>0)
            assert np.all(t>meta['issue']-90000) and np.all(t<=meta['issue'])
            assert np.all((y>0) & (after>=before/3) & (after<=before*3))
            book = meta['tracer_start']
            assert abs(book['unaccounted']) < 1.e-6*book['mass_start']
            assert abs(m.sum()-book.get('assimilated',0.)) < 1.e-10*book['mass_start']
            record.update(insertions=len(t), added=float(m[m>0].sum()), removed=float(-m[m<0].sum()))
            if not len(t):
                assert np.array_equal(f[name],f['control'])
                record['skipped'] = True
                continue
        else:
            f[name] = data['tight']
            assert meta['package'] == warm['package']
            counts = record['flags'] = {}
            for arm in ('control','tight'):
                flags[arm] += meta[arm]['flags']
                bad = [(k+1,j+489) for k,r in enumerate(meta[arm]['blocks'])
                       for j,x in enumerate(r['ppm']) if abs(x) > 1.]
                counts[arm] = [list(pair) for pair in bad]
                if arm == 'tight' and bad:
                    decisions.append([case, 'water imbalance remains'])
                if arm == 'control':
                    assert np.array_equal([r['last_step'] for r in meta[arm]['blocks']],
                                          f['seconds'].cumsum()//300)
                    rate = f['flux'].reshape(len(f['seconds']),2,2,4).sum(2)
                    diff = np.diff(f['inventory'][:,:,0],axis=0)-rate[:,:,0]+rate[:,:,1]
                    np.testing.assert_allclose(diff,[r['signed_m3'] for r in meta[arm]['blocks']],
                                               rtol=0,atol=1.e-5)
            print(case,counts,meta['control']['flags'],meta['tight']['flags'])

        assert np.isfinite(f[name]).all() and f[name].shape == f['control'].shape
        for j,station in enumerate(stations):
            bands = record['scores'][station] = {}
            for a,b in BANDS:
                band = f'{a}-{b}'
                r = scores(['control',name],f,j,(age>a)&(age<=b))
                bands[band] = r
                if not r['eligible']:
                    continue
                old, new = r['control']['rms'], r[name]['rms']
                if new > old*1.05:
                    decisions.append([case,station,band,'harm over 5%'])
                if name == 'arrival' and 'hold' in r and old < r['hold']['rms'] <= new:
                    decisions.append([case,station,band,'lost hold win'])
                if band == '0-336' and station in primaries:
                    if new > old:
                        decisions.append([case,station,'primary loss'])
                    ok = np.isfinite(f['actual'][:,j])
                    pooled[station].append(np.column_stack([f[arm][ok,j]-f['actual'][ok,j]
                                                            for arm in ('control',name)]))
                    print(case,station,r['n'],old,new)

    outcome = {}
    for station,values in pooled.items():
        if len(values)<2:
            decisions.append([station,'too few starts'])
        if not values:
            continue
        err = np.vstack(values)
        old, new = (metric(v) for v in err.T)
        outcome[station] = dict(n=len(err), starts=len(values), control=old, trial=new)
        if new['rms'] >= .95*old['rms']:
            decisions.append([station,'RMS gain too small'])
        if name=='arrival' and new['mae'] >= old['mae']:
            decisions.append([station,'MAE did not improve'])
    if name=='precision' and flags['tight']>=flags['control']:
        decisions.append(['network imbalance did not improve'])
    print(name, outcome, decisions[:5])
    return dict(primaries=outcome,events=comparison,qualified=not decisions,
                network_flags=flags if name=='precision' else None,reasons=decisions)


if __name__ == '__main__':
    for name in ('precision','arrival'):
        if ('--only-'+name in sys.argv) or not any(v.startswith('--only-') for v in sys.argv):
            write(HERE/(name+'-scores.json'),follow(name),'--check' in sys.argv)

