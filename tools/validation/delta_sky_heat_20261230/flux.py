"""Verify instantaneous surface heat errors, without passing future data to the solver."""
from itertools import permutations
import json
from pathlib import Path
import sqlite3
from statistics import mean
import sys

import numpy as np
from forcing import PIN, FIELDS, digest, weather, read_case, SITES, STEP, oq
from memory import readings, ARCHIVE
from evaluate import WINDOWS
from truth import values, points

MODES = ('A','C','base')
ORDERS = list(permutations(range(4)))


def aggregate(rows):
    assert rows
    n = len(rows)
    result = dict(hours=n, samples=sum(r['samples'] for r in rows))
    for name in MODES:
        result[name] = {k:mean(r[name][k] for r in rows) for k in rows[0][name]}
    return result


def outcome(issues):
    ans = aggregate(list(issues.values()))
    ans['hours'] = sum(v['hours'] for v in issues.values())
    for name in MODES:
        q = ans[name]
        k = min(FIELDS,key=q.get)
        agree = sum(v[name][k]<0 for v in issues.values())
        q.update(lowest=k, negative_starts=agree)
    return ans


def verify(states, times, water, scalars, issue):
    rows = [dict(samples=int(np.isfinite(t).sum())) for t in water]
    ref = states['measured']
    for mode in MODES:
        first,second = states[mode]
        heat = {}
        for mask in range(16):
            a,b = first.copy(),second.copy()
            for bit,k in enumerate(FIELDS):
                if mask & (1<<bit):
                    a[k] = b[k] = ref[k]
            if mode=='A':
                op = oq.surface_exchange.Atmosphere(a,times,scalars)
            else:
                op = oq.surface_exchange.MissingWeather(a,b,times,scalars,issue)
            heat[mask] = np.array([op.flux(i,t) for i,t in enumerate(water)])
        delta = heat[0]-heat[15]
        terms = {k:np.zeros_like(delta) for k in FIELDS}
        for order in ORDERS:
            mask = 0
            for bit in order:
                nxt = mask | (1<<bit)
                terms[FIELDS[bit]] += (heat[mask]-heat[nxt])/len(ORDERS)
                mask = nxt
        np.testing.assert_allclose(sum(terms.values()),delta,atol=1e-6,rtol=0.)
        for i,row in enumerate(rows):
            row[mode] = dict(signed=float(np.nanmean(delta[i])),absolute=float(np.nanmean(abs(delta[i]))),
                             **{k:float(np.nanmean(v[i])) for k,v in terms.items()})
    result = aggregate(rows)
    return result


def examine(key,db,work,sky):
    _,_,cfg,data,_,_,_,clock = read_case(work,key)
    origin = data['issue']
    full,last = weather(data,sky)
    end = min(int(clock[-1]),origin+last)
    targets = [p['t'] for p in sky['points'] if (p['t']-sky['cycle'])%21600==0 and p['t']<=end]
    stations = cfg['temperature']['stations']
    observed = {k:[values(db,s,k,origin,end) for s in stations] for k in FIELDS}
    gauges = [readings(db,s,origin+1,end) for s in SITES]
    counts = dict(targets=len(targets),not_enough_water=0,not_enough_air=0)
    selections = {'two':[], 'three_same':[]}
    for t in targets:
        assert origin<t<=end and (t-data['start'])%STEP==0
        temp = [g[t][0] if t in g else np.nan for g in gauges]
        if np.isfinite(temp).sum()<2:
            counts['not_enough_water'] += 1
            continue
        obs = {k:{i:mean(x) for i,raw in enumerate(observed[k]) if (x:=points(raw,t))} for k in FIELDS}
        if min(map(len,obs.values()))<2:
            counts['not_enough_air'] += 1
            continue
        selections['two'].append((t,temp,{k:mean(v.values()) for k,v in obs.items()}))
        common = set.intersection(*(set(v) for v in obs.values()))
        if len(common)>=3:
            selections['three_same'].append((t,temp,{k:mean(v[i] for i in sorted(common)) for k,v in obs.items()}))
    report = dict(coverage=counts)
    for label,rows in selections.items():
        assert rows
        times,water,series = zip(*rows)
        times = np.asarray(times)
        pos = (times-data['start'])//STEP
        def sample(y):
            return np.asarray(y)[pos]
        measured = {k:np.array([r[k] for r in series]) for k in FIELDS}
        local = {k:sample(v) for k,v in data['weather'].items()}
        weekly = oq.weekly_weather(data,sample)
        assert weekly is not None
        predicted = {k:sample(v) for k,v in full['weather'].items()}
        states = dict(A=(predicted,predicted), C=(predicted,predicted),
                      base=(local,weekly),measured=measured)
        report[label] = verify(states,times,np.asarray(water),cfg['temperature']['scalars'],origin)
        counts[label+'_dew_above_air'] = int(np.sum(predicted['dew_point']>predicted['air_temperature']))
    return report


def run(work,driver,archive):
    assert digest(driver)==PIN and digest(archive)==ARCHIVE
    source = json.loads(driver.read_bytes())
    db = sqlite3.connect(archive.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
    cases = {k:examine(k,db,work,source[k]) for k in WINDOWS}
    db.close()
    total = {label:outcome({k:v[label] for k,v in cases.items()}) for label in ('two','three_same')}
    factors = [v[name] for v in total.values() for name in ('A','C')]
    shared = len({q['lowest'] for q in factors})==1 and min(q['negative_starts'] for q in factors)>=5
    return dict(units='W/m2',common=factors[0]['lowest'] if shared else None,overall=total,issues=cases)


if __name__ == '__main__':
    print(json.dumps(run(*map(Path,sys.argv[1:])),allow_nan=False,indent=2))
