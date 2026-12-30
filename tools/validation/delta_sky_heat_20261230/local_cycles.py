"""Combine local humidity and cloud cycles with a predicted air mass."""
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

MODES = ('base','A','C','L','P','R')
DAILY = DAY//STEP


def revise(full, original, sky, mode):
    packet = deepcopy(full)
    fields = packet['weather']
    cut = (packet['issue']-packet['start'])//STEP + 1
    hours = np.arange(1,len(fields['air_temperature'])-cut+1)*STEP
    targets = [p['t']-sky['origin'] for p in sky['points']]
    weekly = oq.weekly_weather(original,np.asarray)
    assert weekly is not None and cut >= DAILY*7
    air = np.array(fields['air_temperature'][cut:])
    dew = weekly['dew_point'][cut:].copy()
    clouds = weekly['cloud_cover'][cut:].copy()
    def native(name):
        return np.interp(hours,targets,[p[name] for p in sky['points']])
    def change(name):
        trajectory = native(name)
        x = trajectory-np.resize(trajectory[:DAILY],len(trajectory))
        assert np.all(x[:DAILY]==0.)
        return x
    diag = {}
    if mode == 'P':
        dew += change('dew_point')
        clouds += change('cloud_cover')
    elif mode == 'R':
        reference = np.asarray(original['weather']['dew_point'][cut-7*DAILY:cut])
        ratio = vap(reference).mean()/vap(native('dew_point')[:DAILY]).mean()
        y = vap(np.asarray(fields['dew_point'][cut:]))*ratio
        scale = np.log(y/4.596)
        dew = 237.3*scale/(17.27-scale)
        np.testing.assert_allclose(vap(dew),y,atol=1e-12)
        clouds = np.array(fields['cloud_cover'][cut:])
        diag['pressure_ratio'] = float(ratio)
    else:
        assert mode == 'L'
    diag.update(steps=len(air), dew_clipped=int(np.sum(dew>air)),
                cloud_clipped=int(np.sum((clouds<0)|(clouds>1))))
    fields['dew_point'][cut:] = np.minimum(dew,air).tolist()
    fields['cloud_cover'][cut:] = np.clip(clouds,0.,1.).tolist()
    for name,row in fields.items():
        assert row[:cut]==original['weather'][name][:cut] and np.isfinite(row).all()
        if name not in ('dew_point','cloud_cover'):
            assert row==full['weather'][name]
    return packet,diag


def simulate(key,work,driver,control,dest):
    assert digest(driver)==PIN
    sky = json.loads(driver.read_bytes())[key]
    case = read_case(work,key)
    _,cache,cfg,data,g,w,geom,clock = case
    full,horizon = weather(data,sky)
    times = clock[clock%STEP==0]
    keep = times>data['issue']
    meta = json.loads((control/(key+'.json')).read_bytes())
    assert meta['water']==cache and meta['full_h']*3600==horizon and meta['issue']==data['issue']
    with np.load(control/(key+'.npz')) as f:
        np.testing.assert_array_equal(f['times'],times[keep])
        np.testing.assert_array_equal(f['sites'],SITES)
        values = {m:f[m] for m in ('base','A','C')}
    by_site = {s['site']:g.channel_ids.index(s['channel']) for s in cfg['temp_checks']}
    columns = [by_site[s] for s in SITES]
    meta['trial'] = {}
    for m in ('C','L','P','R'):
        packet,diag = (full,{}) if m=='C' else revise(full,data,sky,m)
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
        gains = [v[name]-v['L'] for v in cases.values()]
        wins = sum(g>0 for g in gains)
        site = max(v['L']/v[name] for v in r['stations'].values())
        period = max(v['equal']['L']/v['equal'][name] for v in lead.values())
        stable = all(sum(gains)>v for v in gains)
        r['checks']['L_vs_'+name] = dict(wins=wins,stable=stable,worst_site=site,worst_lead=period,
            passed=sum(gains)>0 and wins>=4 and stable and max(site,period)<=1.05)
    return r


if __name__=='__main__':
    if sys.argv[1]=='verify':
        print(json.dumps(verify(*map(Path,sys.argv[2:])),allow_nan=False,indent=2))
    else:
        simulate(sys.argv[1],*map(Path,sys.argv[2:]))
