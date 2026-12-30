"""Retrospective input attribution. No validation water readings in the integration."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np
from fdmr_plugins.river_routing.heat import vapour_mmhg as vap
from forcing import PIN, digest, inputs, weather, read_case, SITES, STEP, DAY, oq
import pairing

MODES = ('base','A','C','H','W','HW','N')
DAILY = DAY//STEP


def deficit(packet, sky):
    """Impose changes in forecast evaporative demand on the previous local day."""
    ix = (packet['issue']-packet['start'])//STEP
    fields = packet['weather']
    for key in ('air_temperature','dew_point','wind_speed'):
        info = packet['weather_support'][key]
        assert info['age_steps'] <= 1 and info['week_samples'] >= 7*DAILY-1
    def prior(name):
        return np.array(fields[name][ix+1-DAILY:ix+1])
    def future(name):
        return np.array(fields[name][ix+1:])
    def native(name):
        return np.interp(steps,times,[p[name] for p in sky['points']])
    times = [p['t']-packet['issue'] for p in sky['points']]
    air = future('air_temperature')
    steps = STEP*np.arange(1,len(air)+1)
    valid = int(np.count_nonzero(steps<=times[-1]))
    local = np.maximum(0.,vap(prior('air_temperature'))-vap(prior('dew_point')))
    native_vpd = np.maximum(0.,vap(native('air_temperature'))-vap(native('dew_point')))
    phase = np.arange(len(air))%DAILY
    demand = local[phase] + native_vpd - native_vpd[phase]
    np.testing.assert_allclose(demand[:DAILY],local,atol=1e-12)
    target = vap(air) - np.maximum(demand,0.)
    # Bound dry air by the driest dew point in the two available input series.
    floor = vap(min(prior('dew_point').min(),native('dew_point').min()))
    limited = np.minimum(vap(air),np.maximum(target,floor))
    log = np.log(limited/4.596)
    dew = 237.3*log/(17.27-log)
    np.testing.assert_allclose(vap(dew),limited,atol=1e-12)
    assert np.max(dew-air)<1.e-9
    wind = native('wind_speed')
    scaled = np.zeros_like(wind)
    ratios = []
    for i in range(0,valid,DAILY):
        n = min(valid-i,DAILY)
        ratio = float(np.linalg.norm(wind[i:i+n])/np.linalg.norm(wind[:n]))
        assert np.isfinite(ratio)
        ratios.append(ratio)
        scaled[i:i+n] = prior('wind_speed')[:n]*ratio
    scaled[valid:] = scaled[valid-1]
    np.testing.assert_allclose(scaled[:DAILY],prior('wind_speed'),atol=1e-12)
    fields['dew_point'][ix+1:] = np.minimum(dew,air).tolist()
    fields['wind_speed'][ix+1:] = scaled.tolist()
    return dict(wind_rms_ratios=ratios, dew_min=float(dew.min()), wind_max=float(scaled.max()),
                dry_floor=int((target[:valid]<floor).sum()), saturated=int((demand[:valid]<0).sum()),
                steps=valid)


def simulate(key,work,driver,control,dest):
    assert digest(driver)==PIN
    sky = json.loads(driver.read_bytes())[key]
    case = read_case(work,key)
    ref, cache, cfg, data, g, w, geom, clock = case
    issue = data['issue']
    ix = (issue-data['start'])//STEP
    assert all(len(set(row[ix+1:]))==1 for row in data['weather'].values())
    full,horizon = weather(data,sky)
    times = clock[clock%STEP==0]
    keep = times>issue
    meta = json.loads((control/(key+'.json')).read_bytes())
    assert meta['water']==cache and meta['full_h']*3600==horizon and meta['issue']==issue
    with np.load(control/(key+'.npz')) as f:
        np.testing.assert_array_equal(f['times'],times[keep])
        np.testing.assert_array_equal(f['sites'],SITES)
        values = {m:f[m] for m in ('base','A','C')}
    by_site = {s['site']:g.channel_ids.index(s['channel']) for s in cfg['temp_checks']}
    columns = [by_site[s] for s in SITES]
    meta['trial'] = {}
    for m in ('C','H','W','HW','N'):
        packet = deepcopy(full)
        diag = {}
        if m=='N':
            diag = deficit(packet,sky)
        fields = packet['weather']
        if 'H' in m:
            dew = np.array(data['weather']['dew_point'][ix+1:])
            air = np.array(fields['air_temperature'][ix+1:])
            fields['dew_point'][ix+1:] = np.minimum(dew,air).tolist()
            diag['dew_clipped'] = int(np.count_nonzero(dew>air))
        if 'W' in m:
            fields['wind_speed'][ix+1:] = data['weather']['wind_speed'][ix+1:]
        for k,v in fields.items():
            assert v[:ix+1]==data['weather'][k][:ix+1]
        layer,budget = oq.carry('temperature',g,w,times,geom,inputs(case,packet,'C'),first=1)
        assert budget['relative_error']<1e-7
        sha = hashlib.sha256(layer.channels.astype('<f4').tobytes()).hexdigest()
        if m=='C':
            assert sha==meta['thermal']['C']['digest']
            np.testing.assert_array_equal(layer.channels[keep][:,columns],values[m])
            warm = layer.channels[~keep].copy()
        else:
            np.testing.assert_array_equal(layer.channels[~keep],warm)
            values[m] = layer.channels[keep][:,columns]
        meta['trial'][m] = dict(digest=sha,budget=budget,diagnostics=diag)
        print(key,m,budget['relative_error'],flush=True)
    np.savez(dest/(key+'.npz'),times=times[keep],sites=SITES,**values)
    (dest/(key+'.json')).write_text(json.dumps(meta,indent=2,allow_nan=False)+'\n')


def verify(dest,database):
    with patch.object(pairing,'MODES',MODES):
        r = pairing.summary(dest,database)
    for name in ('base','C'):
        lead = r['lead']
        cases = lead['all']['starts']
        gains = [v[name]-v['N'] for v in cases.values()]
        wins = sum(g>0 for g in gains)
        site = max(v['N']/v[name] for v in r['stations'].values())
        period = max(v['equal']['N']/v['equal'][name] for v in lead.values())
        stable = all(sum(gains)>v for v in gains)
        r['checks']['N_vs_'+name] = dict(wins=wins,stable=stable,worst_site=site,worst_lead=period,
            passed=sum(gains)>0 and wins>=4 and stable and max(site,period)<=1.05)
    signed = {}
    for k,case in r['issues'].items():
        observations = case['metrics']['all']
        signed[k] = {m:float(np.mean([v[m]['bias'] for v in observations.values()])) for m in MODES}
    mean = {m:float(np.mean([s[m] for s in signed.values()])) for m in MODES}
    r['attribution'] = dict(bias=signed,mean=mean,humidity=mean['H']-mean['C'],wind=mean['W']-mean['C'],
                             interaction=mean['HW']-mean['H']-mean['W']+mean['C'])
    return r


if __name__=='__main__':
    if sys.argv[1]=='verify':
        print(json.dumps(verify(*map(Path,sys.argv[2:])),allow_nan=False,indent=2))
    else:
        simulate(sys.argv[1],*map(Path,sys.argv[2:]))
