"""Transfer the six-case weather method to one open date, with separate scoring."""
from copy import deepcopy
from datetime import datetime
import hashlib
import json
from pathlib import Path
from statistics import mean
import sys
from unittest.mock import patch

import numpy as np
from forcing import inputs, weather, SITES, STEP, digest, oq
from local_cycles import revise
import pairing
from replay import september

HERE = Path(__file__).resolve().parent
PROOF = HERE.parent/'delta_sky_extra_20261230'/'driver.json'
KEY = '09-18'
PARTS = {'reference':('base','A'), 'forecast':('C','L'), 'single':('cloud','humidity')}
MODES = tuple(m for branch in PARTS.values() for m in branch)


def moment(t):
    return int(datetime.fromisoformat(t.replace('Z','+00:00')).timestamp())


def run(part,folder,driver,out):
    witness = json.loads(PROOF.read_bytes())
    assert digest(driver)==witness['driver_sha256']
    proof = witness['coverage'][KEY]
    assert witness['units']==dict(air_temperature='degC',dew_point='degC',wind_speed='m/s',cloud_cover='fraction')
    sky = json.loads(driver.read_bytes())[KEY]
    assert sky['origin']==moment(proof['origin'])==1789718400
    assert sky['cycle']==moment(proof['cycle'])==sky['origin']-8*3600
    assert moment(proof['last_noaa_receipt'])<sky['origin']
    case = september(folder)
    ref,cache,cfg,data,g,w,geom,clock = case
    full,horizon = weather(data,sky)
    assert horizon==334*3600
    local,lim = revise(full,data,sky,'L')
    times = clock[clock%STEP==0]
    keep = times>sky['origin']
    assert len(times[keep])==14*96
    site_channels = {v['site']:g.channel_ids.index(v['channel']) for v in cfg['temp_checks']}
    assert set(SITES)==set(site_channels)
    columns = [site_channels[n] for n in SITES]
    layers = {}
    meta = dict(issue=sky['origin'],cycle=sky['cycle'],full_h=horizon/3600,water=cache,
                driver=witness['driver_sha256'],local_limits=lim,branches={})
    for name in PARTS[part]:
        packet = {'base':data,'A':full,'C':full,'L':local}.get(name)
        if packet is None:
            packet = deepcopy(full)
            field = {'cloud':'cloud_cover','humidity':'dew_point'}[name]
            packet['weather'][field] = local['weather'][field]
        branch = name if name in ('base','A') else 'C'
        source = inputs(case,packet,branch)
        layer,ledger = oq.carry('temperature',g,w,times,geom,source,first=1)
        sig = hashlib.sha256(layer.channels.astype('<f4').tobytes()).hexdigest()
        start = hashlib.sha256(layer.channels[~keep].astype('<f4').tobytes()).hexdigest()
        if name=='base':
            assert sig==ref['runs']['control']['sha256']
        assert ledger['relative_error']<1.e-7
        meta['branches'][name]=dict(digest=sig,warm=start,ledger=ledger)
        layers[name]=layer.channels[keep][:,columns]
        print(part,name,sig[:10],flush=True)
    np.savez(out/(part+'.npz'),times=times[keep],sites=SITES,**layers)
    (out/(part+'.json')).write_text(json.dumps(meta,indent=2,allow_nan=False)+'\n')


def assess(out,database):
    branches,fields = {},{}
    common = None
    for part,names in PARTS.items():
        meta = json.loads((out/(part+'.json')).read_bytes())
        branches.update(meta.pop('branches'))
        if common is not None:
            assert common==meta
        common = meta
        with np.load(out/(part+'.npz')) as f:
            for x in ('times','sites'):
                if x in fields:
                    np.testing.assert_array_equal(f[x],fields[x])
                fields[x] = f[x]
            fields.update({name:f[name] for name in names})
    assert len({v['warm'] for v in branches.values()})==1
    np.savez(out/(KEY+'.npz'),**fields)
    (out/(KEY+'.json')).write_text(json.dumps(dict(**common,branches=branches)))
    with patch.object(pairing,'MODES',MODES), patch.object(pairing,'WINDOWS',(KEY,)):
        r = pairing.summary(out,database)
    # One start has no meaningful deletion statistic. Evaluate the registered gates explicitly.
    del r['checks']
    q = r['lead']['all']['equal']
    gates = {}
    for name in ('base','C'):
        station = max(v['L']/v[name] for v in r['stations'].values())
        period = max(v['equal']['L']/v['equal'][name] for v in r['lead'].values())
        gates[name]=dict(site=station,lead=period,passed=q['L']<q[name] and max(station,period)<=1.05)
    previous = json.loads((HERE/'local.json').read_bytes())
    totals = {}
    for group in ('lead','common'):
        starts = {**previous[group]['all']['starts'],**r[group]['all']['starts']}
        assert len(starts)==7
        totals[group] = {m:mean(s[m] for s in starts.values()) for m in ('base','C','L')}
        if group=='common':
            totals[group]['hold'] = mean(s['hold'] for s in starts.values())
            gains = {k:v['hold']-v['L'] for k,v in starts.items()}
            omit = {k:(sum(gains.values())-v)/6 for k,v in gains.items()}
            gates['hold'] = dict(wins=sum(v>0 for v in gains.values()),leave_one_out=omit,
                                 passed=min(omit.values())>0 and gains[KEY]>0)
    return dict(seven=totals,gates=gates,extra=r)


if __name__=='__main__':
    if sys.argv[1]=='assess':
        print(json.dumps(assess(*map(Path,sys.argv[2:])),indent=2,allow_nan=False))
    else:
        run(sys.argv[1],*map(Path,sys.argv[2:]))
