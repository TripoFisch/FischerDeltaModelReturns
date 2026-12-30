"""Sensitivity analysis at fixed forecast inputs. No observation is edited in storage."""
import json
from pathlib import Path
import sqlite3
import sys

import numpy as np
from fdmr_runner import delta
from memory import SITES, ARCHIVE, digest, readings
from switch import U, MODES
from trace_heat import KEYS


def rmse(x):
    return float(np.sqrt(np.mean(x*x)))


def compare(archive,db):
    assert digest(db)==ARCHIVE
    station_inputs = {r['site'] for r in delta.load(Path('regions/sf-bay-delta'))['temperature']['water']}
    assert not set(SITES).intersection(station_inputs)
    assert 'base' in MODES and 'L' in MODES
    original = json.loads((U/'local.json').read_bytes())['issues']
    original.update(json.loads((U/'transfer.json').read_bytes())['extra']['issues'])
    reader = sqlite3.connect(db.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
    grid = np.arange(-50,51)/100.
    methods = ('base','L','hold')
    scores,counts = {},{}
    curves = {s:{n:np.zeros(len(grid)) for n in methods} for s in SITES}
    revised = 0
    largest = 0.
    late = 0
    inputs = 0
    dated = {}
    for k in KEYS:
        issue = original[k]
        origin = issue['meta']['issue']
        end = int(origin+issue['meta']['supported_h']*3600)
        folder = archive/('transfer' if k=='09-18' else 'coastal')
        with np.load(folder/(k+'.npz')) as f:
            assert list(f['sites'])==list(SITES)
            t = f['times']
            nsites = sum('hold' in r for r in issue['metrics']['all'].values())
            dated[k] = {}
            for j,s in enumerate(SITES):
                r = issue['metrics']['all'].get(s,{})
                if 'hold' not in r:
                    continue
                readings_by_time = readings(reader,s,origin-25*3600,end)
                last = max(a for a in readings_by_time if a<=origin)
                prior,fetched = readings_by_time[last]
                late += int(fetched is None or fetched<=0 or fetched>origin)
                inputs += 1
                target = sorted(a for a in readings_by_time if origin<a<=end)
                y = np.array([readings_by_time[a][0] for a in target])
                idx = np.searchsorted(t,target)
                np.testing.assert_array_equal(t[idx],target)
                assert len(idx)==r['hold']['n']
                forecasts = dict(base=f['base'][:,j].astype(float),L=f['L'][:,j].astype(float),
                                 hold=np.full(len(t),prior))
                w = 1./(len(KEYS)*nsites)
                dated[k][s] = {}
                def score(label,i,obs):
                    counts[label] = counts.get(label,0)+len(i)
                    outputs = scores.setdefault(label,dict.fromkeys(methods,0.))
                    dated[k][s][label] = {}
                    for mode,z in forecasts.items():
                        err = z[i]-obs
                        value = rmse(err)
                        outputs[mode] += w*value
                        dated[k][s][label][mode] = value
                        if label=='exact':
                            np.testing.assert_allclose(value,r[mode]['rmse'],atol=1.e-10,rtol=0)
                            if mode=='hold':
                                curves[s][mode] += w*value
                            else:
                                mse = np.mean(err*err)-2*grid*np.mean(err)+grid**2
                                curves[s][mode] += w*np.sqrt(np.maximum(0.,mse))
                score('exact',idx,y)
                ok = (idx>0)&(t[idx]<end)&(idx+1<len(t))
                for shift in (-1,0,1):
                    score('model_step_'+str(shift),idx[ok]+shift,y[ok])
                median = y.copy()
                valid = np.flatnonzero((np.diff(idx)[:-1]==1)&(np.diff(idx)[1:]==1))+1
                median[valid] = np.median(np.stack([y[valid-1],y[valid],y[valid+1]]),axis=0)
                revised += int(np.count_nonzero(y!=median))
                largest = max(largest,float(np.max(abs(y-median))))
                score('median',idx,median)
                peak = np.argmax(abs(forecasts['L'][idx]-y))
                score('drop_peak_L',np.delete(idx,peak),np.delete(y,peak))
    reader.close()
    assert inputs>0
    def relation(a,b):
        per_station = np.array([curves[s][a]-curves[s][b] for s in SITES])
        change = per_station.sum(axis=0)
        nominal = scores['exact'][a]-scores['exact'][b]
        np.testing.assert_allclose(change[50],nominal,atol=1.e-12)
        opposite = grid[nominal*change<0.]
        shared = [float(d) for d in opposite if abs(d)==min(abs(opposite))]
        return dict(reference=nominal,nearest_reversal=shared,
                    common_range=[float(change.min()),float(change.max())],
                    independent_range=[float(per_station.min(axis=1).sum()),float(per_station.max(axis=1).sum())],
                    stable=bool(np.all(nominal*change[abs(grid)<=.1]>0.) and
                                all(nominal*(v[a]-v[b])>0 for v in scores.values())))
    return dict(samples=counts,score=scores,replacements=revised,maximum=largest,
                prior_readings=inputs,availability_unconfirmed=late,
                L_minus_hold=relation('L','hold'),L_minus_base=relation('L','base'),
                by_start=dated)


if __name__=='__main__':
    print(json.dumps(compare(*map(Path,sys.argv[1:])),allow_nan=False,indent=2))
