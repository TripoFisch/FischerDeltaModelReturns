"""Check on two independent axes: hydraulic conservation and gauge regressions."""
import json
import sys
import numpy as np
from score import HERE, PRIMARY, BANDS, pairs, sha, scores, write


def run():
    results = {}
    failures = []
    counts = [0,0]
    for area in PRIMARY:
        for warm,runs,f in pairs(area):
            case = warm['case']
            path = HERE / (case+'-adaptive.npz')
            m = json.loads(path.with_suffix('.json').read_bytes())
            assert m['sha256'] == sha(path)
            assert warm['package']==m['package'] and m['original_water']==warm['water']
            with np.load(path,allow_pickle=False) as a:
                np.testing.assert_array_equal(a['t'],f['t'])
                f['updated'] = a[area]
            assert f['updated'].shape==f['control'].shape and np.isfinite(f['updated']).all()
            record = m['forecasts'][area]
            assert record['supported']==runs['control']['supported'] and record['minimum']>=0
            assert record['stations']==runs['control']['stations']
            b = record['budget']
            if abs(b['unaccounted'])>=1.e-6*b['mass_start']:
                failures.append([case,area,'tracer balance'])

            row = results.setdefault(case,{})
            if area=='river':
                old,new = m['control'],m['updated']
                counts[0] += old['flags']
                counts[1] += new['flags']
                if new['flags']:
                    # This is stricter than merely checking for newly flagged channels.
                    failures.append([case,'remaining block flags'])
                if old['steps']['whole_steps_over_ppm'] or new['steps']['whole_steps_over_ppm']:
                    failures.append([case,'unexpected ordinary-step imbalance'])
                for r in new['blocks']:
                    if max(map(abs,r['ppm']))>1.:
                        failures.append([case,'marsh block flag'])
                assert m['differences']['volume']==0 and m['differences']['pool_volume']==0
                row.update(flags=[old['flags'],new['flags']], visits=old['visits'],
                           split_steps=len(m['durations']),
                           forecast_splits=len(old['steps']['divided']))
                print(case, row, old['steps']['whole_max_ppm'], 'after',
                      max((x['peak_ppm'] for x in new['steps']['divided']),default=0.))

            age = (f['t']-warm['origin'])/3600
            table = row[area] = dict(scores={},largest_rms_increase=0.,
                    tracer_fraction=abs(b['unaccounted'])/b['mass_start'])
            for j,s in enumerate(record['stations']):
                bands = table['scores'][s] = {}
                for lo,hi in BANDS:
                    band = f'{lo}-{hi}'
                    r = bands[band] = scores(('control','updated'),f,j,(age>lo)&(age<=hi))
                    if not r['eligible']:
                        continue
                    old,new = r['control']['rms'],r['updated']['rms']
                    if old:
                        table['largest_rms_increase'] = max(table['largest_rms_increase'],new/old-1.)
                    if new > 1.05*old:
                        failures.append([case,s,band,'regression'])
                    if s==PRIMARY[area] and band=='0-336':
                        print(area,s,old,new)
                        if 'hold' in r and old<r['hold']['rms']<=new:
                            failures.append([case,s,band,'lost hold win'])
    if counts[1]>=counts[0]:
        failures.append(['network did not improve'])
    print('total', counts, failures)
    return dict(flags=counts,events=results,failures=failures,qualifies=not failures)


if __name__=='__main__':
    write(HERE/'adaptive-scores.json',run(),'--check' in sys.argv)

