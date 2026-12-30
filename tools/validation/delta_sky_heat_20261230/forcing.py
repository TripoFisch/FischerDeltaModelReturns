"""Force Delta water heat with archived, single-cycle weather. No target observations here."""
import copy
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from fdmr_plugins.dsm2 import operated_quality as oq
from memory import read_case, SITES, DAY, STEP, digest

PIN = "2aecc43aea52d6753fcbc3decbb2100d191c9ade72e2c618eed9986b070460cb"
FIELDS = ('air_temperature', 'dew_point', 'wind_speed', 'cloud_cover')


def weather(data, sky, truncate=False):
    """Join at issue, decay the boundary difference and retain pre-issue heat inputs."""
    assert data['issue'] == sky['origin'] and sky['cycle'] < sky['origin']
    times = np.array([p['t'] for p in sky['points']])
    h = times - sky['origin']
    assert len(h) == 112 and 0 < h[0] <= 10800 and np.all(np.diff(h) == 10800)
    copy_data = copy.deepcopy(data)
    size = len(data['weather']['air_temperature'])
    t = data['start'] + STEP*np.arange(size)
    ix = np.searchsorted(t, sky['origin'])
    assert t[ix] == sky['origin'] and ix >= 7 * 96
    after = t[ix+1:] - sky['origin']
    for name in FIELDS:
        obs = data['weather'][name]
        future = np.array([p[name] for p in sky['points']])
        if not np.isfinite(future).all():
            raise ValueError(name)
        # Cut the input forecast itself. The last three-hourly time may fall
        # before day seven, so start repetition there and never peek ahead.
        n = np.count_nonzero(h <= 7*DAY) if truncate else len(h)
        query = after.copy()
        if truncate:
            tail = after > h[n-1]
            query[tail] = h[n-1] - DAY + ((after[tail]-h[n-1]-1) % DAY) + 1
        predicted = np.interp(query, h[:n], future[:n])
        y = predicted + (obs[ix]-future[0]) * np.maximum(0., 1.-query/DAY)
        if name == 'cloud_cover':
            y = np.clip(y, 0., 1.)
        if name == 'wind_speed':
            y = np.maximum(y, 0.)
        copy_data['weather'][name][ix+1:] = y.tolist()
        copy_data['weather_support'][name]['forecast'] = True
        assert obs[:ix+1] == copy_data['weather'][name][:ix+1]
    return copy_data, int(h[n-1])


def inputs(case, packet, branch):
    _, _, cfg, _data, g, _w, _geom, clock = case
    src, initial, exchange = oq.forcing(packet, cfg, 'temperature', g, clock)
    if branch == 'C':
        ticks = packet['start'] + STEP*np.arange(len(packet['weather']['air_temperature']))
        fields = {k:np.interp(clock,ticks,row) for k,row in packet['weather'].items()}
        exchange = oq.surface_exchange.MissingWeather(fields, fields, clock,
                                                     cfg['temperature']['scalars'], packet['issue'])
    return src, initial, exchange


def simulate(key, work, driver, out):
    assert digest(driver) == PIN
    sky = json.loads(driver.read_bytes())[key]
    case = read_case(work,key)
    ref, cache, cfg, data, g, w, geom, clock = case
    times = clock[clock % STEP == 0]
    sites = {s['site']: g.channel_ids.index(s['channel']) for s in cfg['temp_checks']}
    keep = times > data['issue']
    full, horizon = weather(data,sky)
    short, last = weather(data,sky,True)
    assert times[-1] - sky['origin'] <= horizon + 7200
    report = dict(issue=sky['origin'], cycle=sky['cycle'], full_h=horizon/3600,
                  short_h=last/3600, water=cache, thermal={}, first_h=(sky['points'][0]['t']-sky['origin'])/3600)
    columns = [sites[n] for n in SITES]
    fields = {}
    for name,packet in [('base',data), ('A',full), ('B',short), ('C',full)]:
        layer, budget = oq.carry('temperature',g,w,times,geom,inputs(case,packet,name),first=1)
        sha = hashlib.sha256(layer.channels.astype('<f4').tobytes()).hexdigest()
        if name == 'base':
            assert sha == ref['heat_sha256']
            warm = layer.channels[~keep].copy()
        else:
            np.testing.assert_array_equal(warm,layer.channels[~keep])
        report['thermal'][name] = dict(budget=budget,digest=sha)
        fields[name] = layer.channels[keep][:,columns]
        print(key,name,sha[:10],budget['relative_error'],flush=True)
    np.savez(out/(key+'.npz'),times=times[keep],sites=SITES,**fields)
    (out/(key+'.json')).write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')


if __name__ == '__main__':
    simulate(sys.argv[1],*map(Path,sys.argv[2:]))
